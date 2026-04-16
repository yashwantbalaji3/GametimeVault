import asyncio
from datetime import datetime, timedelta

from app.services.marketplaces.base import SaleDTO, SearchQuery
from app.services.marketplaces._stub import deterministic_sales
from app.services.pricing_aggregator import bucket_by_grade, fetch_all


def test_stub_sales_are_deterministic():
    q = SearchQuery(keywords="2018 Bowman Chrome #BCP25 Juan Soto", year=2018)
    a = deterministic_sales("ebay", q)
    b = deterministic_sales("ebay", q)
    assert [s.external_id for s in a] == [s.external_id for s in b]


def test_bucket_by_grade_splits_raw_and_graded():
    now = datetime.utcnow()
    sales = [
        SaleDTO("ebay", "a", "t", 10000, 0, "USD", now - timedelta(days=5), False, "Raw", None, None, None),
        SaleDTO("ebay", "b", "t", 12000, 0, "USD", now - timedelta(days=5), False, "Raw", None, None, None),
        SaleDTO("ebay", "c", "t", 50000, 0, "USD", now - timedelta(days=5), False, "PSA 10", "PSA", None, None),
    ]
    buckets = bucket_by_grade(sales)
    grades = {b.grade for b in buckets}
    assert grades == {"Raw", "PSA 10"}
    raw = next(b for b in buckets if b.grade == "Raw")
    assert raw.n == 2
    assert raw.median_cents == 11000


def test_fetch_all_fans_out_across_adapters():
    q = SearchQuery(keywords="2020 Panini Prizm #316 Justin Herbert", year=2020)
    results = asyncio.run(fetch_all(q))
    sources = {s.marketplace for s in results}
    # Every adapter returns at least one stub sale.
    assert sources >= {"ebay", "comc", "pwcc", "goldin", "heritage", "130point", "alt", "fanatics_collect"}
