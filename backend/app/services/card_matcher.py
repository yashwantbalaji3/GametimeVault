"""Combines vision + OCR signals to pick the best card match."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.models.card import Card
from app.schemas.card import CardSummary
from app.schemas.scan import OCRExtraction, ScanCandidate
from app.services.vision import cosine


@dataclass
class Signals:
    embedding: list[float]
    ocr: OCRExtraction


DISAMBIGUATION_THRESHOLD = 0.55
TOP_K = 8


def rank_candidates(db: Session, signals: Signals) -> list[ScanCandidate]:
    """Score every candidate card by embedding similarity + OCR agreement.

    For a real deployment this becomes a pgvector kNN query; here we
    score everything in SQL-memory which is fine for catalogs in the
    tens of thousands and keeps the dependency surface small.
    """
    cards = db.query(Card).all()
    scored: list[ScanCandidate] = []
    for c in cards:
        reasons: list[str] = []
        vision_score = cosine(signals.embedding, c.embedding or [])
        ocr_score, ocr_reasons = _ocr_score(c, signals.ocr)
        reasons.extend(ocr_reasons)

        # Weighted blend — vision dominates but OCR can veto.
        score = 0.65 * vision_score + 0.35 * ocr_score
        if signals.ocr.card_number and c.card_number and \
                signals.ocr.card_number.lstrip("0") == c.card_number.lstrip("0"):
            score += 0.08
            reasons.append(f"card_number match ({c.card_number})")
        if signals.ocr.year and c.year == signals.ocr.year:
            score += 0.04
            reasons.append(f"year match ({c.year})")

        scored.append(
            ScanCandidate(
                card=CardSummary.model_validate(c),
                score=max(0.0, min(1.0, score)),
                reasons=reasons,
            )
        )

    scored.sort(key=lambda c: c.score, reverse=True)
    return scored[:TOP_K]


def _ocr_score(card: Card, ocr: OCRExtraction) -> tuple[float, list[str]]:
    reasons: list[str] = []
    score = 0.0
    hits = 0
    total = 0

    if ocr.set_name:
        total += 1
        if card.set_name and ocr.set_name.lower() in card.set_name.lower():
            score += 1.0
            hits += 1
            reasons.append(f"set '{card.set_name}'")

    if ocr.card_number:
        total += 1
        if card.card_number and ocr.card_number.lstrip("0") == card.card_number.lstrip("0"):
            score += 1.0
            hits += 1

    if ocr.year:
        total += 1
        if card.year == ocr.year:
            score += 1.0
            hits += 1

    if total == 0:
        return 0.0, reasons
    return score / total, reasons


def best_match(candidates: list[ScanCandidate]) -> tuple[ScanCandidate | None, bool]:
    """Return (best, needs_disambiguation)."""
    if not candidates:
        return None, True
    top = candidates[0]
    if top.score < DISAMBIGUATION_THRESHOLD:
        return top, True
    if len(candidates) >= 2 and (top.score - candidates[1].score) < 0.05:
        return top, True
    return top, False
