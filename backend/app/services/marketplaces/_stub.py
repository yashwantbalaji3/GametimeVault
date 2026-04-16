"""Deterministic stub sales for unconfigured adapters.

Useful in dev + tests; production deployments provide real credentials
and live network calls replace these.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta

from app.services.marketplaces.base import SaleDTO, SearchQuery


def deterministic_sales(marketplace: str, query: SearchQuery, count: int = 8) -> list[SaleDTO]:
    seed = f"{marketplace}|{query.keywords}|{query.grade or 'raw'}"
    digest = hashlib.blake2b(seed.encode(), digest_size=32).digest()

    base_price = 2500 + (int.from_bytes(digest[:2], "big") % 8000)  # $25 - $105
    spread = 800 + (int.from_bytes(digest[2:4], "big") % 4000)
    now = datetime.utcnow()

    out: list[SaleDTO] = []
    for i in range(count):
        jitter = int.from_bytes(digest[(i * 2) % 30: (i * 2) % 30 + 2], "big") % spread
        price = base_price + jitter - (spread // 2)
        sold = now - timedelta(days=3 + i * 5)
        ext_id = hashlib.blake2b(f"{seed}|{i}".encode(), digest_size=8).hexdigest()
        grade = query.grade or ("Raw" if i % 3 else "PSA 9")
        out.append(
            SaleDTO(
                marketplace=marketplace,
                external_id=ext_id,
                title=f"{query.year or ''} {query.brand or ''} {query.set_name or ''} "
                      f"#{query.card_number or ''} {query.player or ''} {grade}".strip(),
                price_cents=max(500, price),
                shipping_cents=495 if marketplace == "ebay" else 0,
                currency="USD",
                sold_at=sold,
                is_active=False,
                grade=grade,
                grading_company="PSA" if grade.startswith("PSA") else None,
                url=f"https://example.com/{marketplace}/{ext_id}",
                image_url=None,
            )
        )
    return out
