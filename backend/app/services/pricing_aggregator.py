"""Fan-out/fan-in pricing aggregator.

Queries every configured marketplace adapter in parallel, deduplicates,
and produces a normalized comps response with per-grade buckets.
"""

from __future__ import annotations

import asyncio
import statistics
from datetime import datetime, timedelta
from typing import Iterable

from app.models.card import Card, CardVariation
from app.schemas.sale import CompsResponse, PriceBucket, SaleOut
from app.services.marketplaces import all_adapters
from app.services.marketplaces.base import SaleDTO, SearchQuery


def _build_query(
    card: Card,
    variation: CardVariation | None,
    grade: str | None,
    include_active: bool,
) -> SearchQuery:
    parts = [
        str(card.year),
        card.brand,
        card.set_name,
        f"#{card.card_number}",
        card.player,
    ]
    if variation and variation.parallel and variation.parallel.lower() != "base":
        parts.append(variation.parallel)
    if grade and grade.lower() != "raw":
        parts.append(grade)
    return SearchQuery(
        keywords=" ".join(p for p in parts if p),
        year=card.year,
        brand=card.brand,
        set_name=card.set_name,
        card_number=card.card_number,
        player=card.player,
        grade=grade,
        include_active=include_active,
    )


async def fetch_all(query: SearchQuery) -> list[SaleDTO]:
    adapters = all_adapters()
    results = await asyncio.gather(
        *(a.search(query) for a in adapters),
        return_exceptions=True,
    )
    out: list[SaleDTO] = []
    for r in results:
        if isinstance(r, Exception):
            # TODO: structured logging per-adapter failure
            continue
        out.extend(r)
    return _dedupe(out)


def _dedupe(sales: Iterable[SaleDTO]) -> list[SaleDTO]:
    seen: set[tuple[str, str]] = set()
    out: list[SaleDTO] = []
    for s in sales:
        key = (s.marketplace, s.external_id)
        if key in seen:
            continue
        seen.add(key)
        out.append(s)
    return out


def bucket_by_grade(sales: list[SaleDTO]) -> list[PriceBucket]:
    buckets: dict[str, list[SaleDTO]] = {}
    for s in sales:
        key = s.grade or "Raw"
        buckets.setdefault(key, []).append(s)

    now = datetime.utcnow()
    ninety = now - timedelta(days=90)
    forty_five = now - timedelta(days=45)

    out: list[PriceBucket] = []
    for grade, group in buckets.items():
        prices = [g.price_cents for g in group]
        if not prices:
            continue
        recent = [g.price_cents for g in group if g.sold_at and g.sold_at >= forty_five]
        prior = [g.price_cents for g in group if g.sold_at and ninety <= g.sold_at < forty_five]
        trend = None
        if recent and prior:
            r = statistics.median(recent)
            p = statistics.median(prior)
            if p:
                trend = round(((r - p) / p) * 100.0, 2)
        out.append(
            PriceBucket(
                grade=grade,
                n=len(prices),
                median_cents=int(statistics.median(prices)),
                mean_cents=int(statistics.mean(prices)),
                min_cents=min(prices),
                max_cents=max(prices),
                last_90_trend_pct=trend,
            )
        )
    # Sort so Raw first, then graded ascending.
    out.sort(key=lambda b: (b.grade != "Raw", b.grade))
    return out


async def comps_for_card(
    card: Card,
    variation: CardVariation | None = None,
    grade: str | None = None,
    include_active: bool = False,
) -> CompsResponse:
    query = _build_query(card, variation, grade, include_active)
    sales = await fetch_all(query)

    return CompsResponse(
        card_id=card.id,
        variation_id=variation.id if variation else None,
        sales=[_to_out(s) for s in sales],
        buckets=bucket_by_grade(sales),
        sources=sorted({s.marketplace for s in sales}),
        generated_at=datetime.utcnow(),
    )


def _to_out(s: SaleDTO) -> SaleOut:
    return SaleOut(
        marketplace=s.marketplace,
        external_id=s.external_id,
        title=s.title,
        sold_at=s.sold_at,
        is_active=s.is_active,
        price_cents=s.price_cents,
        shipping_cents=s.shipping_cents,
        currency=s.currency,
        grade=s.grade,
        grading_company=s.grading_company,
        url=s.url,
        image_url=s.image_url,
    )
