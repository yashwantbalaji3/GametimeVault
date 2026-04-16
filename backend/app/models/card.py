"""Card catalog models."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import ForeignKey, Index, Integer, String, Text, JSON, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Card(Base):
    """A canonical card record — one row per (set, year, number, variation)."""

    __tablename__ = "cards"

    id: Mapped[int] = mapped_column(primary_key=True)
    sport: Mapped[str] = mapped_column(String(32), index=True)         # baseball, football, basketball, ...
    year: Mapped[int] = mapped_column(Integer, index=True)
    brand: Mapped[str] = mapped_column(String(64), index=True)         # Topps, Panini, Bowman, Upper Deck
    set_name: Mapped[str] = mapped_column(String(128), index=True)     # "Chrome", "Prizm", etc.
    card_number: Mapped[str] = mapped_column(String(32), index=True)
    player: Mapped[str] = mapped_column(String(128), index=True)
    team: Mapped[str | None] = mapped_column(String(64))
    rookie: Mapped[bool] = mapped_column(default=False)

    # CLIP embeddings live here as float[]; in production use pgvector.
    embedding: Mapped[list[float] | None] = mapped_column(JSON, nullable=True)

    image_front_url: Mapped[str | None] = mapped_column(String(512))
    image_back_url: Mapped[str | None] = mapped_column(String(512))

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    variations: Mapped[list["CardVariation"]] = relationship(back_populates="card", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_card_lookup", "year", "brand", "set_name", "card_number"),
    )


class CardVariation(Base):
    """Parallels / inserts / refractors / numbered / autos of a base card."""

    __tablename__ = "card_variations"

    id: Mapped[int] = mapped_column(primary_key=True)
    card_id: Mapped[int] = mapped_column(ForeignKey("cards.id", ondelete="CASCADE"), index=True)
    parallel: Mapped[str] = mapped_column(String(128))          # "Refractor", "Gold /50", "Superfractor"
    print_run: Mapped[int | None] = mapped_column(Integer)      # 50, 25, 10, 1 for 1/1
    autograph: Mapped[bool] = mapped_column(default=False)
    relic: Mapped[bool] = mapped_column(default=False)
    attributes: Mapped[dict | None] = mapped_column(JSON)

    card: Mapped[Card] = relationship(back_populates="variations")
