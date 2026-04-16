"""POST /scan — two-image recognition endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.scan import ScanResponse
from app.services import vision, ocr, card_matcher
from app.services.card_matcher import Signals


router = APIRouter(prefix="/scan", tags=["scan"])

_vision = vision.get_backend()
_ocr = ocr.get_backend()


@router.post("", response_model=ScanResponse)
async def scan(
    front: UploadFile = File(..., description="Image of the card's front"),
    back: UploadFile = File(..., description="Image of the card's back"),
    db: Session = Depends(get_db),
):
    if not front.content_type or not front.content_type.startswith("image/"):
        raise HTTPException(400, "front must be an image")
    if not back.content_type or not back.content_type.startswith("image/"):
        raise HTTPException(400, "back must be an image")

    front_bytes = await front.read()
    back_bytes = await back.read()

    # Vision embedding on the front (most visually distinctive).
    embedding = _vision.embed(front_bytes)
    # OCR on both sides; parsed fielded data is extracted from the back.
    front_text = _ocr.read(front_bytes)
    back_text = _ocr.read(back_bytes)
    extraction = ocr.build_extraction(front_text, back_text)

    candidates = card_matcher.rank_candidates(
        db, Signals(embedding=embedding, ocr=extraction)
    )
    best, needs_disambig = card_matcher.best_match(candidates)

    return ScanResponse(
        best_match=best,
        candidates=candidates,
        ocr=extraction,
        needs_disambiguation=needs_disambig,
    )
