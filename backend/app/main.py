"""FastAPI entrypoint."""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api import scan, cards, pricing, inventory, releases, alerts
from app.db import init_db


def create_app() -> FastAPI:
    app = FastAPI(
        title="GametimeVault API",
        version=__version__,
        description=(
            "Sports-card recognition, multi-marketplace comps, "
            "inventory at scale, and a sealed-wax release calendar."
        ),
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def _startup() -> None:
        # For local dev. In production run Alembic migrations instead.
        try:
            init_db()
        except Exception:  # pragma: no cover
            pass

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "version": __version__}

    app.include_router(scan.router)
    app.include_router(cards.router)
    app.include_router(pricing.router)
    app.include_router(inventory.router)
    app.include_router(releases.router)
    app.include_router(alerts.router)

    return app


app = create_app()
