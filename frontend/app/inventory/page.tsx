"use client";

import { useEffect, useState } from "react";
import { api, apiForm, fmtCents } from "@/lib/api";

interface InventoryItem {
  id: number;
  card_id: number | null;
  location: string | null;
  slot: string | null;
  binder: string | null;
  grade: string | null;
  grading_company: string | null;
  for_sale: boolean;
  ask_cents: number | null;
  lots: { id: number; cost_cents: number; fees_cents: number; quantity: number; remaining: number }[];
}

interface PortfolioRollup {
  dimension: string;
  key: string;
  count: number;
  cost_cents: number;
  market_cents: number;
  unrealized_cents: number;
  unrealized_pct: number;
}

interface Portfolio {
  total_items: number;
  cost_cents: number;
  market_cents: number;
  unrealized_cents: number;
  unrealized_pct: number;
  by_player: PortfolioRollup[];
  by_set: PortfolioRollup[];
  by_era: PortfolioRollup[];
}

export default function InventoryPage() {
  const [items, setItems] = useState<InventoryItem[]>([]);
  const [portfolio, setPortfolio] = useState<Portfolio | null>(null);
  const [importStatus, setImportStatus] = useState<string | null>(null);

  async function refresh() {
    setItems(await api<InventoryItem[]>("/inventory"));
    setPortfolio(await api<Portfolio>("/inventory/portfolio"));
  }
  useEffect(() => { refresh(); }, []);

  async function onCSV(file: File) {
    const form = new FormData();
    form.append("file", file);
    const r = await apiForm<{ inserted: number; skipped: number; errors: string[] }>("/inventory/bulk-import-csv", form);
    setImportStatus(`${r.inserted} added · ${r.skipped} skipped · ${r.errors.length} errors`);
    refresh();
  }

  return (
    <div>
      <h1>Your vault</h1>

      {portfolio && (
        <div className="panel">
          <div className="grid cols-4">
            <Stat label="Items" value={String(portfolio.total_items)} />
            <Stat label="Cost basis" value={fmtCents(portfolio.cost_cents)} />
            <Stat label="Market value" value={fmtCents(portfolio.market_cents)} />
            <Stat
              label="Unrealized"
              value={fmtCents(portfolio.unrealized_cents)}
              sub={`${portfolio.unrealized_pct > 0 ? "+" : ""}${portfolio.unrealized_pct.toFixed(2)}%`}
              tone={portfolio.unrealized_cents >= 0 ? "ok" : "warn"}
            />
          </div>
        </div>
      )}

      <h2>Bulk import</h2>
      <div className="panel">
        <p className="muted">
          CSV with columns: <code>year, brand, set_name, card_number, player</code>,{" "}
          plus optional <code>grade, grading_company, location, slot, binder, cost_usd, fees_usd, quantity, acquired_at, source, notes</code>.
        </p>
        <input type="file" accept=".csv,text/csv" onChange={(e) => {
          const f = e.target.files?.[0];
          if (f) onCSV(f);
        }} />
        {importStatus && <p className="muted">{importStatus}</p>}
      </div>

      {portfolio && portfolio.by_player.length > 0 && (
        <>
          <h2>Top concentrations</h2>
          <div className="grid cols-2">
            <RollupTable title="By player" rows={portfolio.by_player} />
            <RollupTable title="By set" rows={portfolio.by_set} />
          </div>
          <div className="grid cols-2">
            <RollupTable title="By era" rows={portfolio.by_era} />
          </div>
        </>
      )}

      <h2>Items</h2>
      <div className="panel">
        <table>
          <thead>
            <tr>
              <th>ID</th><th>Card</th><th>Grade</th><th>Location</th><th>Cost</th><th>For sale</th>
            </tr>
          </thead>
          <tbody>
            {items.map((it) => {
              const cost = it.lots.reduce((a, l) => a + l.cost_cents + l.fees_cents, 0);
              return (
                <tr key={it.id}>
                  <td>{it.id}</td>
                  <td>{it.card_id ?? "—"}</td>
                  <td>{it.grading_company ? `${it.grading_company} ${it.grade}` : (it.grade || "Raw")}</td>
                  <td>{[it.location, it.binder, it.slot].filter(Boolean).join(" · ")}</td>
                  <td>{fmtCents(cost)}</td>
                  <td>{it.for_sale ? <span className="pill ok">Listed</span> : <span className="muted">—</span>}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {items.length === 0 && <p className="muted">Empty. Import a CSV or scan a card to start.</p>}
      </div>
    </div>
  );
}

function Stat({ label, value, sub, tone }: { label: string; value: string; sub?: string; tone?: "ok" | "warn" }) {
  return (
    <div className="stat">
      <div className="label">{label}</div>
      <div className="big">{value}</div>
      {sub && <div className={tone ? `pill ${tone}` : "muted"}>{sub}</div>}
    </div>
  );
}

function RollupTable({ title, rows }: { title: string; rows: PortfolioRollup[] }) {
  return (
    <div className="panel">
      <h3 style={{ margin: 0 }}>{title}</h3>
      <table>
        <thead>
          <tr><th>Key</th><th>N</th><th>Market</th><th>Unrealized</th></tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={`${r.dimension}-${r.key}`}>
              <td>{r.key}</td>
              <td>{r.count}</td>
              <td>{fmtCents(r.market_cents)}</td>
              <td>
                <span className={r.unrealized_cents >= 0 ? "pill ok" : "pill warn"}>
                  {r.unrealized_pct >= 0 ? "+" : ""}{r.unrealized_pct.toFixed(1)}%
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
