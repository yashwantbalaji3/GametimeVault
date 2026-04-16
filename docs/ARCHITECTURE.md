# Architecture

## High-level

```
 ┌──────────────┐     ┌──────────────────────────────────────────────┐
 │  Mobile app  │     │                Web app (Next.js)              │
 │ (React Native│     │  scan · card detail · inventory · calendar    │
 └──────┬───────┘     └───────────────────┬───────────────────────────┘
        │  multipart POST /scan           │  JSON over HTTPS
        ▼                                 ▼
 ┌───────────────────────────────────────────────────────────────────┐
 │                        FastAPI service                            │
 │                                                                    │
 │  /scan     ──►  VisionService ─► OCRService ─► CardMatcher ─► DB  │
 │  /cards    ──►  CardRepository                                    │
 │  /pricing  ──►  PricingAggregator ─► [ebay, comc, pwcc, 130pt,    │
 │                                        goldin, heritage, alt]     │
 │  /inventory──►  InventoryService (bulk ops, P&L, lots)            │
 │  /releases ──►  ReleaseCalendar ─► ProjectionModel                │
 │  /alerts   ──►  AlertsService (webhook + push)                    │
 └──────┬───────────────────────────────────────────────────┬────────┘
        │                                                   │
        ▼                                                   ▼
   PostgreSQL                                    Redis (cache · jobs)
   (cards, listings, inventory, releases,        + worker queue for
    users, alerts, pop_reports)                  marketplace polling
```

## Services

### VisionService (`app/services/vision.py`)
Produces a 512-d embedding for a card image using a CLIP-family model.
Embeddings are stored per-card in pgvector; a kNN query against the scan
embedding returns the top N candidate cards. This is cheap, fast, and
robust to lighting/cropping.

### OCRService (`app/services/ocr.py`)
Runs OCR on front + back. The back is where the gold is — copyright year,
card number, set name, and serial number (`/99`, `1/1`, etc.) are nearly
always printed there. We combine these extracted fields with the top-N
embedding candidates to pick the exact card.

### CardMatcher (`app/services/card_matcher.py`)
Combines embedding candidates and OCR fields into a single high-confidence
match. Falls back to asking the user to disambiguate when confidence is
below a threshold.

### PricingAggregator (`app/services/pricing_aggregator.py`)
Fan-out/fan-in over marketplace adapters. Each adapter normalizes its
response to the shared `Sale` schema. Results are merged, de-duped by
(marketplace, external_id), and cached in Redis for 15 minutes.

Adapters (`app/services/marketplaces/*`):
- `ebay.py`       — Finding + Browse API (sold & active)
- `comc.py`       — scraped listing API
- `pwcc.py`       — marketplace search
- `goldin.py`     — auction archives
- `heritage.py`   — auction archives
- `one30point.py` — 130point sales search
- `alt.py`        — Alt marketplace
- `fanatics_collect.py`

### InventoryService
Bulk import (CSV), bulk scan, bulk edit, location/box tracking, cost
basis per-lot (FIFO/LIFO/specific-ID), realized + unrealized P&L,
portfolio rollups by player/set/year/era.

### ReleaseCalendar + ProjectionModel
A curated feed of upcoming sealed products (hobby, retail, FOTL, hanger,
blaster, mega, etc.). `ProjectionModel` estimates "Day-1" and "6-month"
resale prices from historical comps of analogous products (same brand
family, same configuration, same rookie-class strength score).

## Data model (summary)

- `cards` — canonical card records (set, year, number, player, parallel,
  print_run, embedding).
- `listings` / `sales` — marketplace records, normalized.
- `inventory_items` — user-owned cards, with cost basis & location.
- `releases` — sealed product releases, with configuration & projections.
- `users`, `alerts`, `pop_reports`, `grading_jobs`.

Full SQLAlchemy models live in `backend/app/models/`.

## Security

- JWT auth for user endpoints, API keys for programmatic access.
- Marketplace credentials stored encrypted at rest (libsodium sealed box).
- No PII in logs; card images are stored in object storage with per-user
  prefixes and signed URLs.
