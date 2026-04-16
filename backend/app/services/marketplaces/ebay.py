"""eBay adapter.

Uses the Browse API (active) and Finding API (sold). Both require
OAuth credentials. Without credentials we return a deterministic
stub so the rest of the pipeline is testable.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

import httpx

from app.config import get_settings
from app.services.marketplaces.base import MarketplaceAdapter, SaleDTO, SearchQuery
from app.services.marketplaces._stub import deterministic_sales


_BROWSE_URL = "https://api.ebay.com/buy/browse/v1/item_summary/search"


class EbayAdapter(MarketplaceAdapter):
    name = "ebay"

    def is_configured(self) -> bool:
        return bool(get_settings().ebay_oauth_token)

    async def search(self, query: SearchQuery) -> list[SaleDTO]:
        if not self.is_configured():
            return deterministic_sales(self.name, query)

        headers = {"Authorization": f"Bearer {get_settings().ebay_oauth_token}"}
        params = {
            "q": query.keywords,
            "category_ids": "212",  # Sports Mem, Cards & Fan Shop > Cards
            "limit": str(min(query.max_results, 200)),
            "filter": "buyingOptions:{FIXED_PRICE|AUCTION}",
        }
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(_BROWSE_URL, params=params, headers=headers)
            resp.raise_for_status()
            data = resp.json()
        return [self._to_dto(item) for item in data.get("itemSummaries", [])]

    @staticmethod
    def _to_dto(item: dict[str, Any]) -> SaleDTO:
        price = item.get("price") or {}
        return SaleDTO(
            marketplace="ebay",
            external_id=str(item.get("itemId")),
            title=item.get("title", ""),
            price_cents=int(float(price.get("value", 0)) * 100),
            shipping_cents=None,
            currency=price.get("currency", "USD"),
            sold_at=None,
            is_active=True,
            grade=None,
            grading_company=None,
            url=item.get("itemWebUrl"),
            image_url=(item.get("image") or {}).get("imageUrl"),
        )
