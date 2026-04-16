"""Inventory — user-owned cards with cost basis and location tracking."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String, Text, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class InventoryItem(Base):
    """One user-owned copy of a card (or one sealed product)."""

    __tablename__ = "inventory_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    card_id: Mapped[int | None] = mapped_column(ForeignKey("cards.id", ondelete="SET NULL"), index=True)
    variation_id: Mapped[int | None] = mapped_column(ForeignKey("card_variations.id", ondelete="SET NULL"))
    release_id: Mapped[int | None] = mapped_column(ForeignKey("releases.id", ondelete="SET NULL"))

    # Storage / organization
    location: Mapped[str | None] = mapped_column(String(128))          # "Office safe", "Box 14"
    slot: Mapped[str | None] = mapped_column(String(64))               # "Row 3, Slot 7"
    binder: Mapped[str | None] = mapped_column(String(128))
    tags: Mapped[list[str] | None] = mapped_column(JSON)

    # Grading
    grade: Mapped[str | None] = mapped_column(String(32))
    grading_company: Mapped[str | None] = mapped_column(String(16))
    cert_number: Mapped[str | None] = mapped_column(String(64))

    # For sale / listing state
    for_sale: Mapped[bool] = mapped_column(default=False)
    ask_cents: Mapped[int | None] = mapped_column(Integer)
    notes: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    lots: Mapped[list["InventoryLot"]] = relationship(back_populates="item", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_inventory_user_card", "user_id", "card_id"),
    )


class InventoryLot(Base):
    """A cost-basis lot attached to an inventory item.

    Supports FIFO / LIFO / Specific-ID accounting. When a card is sold,
    a portion (up to the full quantity) of a lot is consumed to realize
    P&L, producing a `RealizedGain` event (not modeled yet — computed).
    """

    __tablename__ = "inventory_lots"

    id: Mapped[int] = mapped_column(primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("inventory_items.id", ondelete="CASCADE"), index=True)

    acquired_at: Mapped[datetime] = mapped_column(DateTime)
    cost_cents: Mapped[int] = mapped_column(Integer)
    fees_cents: Mapped[int] = mapped_column(Integer, default=0)
    source: Mapped[str | None] = mapped_column(String(64))              # "ebay", "lcs", "trade", ...
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    remaining: Mapped[int] = mapped_column(Integer, default=1)
    note: Mapped[str | None] = mapped_column(Text)

    item: Mapped[InventoryItem] = relationship(back_populates="lots")
