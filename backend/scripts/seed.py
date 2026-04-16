"""Load seed JSON (cards + releases) into the database.

Usage:
    python -m scripts.seed
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import hashlib

from app.db import SessionLocal, init_db
from app.models.card import Card, CardVariation
from app.models.release import Release, ReleaseConfiguration
from app.services import release_calendar
from app.services.vision import EMBED_DIM


ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "data" / "seed"


def _embed_for(card: Card) -> list[float]:
    # Without real images on disk, derive a deterministic embedding from
    # the card's descriptive identity. In production we re-embed from
    # actual product imagery via VisionService.
    seed = f"{card.year}|{card.brand}|{card.set_name}|{card.card_number}|{card.player}"
    h = hashlib.shake_256(seed.encode()).digest(EMBED_DIM * 2)
    out: list[float] = []
    for i in range(0, len(h), 2):
        val = int.from_bytes(h[i:i + 2], "big") / 65535.0
        out.append(val * 2.0 - 1.0)
    return out[:EMBED_DIM]


def seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        _seed_cards(db)
        _seed_releases(db)
        release_calendar.refresh_projections(db)
        print("Seed complete.")
    finally:
        db.close()


def _seed_cards(db) -> None:
    data = json.loads((SEED / "cards.json").read_text())
    for item in data:
        exists = db.query(Card).filter_by(
            year=item["year"], brand=item["brand"],
            set_name=item["set_name"], card_number=item["card_number"],
        ).first()
        if exists:
            continue
        card = Card(
            sport=item["sport"], year=item["year"], brand=item["brand"],
            set_name=item["set_name"], card_number=item["card_number"],
            player=item["player"], team=item.get("team"), rookie=item.get("rookie", False),
        )
        card.embedding = _embed_for(card)
        for v in item.get("variations", []):
            card.variations.append(CardVariation(
                parallel=v["parallel"],
                print_run=v.get("print_run"),
                autograph=v.get("autograph", False),
                relic=v.get("relic", False),
            ))
        db.add(card)
    db.commit()


def _seed_releases(db) -> None:
    data = json.loads((SEED / "releases.json").read_text())
    for item in data:
        rd = date.fromisoformat(item["release_date"])
        exists = db.query(Release).filter_by(
            brand=item["brand"], product=item["product"],
            year=item["year"], release_date=rd,
        ).first()
        if exists:
            continue
        rel = Release(
            sport=item["sport"], brand=item["brand"], product=item["product"],
            year=item["year"], release_date=rd,
            checklist_url=item.get("checklist_url"),
            announcement_url=item.get("announcement_url"),
            rookie_class_score=item.get("rookie_class_score"),
            product_tier=item.get("product_tier"),
        )
        for cfg in item.get("configurations", []):
            rel.configurations.append(ReleaseConfiguration(
                configuration=cfg["configuration"],
                msrp_cents=cfg.get("msrp_cents"),
                pack_count=cfg.get("pack_count"),
                cards_per_pack=cfg.get("cards_per_pack"),
            ))
        db.add(rel)
    db.commit()


if __name__ == "__main__":
    seed()
