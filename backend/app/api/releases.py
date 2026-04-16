"""Release calendar endpoints."""

from __future__ import annotations

from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.release import Release
from app.schemas.release import ReleaseOut
from app.services import release_calendar


router = APIRouter(prefix="/releases", tags=["releases"])


@router.get("", response_model=list[ReleaseOut])
def list_releases(
    since: date | None = Query(None),
    sport: str | None = None,
    brand: str | None = None,
    limit: int = Query(60, le=200),
    db: Session = Depends(get_db),
):
    q = db.query(Release)
    if since:
        q = q.filter(Release.release_date >= since)
    else:
        q = q.filter(Release.release_date >= date.today())
    if sport:
        q = q.filter(Release.sport.ilike(sport))
    if brand:
        q = q.filter(Release.brand.ilike(brand))
    return q.order_by(Release.release_date.asc()).limit(limit).all()


@router.get("/{release_id}", response_model=ReleaseOut)
def get_release(release_id: int, db: Session = Depends(get_db)):
    rel = db.get(Release, release_id)
    if not rel:
        raise HTTPException(404, "release not found")
    return rel


@router.post("/refresh-projections")
def refresh(db: Session = Depends(get_db)):
    n = release_calendar.refresh_projections(db)
    return {"generated": n}
