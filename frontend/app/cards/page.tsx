"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import type { CardSummary } from "@/lib/types";

export default function CatalogPage() {
  const [q, setQ] = useState("");
  const [rows, setRows] = useState<CardSummary[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const t = setTimeout(async () => {
      setLoading(true);
      try {
        const data = await api<CardSummary[]>(`/cards${q ? `?q=${encodeURIComponent(q)}` : ""}`);
        setRows(data);
      } finally {
        setLoading(false);
      }
    }, 200);
    return () => clearTimeout(t);
  }, [q]);

  return (
    <div>
      <h1>Catalog</h1>
      <div className="panel">
        <input
          placeholder="Search player, set, brand…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
      </div>

      <div className="panel">
        {loading && <p className="muted">Loading…</p>}
        <table>
          <thead>
            <tr>
              <th>Year</th><th>Brand</th><th>Set</th><th>#</th><th>Player</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((c) => (
              <tr key={c.id}>
                <td>{c.year}</td>
                <td>{c.brand}</td>
                <td>{c.set_name}</td>
                <td>
                  <Link href={`/cards/${c.id}`}>{c.card_number}</Link>
                </td>
                <td>{c.player}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {!loading && rows.length === 0 && <p className="muted">No results.</p>}
      </div>
    </div>
  );
}
