"""Sale / comp schemas."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SaleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int | None = None
    marketplace: str
    external_id: str
    title: str
    sold_at: datetime | None = None
    is_active: bool = False
    price_cents: int
    shipping_cents: int | None = None
    currency: str = "USD"
    grade: str | None = None
    grading_company: str | None = None
    url: str | None = None
    image_url: str | None = None


class PriceBucket(BaseModel):
    grade: str                               # "Raw", "PSA 9", "PSA 10", ...
    n: int
    median_cents: int
    mean_cents: int
    min_cents: int
    max_cents: int
    last_90_trend_pct: float | None = None


class CompsResponse(BaseModel):
    card_id: int
    variation_id: int | None = None
    sales: list[SaleOut]
    buckets: list[PriceBucket]
    sources: list[str]
    generated_at: datetime
