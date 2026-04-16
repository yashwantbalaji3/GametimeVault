"""Marketplace adapters — one module per source."""

from app.services.marketplaces.base import MarketplaceAdapter, SaleDTO  # noqa: F401
from app.services.marketplaces.ebay import EbayAdapter
from app.services.marketplaces.comc import COMCAdapter
from app.services.marketplaces.pwcc import PWCCAdapter
from app.services.marketplaces.goldin import GoldinAdapter
from app.services.marketplaces.heritage import HeritageAdapter
from app.services.marketplaces.one30point import One30PointAdapter
from app.services.marketplaces.alt import AltAdapter
from app.services.marketplaces.fanatics_collect import FanaticsCollectAdapter


def all_adapters() -> list[MarketplaceAdapter]:
    return [
        EbayAdapter(),
        COMCAdapter(),
        PWCCAdapter(),
        GoldinAdapter(),
        HeritageAdapter(),
        One30PointAdapter(),
        AltAdapter(),
        FanaticsCollectAdapter(),
    ]
