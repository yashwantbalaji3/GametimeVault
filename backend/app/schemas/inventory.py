"""Inventory schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LotIn(BaseModel):
    acquired_at: datetime
    cost_cents: int = Field(ge=0)
    fees_cents: int = 0
    source: str | None = None
    quantity: int = 1
    note: str | None = None


class LotOut(LotIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
    remaining: int


class InventoryItemIn(BaseModel):
    card_id: int | None = None
    variation_id: int | None = None
    release_id: int | None = None
    location: str | None = None
    slot: str | None = None
    binder: str | None = None
    tags: list[str] | None = None
    grade: str | None = None
    grading_company: str | None = None
    cert_number: str | None = None
    notes: str | None = None
    lot: LotIn | None = None


class InventoryItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    card_id: int | None
    variation_id: int | None
    release_id: int | None
    location: str | None
    slot: str | None
    binder: str | None
    tags: list[str] | None
    grade: str | None
    grading_company: str | None
    for_sale: bool
    ask_cents: int | None
    notes: str | None
    lots: list[LotOut] = []


class PortfolioRollup(BaseModel):
    dimension: str
    key: str
    count: int
    cost_cents: int
    market_cents: int
    unrealized_cents: int
    unrealized_pct: float


class PortfolioSummary(BaseModel):
    total_items: int
    cost_cents: int
    market_cents: int
    unrealized_cents: int
    unrealized_pct: float
    by_player: list[PortfolioRollup]
    by_set: list[PortfolioRollup]
    by_era: list[PortfolioRollup]
