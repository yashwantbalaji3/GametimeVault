# GametimeVault

A next-generation sports card platform that identifies a card from front/back
scans, aggregates every sale it can find across the internet, and goes well
beyond what apps like Cardstock offer today — with bulk-scale inventory
management and a forward-looking release calendar for sealed wax.

## What it does

1. **Scan & recognize** — Point your camera at the front and back of a card.
   We use a two-pass vision pipeline (visual embeddings + OCR) to identify the
   exact card: player, set, year, variation, parallel, serial #, and (if
   present) grading company and grade.
2. **Aggregated comps** — Every sale we can get our hands on: eBay sold
   listings, COMC, PWCC Marketplace, Goldin, Heritage, MySlabs, 130point,
   Alt, Fanatics Collect. One clean chart, one clean table.
3. **Inventory at scale** — Bulk scan, bulk edit, location/box tracking,
   cost basis, P&L, tax lots, portfolio analytics, ROI by set/player/year.
4. **Release calendar** — Every upcoming set with release date, configuration
   (hobby, retail, FOTL, etc.), projected MSRP, and projected resale for
   sealed wax based on historical comparable releases.
5. **Alerts & automations** — Price alerts, new-comp notifications, PSA pop
   report changes, release reminders.

## Why this beats Cardstock

See [`docs/FEATURES.md`](docs/FEATURES.md) for a detailed comparison. Short
version: true bulk inventory, sealed-wax projections, multi-marketplace
comps (not just eBay), portfolio analytics, pop-report tracking, and an
open API.

## Repository layout

```
backend/     FastAPI service (Python) — core API, DB, services
frontend/    Next.js web app (TypeScript)
mobile/      React Native scaffold (placeholder)
data/        Seed data (sets, releases, projections)
docs/        Architecture, roadmap, feature spec
docker-compose.yml
```

## Quickstart

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

Full stack with Postgres:

```bash
docker compose up --build
```

## Status

This repository is an actively-developed scaffold. Vision recognition,
marketplace adapters, and projection models ship with working interfaces
and deterministic stubs that the real integrations plug into. See
[`docs/ROADMAP.md`](docs/ROADMAP.md).
