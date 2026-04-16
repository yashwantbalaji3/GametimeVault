"""Shared adapter interface + normalized DTO."""

from __future__ import annotations

import abc
from dataclasses import dataclass
from datetime import datetime


@dataclass
class SaleDTO:
    marketplace: str
    external_id: str
    title: str
    price_cents: int
    shipping_cents: int | None
    currency: str
    sold_at: datetime | None
    is_active: bool
    grade: str | None
    grading_company: str | None
    url: str | None
    image_url: str | None


@dataclass
class SearchQuery:
    """A normalized search query for marketplace adapters.

    At minimum `keywords` is set; specific fields help adapters build
    tighter queries (e.g. eBay's `aspect_filter`).
    """
    keywords: str
    year: int | None = None
    brand: str | None = None
    set_name: str | None = None
    card_number: str | None = None
    player: str | None = None
    grade: str | None = None
    include_active: bool = False
    max_results: int = 50


class MarketplaceAdapter(abc.ABC):
    name: str

    @abc.abstractmethod
    async def search(self, query: SearchQuery) -> list[SaleDTO]: ...

    def is_configured(self) -> bool:
        """Override in adapters that need credentials."""
        return True
