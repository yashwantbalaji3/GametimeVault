"""Inventory bulk operations + portfolio analytics."""

from __future__ import annotations

import csv
import io
import statistics
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy.orm import Session

from app.models.card import Card
from app.models.inventory import InventoryItem, InventoryLot
from app.schemas.inventory import PortfolioRollup, PortfolioSummary


@dataclass
class CSVImportResult:
    inserted: int
    skipped: int
    errors: list[str]


_REQUIRED_COLUMNS = {"year", "brand", "set_name", "card_number", "player"}


def import_csv(db: Session, user_id: int, data: str) -> CSVImportResult:
    reader = csv.DictReader(io.StringIO(data))
    missing = _REQUIRED_COLUMNS - set(reader.fieldnames or [])
    if missing:
        return CSVImportResult(0, 0, [f"missing columns: {sorted(missing)}"])

    inserted = 0
    skipped = 0
    errors: list[str] = []

    for i, row in enumerate(reader, start=2):
        try:
            card = _match_card(db, row)
            if not card:
                skipped += 1
                errors.append(f"row {i}: no catalog match for "
                              f"{row.get('year')} {row.get('brand')} "
                              f"{row.get('set_name')} #{row.get('card_number')}")
                continue
            item = InventoryItem(
                user_id=user_id,
                card_id=card.id,
                location=row.get("location") or None,
                slot=row.get("slot") or None,
                binder=row.get("binder") or None,
                grade=row.get("grade") or None,
                grading_company=row.get("grading_company") or None,
                cert_number=row.get("cert_number") or None,
                notes=row.get("notes") or None,
            )
            db.add(item)
            db.flush()
            cost = int(float(row.get("cost_usd", "0") or 0) * 100)
            if cost:
                db.add(InventoryLot(
                    item_id=item.id,
                    acquired_at=_parse_date(row.get("acquired_at")),
                    cost_cents=cost,
                    fees_cents=int(float(row.get("fees_usd", "0") or 0) * 100),
                    source=row.get("source") or None,
                    quantity=int(row.get("quantity") or 1),
                    remaining=int(row.get("quantity") or 1),
                ))
            inserted += 1
        except Exception as e:  # pragma: no cover - defensive
            errors.append(f"row {i}: {e}")
            skipped += 1

    db.commit()
    return CSVImportResult(inserted, skipped, errors)


def _match_card(db: Session, row: dict) -> Card | None:
    q = db.query(Card)
    q = q.filter(Card.year == int(row["year"]))
    q = q.filter(Card.brand.ilike(row["brand"]))
    q = q.filter(Card.set_name.ilike(row["set_name"]))
    q = q.filter(Card.card_number == str(row["card_number"]))
    return q.first()


def _parse_date(s: str | None) -> datetime:
    if not s:
        return datetime.utcnow()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return datetime.utcnow()


# ---------- Portfolio analytics ----------

def _era_for_year(year: int) -> str:
    if year < 1940: return "Pre-War"
    if year < 1970: return "Vintage (1940-1969)"
    if year < 1981: return "Early Modern (1970-1980)"
    if year < 2000: return "Junk Wax (1981-1999)"
    if year < 2010: return "Transition (2000-2009)"
    return "Modern (2010+)"


def portfolio(db: Session, user_id: int, market_value_cents: dict[int, int] | None = None) -> PortfolioSummary:
    """Build a portfolio summary. `market_value_cents` maps card_id -> current
    estimated value (typically the raw or graded median from the pricing
    aggregator). Missing entries fall back to total cost (0 unrealized)."""

    market_value_cents = market_value_cents or {}

    items = (
        db.query(InventoryItem)
        .filter(InventoryItem.user_id == user_id)
        .all()
    )

    total_count = len(items)
    total_cost = 0
    total_mkt = 0
    by_player: dict[str, dict] = defaultdict(lambda: {"count": 0, "cost": 0, "market": 0})
    by_set: dict[str, dict] = defaultdict(lambda: {"count": 0, "cost": 0, "market": 0})
    by_era: dict[str, dict] = defaultdict(lambda: {"count": 0, "cost": 0, "market": 0})

    for item in items:
        cost = sum((lot.cost_cents + lot.fees_cents) for lot in item.lots)
        mkt = market_value_cents.get(item.card_id or -1, cost)
        total_cost += cost
        total_mkt += mkt

        card = db.get(Card, item.card_id) if item.card_id else None
        if card:
            p = by_player[card.player]
            p["count"] += 1; p["cost"] += cost; p["market"] += mkt
            s = by_set[f"{card.year} {card.brand} {card.set_name}"]
            s["count"] += 1; s["cost"] += cost; s["market"] += mkt
            e = by_era[_era_for_year(card.year)]
            e["count"] += 1; e["cost"] += cost; e["market"] += mkt

    def _roll(dim: str, src: dict[str, dict]) -> list[PortfolioRollup]:
        out: list[PortfolioRollup] = []
        for key, v in src.items():
            unreal = v["market"] - v["cost"]
            pct = (unreal / v["cost"] * 100.0) if v["cost"] else 0.0
            out.append(PortfolioRollup(
                dimension=dim, key=key, count=v["count"],
                cost_cents=v["cost"], market_cents=v["market"],
                unrealized_cents=unreal, unrealized_pct=round(pct, 2),
            ))
        out.sort(key=lambda r: r.market_cents, reverse=True)
        return out[:25]

    unreal_total = total_mkt - total_cost
    pct_total = (unreal_total / total_cost * 100.0) if total_cost else 0.0
    return PortfolioSummary(
        total_items=total_count,
        cost_cents=total_cost,
        market_cents=total_mkt,
        unrealized_cents=unreal_total,
        unrealized_pct=round(pct_total, 2),
        by_player=_roll("player", by_player),
        by_set=_roll("set", by_set),
        by_era=_roll("era", by_era),
    )
