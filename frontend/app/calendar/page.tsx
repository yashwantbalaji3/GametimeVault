"use client";

import { useEffect, useMemo, useState } from "react";
import { api, fmtCents } from "@/lib/api";
import type { Release, Projection } from "@/lib/types";

export default function CalendarPage() {
  const [releases, setReleases] = useState<Release[]>([]);
  const [sport, setSport] = useState("");

  useEffect(() => {
    const qs = sport ? `?sport=${encodeURIComponent(sport)}` : "";
    api<Release[]>(`/releases${qs}`).then(setReleases);
  }, [sport]);

  const grouped = useMemo(() => {
    const byMonth: Record<string, Release[]> = {};
    for (const r of releases) {
      const d = new Date(r.release_date);
      const key = d.toLocaleString(undefined, { month: "long", year: "numeric" });
      (byMonth[key] ||= []).push(r);
    }
    return byMonth;
  }, [releases]);

  return (
    <div>
      <h1>Release calendar</h1>
      <p className="muted">Every upcoming sealed product, MSRP, and projected resale at Day-1, 30-day and 6-month horizons.</p>

      <div className="panel">
        <select value={sport} onChange={(e) => setSport(e.target.value)}>
          <option value="">All sports</option>
          <option>baseball</option>
          <option>basketball</option>
          <option>football</option>
          <option>hockey</option>
        </select>
      </div>

      {Object.entries(grouped).map(([month, items]) => (
        <section key={month}>
          <h2>{month}</h2>
          <div className="grid">
            {items.map((rel) => <ReleaseCard key={rel.id} rel={rel} />)}
          </div>
        </section>
      ))}

      {releases.length === 0 && <p className="muted">Nothing upcoming in the current filter.</p>}
    </div>
  );
}

function ReleaseCard({ rel }: { rel: Release }) {
  return (
    <div className="panel">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
        <div>
          <div className="big">{rel.year} {rel.brand} {rel.product}</div>
          <div className="muted">
            {new Date(rel.release_date).toLocaleDateString(undefined, { weekday: "short", month: "long", day: "numeric" })}
            {" · "}{rel.sport}
            {rel.product_tier && <span className="pill" style={{ marginLeft: 8 }}>{rel.product_tier}</span>}
            {rel.rookie_class_score !== null && (
              <span className="pill accent" style={{ marginLeft: 6 }}>
                rookie class {(rel.rookie_class_score * 100).toFixed(0)}
              </span>
            )}
          </div>
        </div>
      </div>

      <table style={{ marginTop: 12 }}>
        <thead>
          <tr>
            <th>Configuration</th>
            <th>MSRP</th>
            <th>Day 1</th>
            <th>30 days</th>
            <th>6 months</th>
          </tr>
        </thead>
        <tbody>
          {rel.configurations.map((cfg) => {
            const byHorizon: Record<string, Projection | undefined> = {};
            for (const p of cfg.projections) byHorizon[p.horizon] = p;
            return (
              <tr key={cfg.id}>
                <td>{prettyConfig(cfg.configuration)}</td>
                <td>{cfg.msrp_cents !== null ? fmtCents(cfg.msrp_cents) : "—"}</td>
                <td>{renderProjection(byHorizon.day1, cfg.msrp_cents)}</td>
                <td>{renderProjection(byHorizon.m1, cfg.msrp_cents)}</td>
                <td>{renderProjection(byHorizon.m6, cfg.msrp_cents)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function renderProjection(p: Projection | undefined, msrpCents: number | null) {
  if (!p) return <span className="muted">—</span>;
  const delta = msrpCents ? ((p.projected_cents - msrpCents) / msrpCents) * 100 : null;
  return (
    <div>
      <div>{fmtCents(p.projected_cents)}</div>
      {p.low_cents !== null && p.high_cents !== null && (
        <div className="muted" style={{ fontSize: 12 }}>
          {fmtCents(p.low_cents)} – {fmtCents(p.high_cents)}
        </div>
      )}
      {delta !== null && (
        <span className={delta >= 0 ? "pill ok" : "pill warn"}>
          {delta >= 0 ? "+" : ""}{delta.toFixed(0)}% vs MSRP
        </span>
      )}
    </div>
  );
}

function prettyConfig(c: string): string {
  return c.replaceAll("_", " ").replace(/\b\w/g, (m) => m.toUpperCase());
}
