"""Card catalog endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.card import Card
from app.schemas.card import CardOut, CardSummary


router = APIRouter(prefix="/cards", tags=["cards"])


@router.get("", response_model=list[CardSummary])
def list_cards(
    q: str | None = Query(None, description="Free-text search across player / set"),
    year: int | None = None,
    brand: str | None = None,
    set_name: str | None = None,
    limit: int = Query(50, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(Card)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Card.player.ilike(like), Card.set_name.ilike(like)))
    if year:
        query = query.filter(Card.year == year)
    if brand:
        query = query.filter(Card.brand.ilike(brand))
    if set_name:
        query = query.filter(Card.set_name.ilike(set_name))
    return query.order_by(Card.year.desc(), Card.player.asc()).limit(limit).all()


@router.get("/{card_id}", response_model=CardOut)
def get_card(card_id: int, db: Session = Depends(get_db)):
    card = db.get(Card, card_id)
    if not card:
        raise HTTPException(404, "card not found")
    return card
