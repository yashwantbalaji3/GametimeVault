"""Heritage Auctions adapter."""

from __future__ import annotations

from app.services.marketplaces.base import MarketplaceAdapter, SaleDTO, SearchQuery
from app.services.marketplaces._stub import deterministic_sales


class HeritageAdapter(MarketplaceAdapter):
    name = "heritage"

    async def search(self, query: SearchQuery) -> list[SaleDTO]:
        return deterministic_sales(self.name, query, count=3)
