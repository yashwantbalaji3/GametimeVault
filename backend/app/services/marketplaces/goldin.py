"""Goldin auctions adapter."""

from __future__ import annotations

from app.services.marketplaces.base import MarketplaceAdapter, SaleDTO, SearchQuery
from app.services.marketplaces._stub import deterministic_sales


class GoldinAdapter(MarketplaceAdapter):
    name = "goldin"

    async def search(self, query: SearchQuery) -> list[SaleDTO]:
        # Goldin archives: /auction-archives/search?keyword=...
        return deterministic_sales(self.name, query, count=4)
