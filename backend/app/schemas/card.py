"""Card + variation schemas."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class VariationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    parallel: str
    print_run: int | None = None
    autograph: bool = False
    relic: bool = False


class CardOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sport: str
    year: int
    brand: str
    set_name: str
    card_number: str
    player: str
    team: str | None = None
    rookie: bool = False
    image_front_url: str | None = None
    image_back_url: str | None = None
    variations: list[VariationOut] = []


class CardSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    year: int
    brand: str
    set_name: str
    card_number: str
    player: str
