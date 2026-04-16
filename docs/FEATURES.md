# Feature Spec — what we do that Cardstock doesn't

Cardstock today is essentially an eBay-comps-on-scan app with light
collection tracking. GametimeVault is a platform.

| Feature                               | Cardstock  | GametimeVault |
| ------------------------------------- | :--------: | :-----------: |
| Scan front + back recognition         |     ✓      |       ✓       |
| eBay sold comps                       |     ✓      |       ✓       |
| **Multi-marketplace comps** (COMC, PWCC, Goldin, Heritage, 130pt, Alt, Fanatics Collect) | ✗ | ✓ |
| **Bulk scan** (stack-feed mode)       |   partial  |       ✓       |
| **Bulk CSV import/export**            |     ✗      |       ✓       |
| **Location / box / binder tracking**  |     ✗      |       ✓       |
| **Cost basis & tax lots** (FIFO/LIFO/SpecID) | ✗   |       ✓       |
| **Realized + unrealized P&L**         |     ✗      |       ✓       |
| Portfolio analytics (by player/set/era) | ✗        |       ✓       |
| **Sealed-wax release calendar**       |     ✗      |       ✓       |
| **Projected MSRP + resale for wax**   |     ✗      |       ✓       |
| **PSA pop-report change alerts**      |     ✗      |       ✓       |
| **Price alerts** (above/below/delta)  |   partial  |       ✓       |
| Grading submission tracker            |     ✗      |       ✓       |
| **Open API**                          |     ✗      |       ✓       |
| Webhook/Zapier-style automations      |     ✗      |       ✓       |
| Multi-user / team vaults              |     ✗      |       ✓       |
| Social (wishlists, trade lists)       |   partial  |       ✓       |
| Offline scan queue                    |     ✗      |       ✓       |

## Headline differentiators

### 1. True bulk inventory
Stack-feed scanning: point the camera at a cut stack, we detect card
boundaries frame-by-frame, dedupe, and ingest tens-to-hundreds per
minute. CSV import for people migrating off spreadsheets.

### 2. Sealed-wax calendar with projections
For each upcoming release we publish:
- confirmed release date (with source link)
- every configuration (hobby box, FOTL, jumbo, retail blaster, mega, hanger, cello)
- confirmed MSRP *and* projected resale for each configuration at
  Day-1, 30-day, 6-month horizons
- projection uses analogous historical releases (same brand family,
  same product tier, same rookie class strength) + current pre-sell
  comps from major breakers.

### 3. Multi-marketplace comps
A single chart that tags each comp with its source. eBay sold alone is
not enough — PWCC, Goldin, and Heritage set the ceiling on high-end
stuff; 130point deduplicates and surfaces best bids.

### 4. Portfolio-grade analytics
Treat a collection like a portfolio: cost basis per-lot, realized vs
unrealized gains, concentration by player/era, sector heatmaps
(vintage vs modern, auto vs base, graded vs raw).

### 5. Pop-report delta alerts
Watch PSA/BGS/SGC pop reports for cards you own or watch; alert when a
new 10 drops or when a population milestone is hit. These events move
prices — missing them costs money.

## Nice-to-haves on the roadmap

- **AR overlay**: point camera at a card, see live comps floating over it.
- **Trade-balancer**: drop two sets of cards on a trade page, see
  instant market-value delta.
- **Condition grader**: centering / corner / edge / surface pre-grade
  score from a scan, calibrated to PSA outcomes.
- **Breakdown view for sealed**: expected value per hit slot given
  current singles prices (the classic "should I rip or sell sealed?"
  calculator, but updated nightly).
