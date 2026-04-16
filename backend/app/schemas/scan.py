"""Scan endpoint schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field

from app.schemas.card import CardSummary


class OCRExtraction(BaseModel):
    card_number: str | None = None
    set_name: str | None = None
    year: int | None = None
    serial_number: str | None = None            # "/50", "1/1"
    copyright_year: int | None = None
    raw_text_front: str | None = None
    raw_text_back: str | None = None


class ScanCandidate(BaseModel):
    card: CardSummary
    score: float = Field(..., description="0..1 match confidence")
    reasons: list[str] = []


class ScanResponse(BaseModel):
    best_match: ScanCandidate | None
    candidates: list[ScanCandidate]
    ocr: OCRExtraction
    needs_disambiguation: bool
