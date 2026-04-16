"""Inventory endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Header
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.inventory import InventoryItem, InventoryLot
from app.schemas.inventory import (
    InventoryItemIn,
    InventoryItemOut,
    PortfolioSummary,
)
from app.services import inventory_service


router = APIRouter(prefix="/inventory", tags=["inventory"])


def _current_user_id(x_user_id: int | None = Header(default=1)) -> int:
    """Simplified auth for scaffold — wire JWT middleware in production."""
    return x_user_id or 1


@router.get("", response_model=list[InventoryItemOut])
def list_items(
    user_id: int = Depends(_current_user_id),
    db: Session = Depends(get_db),
    limit: int = 200,
    location: str | None = None,
):
    q = db.query(InventoryItem).filter(InventoryItem.user_id == user_id)
    if location:
        q = q.filter(InventoryItem.location == location)
    return q.order_by(InventoryItem.updated_at.desc()).limit(limit).all()


@router.post("", response_model=InventoryItemOut)
def add_item(
    payload: InventoryItemIn,
    user_id: int = Depends(_current_user_id),
    db: Session = Depends(get_db),
):
    item = InventoryItem(
        user_id=user_id,
        card_id=payload.card_id,
        variation_id=payload.variation_id,
        release_id=payload.release_id,
        location=payload.location,
        slot=payload.slot,
        binder=payload.binder,
        tags=payload.tags,
        grade=payload.grade,
        grading_company=payload.grading_company,
        cert_number=payload.cert_number,
        notes=payload.notes,
    )
    db.add(item)
    db.flush()
    if payload.lot:
        db.add(InventoryLot(
            item_id=item.id,
            acquired_at=payload.lot.acquired_at,
            cost_cents=payload.lot.cost_cents,
            fees_cents=payload.lot.fees_cents,
            source=payload.lot.source,
            quantity=payload.lot.quantity,
            remaining=payload.lot.quantity,
            note=payload.lot.note,
        ))
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}", status_code=204)
def delete_item(
    item_id: int,
    user_id: int = Depends(_current_user_id),
    db: Session = Depends(get_db),
):
    item = db.get(InventoryItem, item_id)
    if not item or item.user_id != user_id:
        raise HTTPException(404, "not found")
    db.delete(item)
    db.commit()


@router.post("/bulk-import-csv")
async def bulk_import_csv(
    file: UploadFile = File(..., description="CSV with required columns: year, brand, set_name, card_number, player"),
    user_id: int = Depends(_current_user_id),
    db: Session = Depends(get_db),
):
    data = (await file.read()).decode("utf-8", errors="replace")
    result = inventory_service.import_csv(db, user_id, data)
    return {
        "inserted": result.inserted,
        "skipped": result.skipped,
        "errors": result.errors,
    }


@router.get("/portfolio", response_model=PortfolioSummary)
def portfolio(
    user_id: int = Depends(_current_user_id),
    db: Session = Depends(get_db),
):
    return inventory_service.portfolio(db, user_id)
