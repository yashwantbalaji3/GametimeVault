"""Price / pop-report / release alerts."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)

    # What is being watched
    subject_type: Mapped[str] = mapped_column(String(32))      # "card", "release", "pop_report"
    subject_id: Mapped[int] = mapped_column(Integer)

    # How to trigger
    trigger_kind: Mapped[str] = mapped_column(String(32))      # "price_above", "price_below", "pop_change", "release_near"
    threshold_cents: Mapped[int | None] = mapped_column(Integer)
    params: Mapped[dict | None] = mapped_column(JSON)

    # Delivery
    channel: Mapped[str] = mapped_column(String(16), default="push")   # push, email, webhook
    webhook_url: Mapped[str | None] = mapped_column(String(512))

    last_triggered_at: Mapped[datetime | None] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
