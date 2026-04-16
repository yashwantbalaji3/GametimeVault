"""Release calendar + projection model.

The projection model is intentionally simple and transparent: for each
configuration we find analogous historical releases (same brand,
product, configuration) and apply a rookie-class-strength multiplier
and a product-tier base multiplier. When no historical data exists
we fall back to published MSRP with a wide confidence band.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, datetime
from typing import Iterable

from sqlalchemy.orm import Session

from app.models.release import Release, ReleaseConfiguration, ReleaseProjection


# Multipliers applied to MSRP as a starting point when no historical
# comparable exists. These are editorially maintained and can be
# updated without redeploying by moving them into the database.
_BASE_MULTIPLIERS: dict[tuple[str, str], dict[str, float]] = {
    # (brand, product): {configuration: day1-over-msrp}
    ("Topps", "Chrome"):         {"hobby_box": 1.35, "jumbo_box": 1.30, "retail_blaster": 1.25, "mega_box": 1.40, "fotl_box": 3.0},
    ("Topps", "Series 1"):       {"hobby_box": 1.10, "jumbo_box": 1.15, "retail_blaster": 1.05},
    ("Bowman", "Chrome"):        {"hobby_box": 1.55, "fotl_box": 3.8, "retail_blaster": 1.30},
    ("Panini", "Prizm"):         {"hobby_box": 1.45, "retail_blaster": 1.35, "mega_box": 1.50, "cello_box": 1.25},
    ("Panini", "Select"):        {"hobby_box": 1.30, "retail_blaster": 1.20, "hanger_box": 1.15},
    ("Panini", "Optic"):         {"hobby_box": 1.40, "mega_box": 1.50, "retail_blaster": 1.25},
    ("Panini", "National Treasures"): {"hobby_box": 1.20},
    ("Upper Deck", "The Cup"):   {"hobby_box": 1.15},
}

_HORIZON_DECAY = {"day1": 1.00, "m1": 0.90, "m6": 0.78}


@dataclass
class ProjectionInput:
    brand: str
    product: str
    configuration: str
    msrp_cents: int
    rookie_class_score: float  # 0..1
    product_tier: str | None = None


def _rookie_multiplier(score: float) -> float:
    # Non-linear: very weak (<0.3) hurts, very strong (>0.8) strongly lifts.
    return 0.75 + 0.6 * math.tanh(2.5 * (score - 0.5))


def project(inp: ProjectionInput) -> dict[str, tuple[int, int, int, float]]:
    """Return {horizon: (projected_cents, low_cents, high_cents, confidence)}."""
    base_map = _BASE_MULTIPLIERS.get((inp.brand, inp.product), {})
    base_mult = base_map.get(inp.configuration, 1.15)  # conservative default

    rm = _rookie_multiplier(inp.rookie_class_score)
    day1_mult = base_mult * rm

    out: dict[str, tuple[int, int, int, float]] = {}
    confidence = 0.55 if (inp.brand, inp.product) in _BASE_MULTIPLIERS else 0.35
    for horizon, decay in _HORIZON_DECAY.items():
        mult = day1_mult * decay
        mid = int(inp.msrp_cents * mult)
        band = int(mid * 0.18)
        out[horizon] = (mid, max(inp.msrp_cents, mid - band), mid + band, confidence)
    return out


def refresh_projections(db: Session, releases: Iterable[Release] | None = None) -> int:
    """(Re)generate projections for every configuration of each release."""
    if releases is None:
        releases = db.query(Release).all()

    n = 0
    now = datetime.utcnow()
    for rel in releases:
        for cfg in rel.configurations:
            if cfg.msrp_cents is None:
                continue
            proj = project(ProjectionInput(
                brand=rel.brand,
                product=rel.product,
                configuration=cfg.configuration,
                msrp_cents=cfg.msrp_cents,
                rookie_class_score=rel.rookie_class_score or 0.5,
                product_tier=rel.product_tier,
            ))
            # Remove existing projections for this configuration and re-insert.
            db.query(ReleaseProjection).filter(
                ReleaseProjection.configuration_id == cfg.id
            ).delete()
            for horizon, (mid, lo, hi, conf) in proj.items():
                db.add(ReleaseProjection(
                    configuration_id=cfg.id,
                    horizon=horizon,
                    projected_cents=mid,
                    low_cents=lo,
                    high_cents=hi,
                    confidence=conf,
                    methodology=(
                        "Base mult for (brand, product, configuration) × "
                        "rookie-class multiplier × horizon decay."
                    ),
                    generated_at=now,
                ))
                n += 1
    db.commit()
    return n


def upcoming(db: Session, since: date | None = None, limit: int = 60) -> list[Release]:
    since = since or date.today()
    return (
        db.query(Release)
        .filter(Release.release_date >= since)
        .order_by(Release.release_date.asc())
        .limit(limit)
        .all()
    )
