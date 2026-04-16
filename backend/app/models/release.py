"""Sealed product releases + pricing projections."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Index, Integer, String, Text, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Release(Base):
    """An upcoming (or released) sealed product."""

    __tablename__ = "releases"

    id: Mapped[int] = mapped_column(primary_key=True)
    sport: Mapped[str] = mapped_column(String(32), index=True)
    brand: Mapped[str] = mapped_column(String(64), index=True)
    product: Mapped[str] = mapped_column(String(128), index=True)         # "Topps Chrome"
    year: Mapped[int] = mapped_column(Integer, index=True)
    release_date: Mapped[date] = mapped_column(Date, index=True)
    checklist_url: Mapped[str | None] = mapped_column(String(512))
    announcement_url: Mapped[str | None] = mapped_column(String(512))
    notes: Mapped[str | None] = mapped_column(Text)

    # Rookie class / product tier metadata used by the projection model.
    rookie_class_score: Mapped[float | None] = mapped_column(Float)       # 0.0 (weak) – 1.0 (loaded)
    product_tier: Mapped[str | None] = mapped_column(String(32))          # flagship, premium, hi-end, retail-only

    configurations: Mapped[list["ReleaseConfiguration"]] = relationship(back_populates="release", cascade="all, delete-orphan")


class ReleaseConfiguration(Base):
    """A single SKU/configuration of a release (hobby box, FOTL, mega, etc.)."""

    __tablename__ = "release_configurations"

    id: Mapped[int] = mapped_column(primary_key=True)
    release_id: Mapped[int] = mapped_column(ForeignKey("releases.id", ondelete="CASCADE"), index=True)
    configuration: Mapped[str] = mapped_column(String(64))                 # "hobby_box", "fotl_box", "retail_blaster"
    msrp_cents: Mapped[int | None] = mapped_column(Integer)
    pack_count: Mapped[int | None] = mapped_column(Integer)
    cards_per_pack: Mapped[int | None] = mapped_column(Integer)
    attributes: Mapped[dict | None] = mapped_column(JSON)

    release: Mapped[Release] = relationship(back_populates="configurations")
    projections: Mapped[list["ReleaseProjection"]] = relationship(back_populates="configuration", cascade="all, delete-orphan")


class ReleaseProjection(Base):
    """Projected resale prices at a given horizon.

    Horizons: day1 (first week), m1 (30 days post-release), m6 (6 months post-release).
    """

    __tablename__ = "release_projections"

    id: Mapped[int] = mapped_column(primary_key=True)
    configuration_id: Mapped[int] = mapped_column(ForeignKey("release_configurations.id", ondelete="CASCADE"), index=True)
    horizon: Mapped[str] = mapped_column(String(8))                        # "day1" | "m1" | "m6"
    projected_cents: Mapped[int] = mapped_column(Integer)
    low_cents: Mapped[int | None] = mapped_column(Integer)
    high_cents: Mapped[int | None] = mapped_column(Integer)
    confidence: Mapped[float | None] = mapped_column(Float)                # 0..1
    methodology: Mapped[str | None] = mapped_column(Text)
    generated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    configuration: Mapped[ReleaseConfiguration] = relationship(back_populates="projections")

    __table_args__ = (
        Index("ix_projection_lookup", "configuration_id", "horizon"),
    )
