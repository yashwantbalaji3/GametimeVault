# Roadmap

## Phase 0 — Scaffold (this commit)
- Monorepo layout, FastAPI service, Next.js web app
- Data models, seed data, docker-compose
- Marketplace adapter interface with deterministic stubs
- Scan pipeline with embedding + OCR placeholders
- Release calendar with projection model (heuristic)

## Phase 1 — Recognition MVP
- Integrate a real CLIP checkpoint for embeddings (OpenCLIP ViT-L/14)
- Stand up pgvector and backfill embeddings for 2020–2026 base sets
- OCR via PaddleOCR (fast, good on small print on card backs)
- Ship iOS TestFlight build of the React Native scanner

## Phase 2 — Comps aggregation
- eBay Browse + Finding (sold) API live
- 130point scrape adapter
- COMC listings live
- PWCC / Goldin / Heritage archives live (auction-level granularity)
- Redis-backed cache, background refresh worker

## Phase 3 — Inventory at scale
- CSV import / export
- Stack-feed bulk scan mode
- Cost basis lots + realized/unrealized P&L
- Portfolio analytics dashboard

## Phase 4 — Release calendar + projections
- Editorial pipeline for confirmed releases + sources
- Projection model v2: regression over analogous releases with
  configurable rookie-class strength scoring
- "Rip vs sell sealed" EV calculator

## Phase 5 — Alerts & automation
- Price alerts (threshold / delta / window)
- Pop report change alerts (PSA + BGS + SGC)
- Webhooks + Zapier integration
- Public API (rate-limited, API-key auth)

## Phase 6 — Social & trading
- Public wishlists, trade lists
- Trade balancer
- Team/multi-user vaults
