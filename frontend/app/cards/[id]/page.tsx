"use client";

import { useEffect, useState } from "react";
import { api, fmtCents } from "@/lib/api";
import type { Card, CompsResponse, Sale } from "@/lib/types";

export default function CardPage({ params }: { params: { id: string } }) {
  const [card, setCard] = useState<Card | null>(null);
  const [comps, setComps] = useState<CompsResponse | null>(null);
  const [grade, setGrade] = useState<string>("");
  const [variationId, setVariationId] = useState<number | "">("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      const c = await api<Card>(`/cards/${params.id}`);
      setCard(c);
    })();
  }, [params.id]);

  useEffect(() => {
    if (!card) return;
    setLoading(true);
    const qs = new URLSearchParams();
    if (grade) qs.set("grade", grade);
    if (variationId !== "") qs.set("variation_id", String(variationId));
    api<CompsResponse>(`/pricing/cards/${card.id}?${qs.toString()}`)
      .then(setComps)
      .finally(() => setLoading(false));
  }, [card, grade, variationId]);

  if (!card) return <p className="muted">Loading…</p>;

  return (
    <div>
      <h1>
        {card.year} {card.brand} {card.set_name} #{card.card_number} — {card.player}
      </h1>
      <div className="muted">
        {card.team} · {card.sport}
        {card.rookie && <span className="pill accent" style={{ marginLeft: 8 }}>Rookie</span>}
      </div>

      <div className="panel" style={{ marginTop: 16 }}>
        <div className="grid cols-3">
          <div>
            <div className="label muted" style={{ fontSize: 11, letterSpacing: 1, textTransform: "uppercase" }}>
              Variation
            </div>
            <select value={variationId} onChange={(e) => setVariationId(e.target.value ? Number(e.target.value) : "")}>
              <option value="">Any</option>
              {card.variations.map((v) => (
                <option key={v.id} value={v.id}>
                  {v.parallel}{v.print_run ? ` /${v.print_run}` : ""}
                </option>
              ))}
            </select>
          </div>
          <div>
            <div className="label muted" style={{ fontSize: 11, letterSpacing: 1, textTransform: "uppercase" }}>
              Grade
            </div>
            <select value={grade} onChange={(e) => setGrade(e.target.value)}>
              <option value="">Any</option>
              <option>Raw</option>
              <option>PSA 10</option>
              <option>PSA 9</option>
              <option>BGS 9.5</option>
              <option>SGC 10</option>
            </select>
          </div>
        </div>
      </div>

      {loading && <p className="muted">Loading comps…</p>}

      {comps && (
        <>
          <h2>Market by grade</h2>
          <div className="panel">
            <table>
              <thead>
                <tr>
                  <th>Grade</th><th>N</th><th>Median</th><th>Mean</th><th>Min</th><th>Max</th><th>90-day trend</th>
                </tr>
              </thead>
              <tbody>
                {comps.buckets.map((b) => (
                  <tr key={b.grade}>
                    <td>{b.grade}</td>
                    <td>{b.n}</td>
                    <td>{fmtCents(b.median_cents)}</td>
                    <td>{fmtCents(b.mean_cents)}</td>
                    <td>{fmtCents(b.min_cents)}</td>
                    <td>{fmtCents(b.max_cents)}</td>
                    <td>
                      {b.last_90_trend_pct === null ? (
                        <span className="muted">—</span>
                      ) : (
                        <span className={b.last_90_trend_pct >= 0 ? "pill ok" : "pill warn"}>
                          {b.last_90_trend_pct >= 0 ? "▲" : "▼"} {Math.abs(b.last_90_trend_pct).toFixed(1)}%
                        </span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <h2>Every comp we found <span className="muted" style={{ fontSize: 13 }}>({comps.sales.length} across {comps.sources.length} sources)</span></h2>
          <div className="panel">
            <table>
              <thead>
                <tr>
                  <th>Source</th><th>Title</th><th>Grade</th><th>Price</th><th>Sold</th><th></th>
                </tr>
              </thead>
              <tbody>
                {comps.sales
                  .slice()
                  .sort((a, b) => (b.sold_at || "").localeCompare(a.sold_at || ""))
                  .map((s) => <SaleRow key={`${s.marketplace}:${s.external_id}`} sale={s} />)}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}

function SaleRow({ sale }: { sale: Sale }) {
  return (
    <tr>
      <td><span className="pill">{sale.marketplace}</span></td>
      <td>{sale.title}</td>
      <td>{sale.grade || "Raw"}</td>
      <td>{fmtCents(sale.price_cents, sale.currency)}</td>
      <td>{sale.sold_at ? new Date(sale.sold_at).toLocaleDateString() : (sale.is_active ? "Active" : "—")}</td>
      <td>{sale.url && <a href={sale.url} target="_blank" rel="noreferrer">Open ↗</a>}</td>
    </tr>
  );
}
