"""GET /pricing/cards/{id} — aggregated comps across marketplaces."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.card import Card, CardVariation
from app.schemas.sale import CompsResponse
from app.services.pricing_aggregator import comps_for_card


router = APIRouter(prefix="/pricing", tags=["pricing"])


@router.get("/cards/{card_id}", response_model=CompsResponse)
async def card_comps(
    card_id: int,
    variation_id: int | None = Query(None),
    grade: str | None = Query(None, description="e.g. 'PSA 10', 'PSA 9', 'Raw'"),
    include_active: bool = Query(False),
    db: Session = Depends(get_db),
):
    card = db.get(Card, card_id)
    if not card:
        raise HTTPException(404, "card not found")

    variation = None
    if variation_id is not None:
        variation = db.get(CardVariation, variation_id)
        if not variation or variation.card_id != card_id:
            raise HTTPException(404, "variation not found")

    return await comps_for_card(card, variation, grade=grade, include_active=include_active)
