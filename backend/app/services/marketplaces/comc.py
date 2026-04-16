"""COMC (Check Out My Cards) adapter.

COMC exposes a search endpoint; in the absence of credentials we
return deterministic stubs. Production wiring lives in `search_live`.
"""

from __future__ import annotations

from app.services.marketplaces.base import MarketplaceAdapter, SaleDTO, SearchQuery
from app.services.marketplaces._stub import deterministic_sales


class COMCAdapter(MarketplaceAdapter):
    name = "comc"

    async def search(self, query: SearchQuery) -> list[SaleDTO]:
        # TODO: wire live COMC search (requires session / API key).
        return deterministic_sales(self.name, query, count=6)
