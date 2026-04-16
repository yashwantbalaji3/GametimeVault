"""Sale / listing records from marketplaces."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String, JSON, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Sale(Base):
    """A single sale (or active listing) observed on a marketplace."""

    __tablename__ = "sales"

    id: Mapped[int] = mapped_column(primary_key=True)
    card_id: Mapped[int | None] = mapped_column(ForeignKey("cards.id", ondelete="SET NULL"), index=True)
    variation_id: Mapped[int | None] = mapped_column(ForeignKey("card_variations.id", ondelete="SET NULL"), index=True)

    marketplace: Mapped[str] = mapped_column(String(32), index=True)    # ebay, comc, pwcc, ...
    external_id: Mapped[str] = mapped_column(String(128), index=True)   # marketplace listing id
    title: Mapped[str] = mapped_column(String(512))

    sold_at: Mapped[datetime | None] = mapped_column(DateTime, index=True)
    is_active: Mapped[bool] = mapped_column(default=False)
    price_cents: Mapped[int] = mapped_column(Integer)
    shipping_cents: Mapped[int | None] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    grade: Mapped[str | None] = mapped_column(String(32))               # "PSA 10", "BGS 9.5", "Raw"
    grading_company: Mapped[str | None] = mapped_column(String(16))     # PSA, BGS, SGC, CGC
    cert_number: Mapped[str | None] = mapped_column(String(64))

    url: Mapped[str | None] = mapped_column(String(1024))
    image_url: Mapped[str | None] = mapped_column(String(1024))
    raw: Mapped[dict | None] = mapped_column(JSON)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    __table_args__ = (
        Index("ix_sale_marketplace_ext", "marketplace", "external_id", unique=True),
    )
