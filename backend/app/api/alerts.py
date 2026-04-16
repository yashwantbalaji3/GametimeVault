"""Alerts endpoints — price, pop-report, release."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.models.alert import Alert


router = APIRouter(prefix="/alerts", tags=["alerts"])


def _current_user_id(x_user_id: int | None = Header(default=1)) -> int:
    return x_user_id or 1


class AlertIn(BaseModel):
    subject_type: str
    subject_id: int
    trigger_kind: str
    threshold_cents: int | None = None
    params: dict | None = None
    channel: str = "push"
    webhook_url: str | None = None


class AlertOut(BaseModel):
    id: int
    subject_type: str
    subject_id: int
    trigger_kind: str
    threshold_cents: int | None
    params: dict | None
    channel: str
    webhook_url: str | None


@router.get("", response_model=list[AlertOut])
def list_alerts(
    user_id: int = Depends(_current_user_id),
    db: Session = Depends(get_db),
):
    rows = db.query(Alert).filter(Alert.user_id == user_id).all()
    return [
        AlertOut(
            id=r.id, subject_type=r.subject_type, subject_id=r.subject_id,
            trigger_kind=r.trigger_kind, threshold_cents=r.threshold_cents,
            params=r.params, channel=r.channel, webhook_url=r.webhook_url,
        )
        for r in rows
    ]


@router.post("", response_model=AlertOut)
def create_alert(
    payload: AlertIn,
    user_id: int = Depends(_current_user_id),
    db: Session = Depends(get_db),
):
    alert = Alert(
        user_id=user_id,
        subject_type=payload.subject_type,
        subject_id=payload.subject_id,
        trigger_kind=payload.trigger_kind,
        threshold_cents=payload.threshold_cents,
        params=payload.params,
        channel=payload.channel,
        webhook_url=payload.webhook_url,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return AlertOut(
        id=alert.id, subject_type=alert.subject_type, subject_id=alert.subject_id,
        trigger_kind=alert.trigger_kind, threshold_cents=alert.threshold_cents,
        params=alert.params, channel=alert.channel, webhook_url=alert.webhook_url,
    )


@router.delete("/{alert_id}", status_code=204)
def delete_alert(
    alert_id: int,
    user_id: int = Depends(_current_user_id),
    db: Session = Depends(get_db),
):
    alert = db.get(Alert, alert_id)
    if not alert or alert.user_id != user_id:
        raise HTTPException(404, "not found")
    db.delete(alert)
    db.commit()
