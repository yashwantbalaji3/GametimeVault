"""PWCC Marketplace adapter."""

from __future__ import annotations

from app.services.marketplaces.base import MarketplaceAdapter, SaleDTO, SearchQuery
from app.services.marketplaces._stub import deterministic_sales


class PWCCAdapter(MarketplaceAdapter):
    name = "pwcc"

    async def search(self, query: SearchQuery) -> list[SaleDTO]:
        # TODO: wire real PWCC search endpoint.
        return deterministic_sales(self.name, query, count=5)
