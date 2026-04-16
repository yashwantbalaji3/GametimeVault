"use client";

import { useState } from "react";
import Link from "next/link";
import { apiForm } from "@/lib/api";
import type { ScanResponse } from "@/lib/types";

export default function ScanPage() {
  const [front, setFront] = useState<File | null>(null);
  const [back, setBack] = useState<File | null>(null);
  const [result, setResult] = useState<ScanResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit() {
    if (!front || !back) return;
    setLoading(true); setError(null); setResult(null);
    try {
      const form = new FormData();
      form.append("front", front);
      form.append("back", back);
      const r = await apiForm<ScanResponse>("/scan", form);
      setResult(r);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1>Scan a card</h1>
      <p className="muted">Upload the front and back. We identify the exact card, any parallel, and the grade if visible.</p>

      <div className="grid cols-2">
        <Dropzone label="Front" file={front} setFile={setFront} />
        <Dropzone label="Back" file={back} setFile={setBack} />
      </div>

      <div style={{ marginTop: 16 }}>
        <button className="btn" disabled={!front || !back || loading} onClick={submit}>
          {loading ? "Scanning…" : "Identify card"}
        </button>
      </div>

      {error && <div className="panel" style={{ color: "var(--warn)" }}>{error}</div>}

      {result && (
        <div style={{ marginTop: 24 }}>
          <h2>Best match</h2>
          {result.best_match ? (
            <div className="panel">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <div>
                  <div className="big">
                    {result.best_match.card.year} {result.best_match.card.brand}{" "}
                    {result.best_match.card.set_name} #{result.best_match.card.card_number}
                  </div>
                  <div className="muted">{result.best_match.card.player}</div>
                  <div style={{ marginTop: 8 }}>
                    {result.best_match.reasons.map((r, i) => (
                      <span key={i} className="pill" style={{ marginRight: 6 }}>{r}</span>
                    ))}
                  </div>
                </div>
                <div className="stat" style={{ alignItems: "flex-end" }}>
                  <div className="label">Confidence</div>
                  <div className="big">{Math.round(result.best_match.score * 100)}%</div>
                  {result.needs_disambiguation && (
                    <span className="pill warn">Needs confirmation</span>
                  )}
                </div>
              </div>
              <div style={{ marginTop: 12 }}>
                <Link className="btn secondary" href={`/cards/${result.best_match.card.id}`}>
                  View card & comps →
                </Link>
              </div>
            </div>
          ) : (
            <div className="panel">No match. Try clearer scans, better lighting.</div>
          )}

          <h2>Other candidates</h2>
          <div className="panel">
            <table>
              <thead>
                <tr>
                  <th>Card</th><th>Player</th><th>Confidence</th>
                </tr>
              </thead>
              <tbody>
                {result.candidates.map((c) => (
                  <tr key={c.card.id}>
                    <td>
                      <Link href={`/cards/${c.card.id}`}>
                        {c.card.year} {c.card.brand} {c.card.set_name} #{c.card.card_number}
                      </Link>
                    </td>
                    <td>{c.card.player}</td>
                    <td>{Math.round(c.score * 100)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <h2>OCR extraction</h2>
          <div className="panel">
            <div className="grid cols-4">
              <Stat label="Card #" value={result.ocr.card_number || "—"} />
              <Stat label="Year" value={String(result.ocr.year ?? "—")} />
              <Stat label="Set" value={result.ocr.set_name || "—"} />
              <Stat label="Serial" value={result.ocr.serial_number || "—"} />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function Dropzone({
  label, file, setFile,
}: { label: string; file: File | null; setFile: (f: File | null) => void }) {
  return (
    <label className="drop">
      <div className="muted" style={{ fontSize: 12, letterSpacing: 1, textTransform: "uppercase" }}>
        {label}
      </div>
      <div style={{ marginTop: 8 }}>
        {file ? file.name : "Click or drop an image"}
      </div>
      <input
        type="file" accept="image/*"
        style={{ display: "none" }}
        onChange={(e) => setFile(e.target.files?.[0] ?? null)}
      />
    </label>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="stat">
      <div className="label">{label}</div>
      <div>{value}</div>
    </div>
  );
}
