"""Release calendar schemas."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict


class ProjectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    horizon: str
    projected_cents: int
    low_cents: int | None = None
    high_cents: int | None = None
    confidence: float | None = None
    methodology: str | None = None


class ConfigurationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    configuration: str
    msrp_cents: int | None = None
    pack_count: int | None = None
    cards_per_pack: int | None = None
    projections: list[ProjectionOut] = []


class ReleaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sport: str
    brand: str
    product: str
    year: int
    release_date: date
    checklist_url: str | None = None
    announcement_url: str | None = None
    rookie_class_score: float | None = None
    product_tier: str | None = None
    configurations: list[ConfigurationOut] = []
