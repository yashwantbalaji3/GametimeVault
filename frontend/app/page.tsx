import Link from "next/link";

export default function HomePage() {
  return (
    <div>
      <h1>The vault for serious card collectors.</h1>
      <p className="muted" style={{ maxWidth: 760, lineHeight: 1.6 }}>
        Scan a card to see comps pulled from every major marketplace — eBay,
        COMC, PWCC, Goldin, Heritage, 130point, Alt and Fanatics Collect —
        track tens of thousands of cards across boxes and binders with
        lot-level cost basis, and get a calendar of every upcoming sealed
        release with projected MSRP and resale prices.
      </p>

      <div className="grid cols-3" style={{ marginTop: 32 }}>
        <Link href="/scan" className="panel" style={{ display: "block" }}>
          <h2>Scan a card</h2>
          <p className="muted">Front + back. We match the exact card, parallel, and grade.</p>
        </Link>
        <Link href="/inventory" className="panel" style={{ display: "block" }}>
          <h2>Your vault</h2>
          <p className="muted">Bulk import, box tracking, cost basis, portfolio P&amp;L.</p>
        </Link>
        <Link href="/calendar" className="panel" style={{ display: "block" }}>
          <h2>Release calendar</h2>
          <p className="muted">What&apos;s dropping, when, MSRP, and projected resale.</p>
        </Link>
      </div>

      <h2 style={{ marginTop: 40 }}>Why GametimeVault</h2>
      <div className="grid cols-2">
        <div className="panel">
          <h3>Multi-marketplace comps</h3>
          <p className="muted">
            eBay is a floor, not a ceiling. We pull completed sales from
            eight sources and bucket them by grade so you see the true
            market — including auction houses that set the top end.
          </p>
        </div>
        <div className="panel">
          <h3>Sealed-wax projections</h3>
          <p className="muted">
            For every upcoming release we publish projected resale prices
            at Day-1, 30-day and 6-month horizons, tuned to the rookie
            class and product tier.
          </p>
        </div>
        <div className="panel">
          <h3>Inventory at scale</h3>
          <p className="muted">
            CSV import, box/slot/binder tracking, and lot-level cost basis
            (FIFO/LIFO/Specific-ID). Your portfolio, not just a checklist.
          </p>
        </div>
        <div className="panel">
          <h3>Alerts that matter</h3>
          <p className="muted">
            Price triggers, pop-report deltas, and release reminders —
            delivered push, email, or webhook.
          </p>
        </div>
      </div>
    </div>
  );
}
