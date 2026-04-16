"""PSA / BGS / SGC population reports."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class PopReport(Base):
    __tablename__ = "pop_reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    card_id: Mapped[int] = mapped_column(ForeignKey("cards.id", ondelete="CASCADE"), index=True)
    company: Mapped[str] = mapped_column(String(16))         # PSA, BGS, SGC, CGC
    # grade -> count, e.g. {"10": 812, "9": 1423, ...}
    counts: Mapped[dict] = mapped_column(JSON)
    total: Mapped[int] = mapped_column(Integer)
    fetched_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)
