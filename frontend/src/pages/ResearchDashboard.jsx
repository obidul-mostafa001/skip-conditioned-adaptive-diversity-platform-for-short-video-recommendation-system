import Activity from "../components/Activity";
import React, { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

function Grid({ columns, rows }) {
  return (
    <div className="my-5 overflow-x-auto">
      <table className="w-full whitespace-nowrap text-left text-sm tabular-nums">
        <thead className="text-teal-300">
          <tr>
            {columns.map((c) => (
              <th className="p-3" key={c}>
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i} className="border-t border-slate-800">
              {row.map((x, j) => (
                <td key={j} className="p-3">
                  {x}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
const fmt = (x) => x.toFixed(4);
export default function ResearchDashboard() {
  const { user } = useAuth();
  const [live, setLive] = useState(null),
    [paper, setPaper] = useState(null),
    [error, setError] = useState("");
  const [mode, select] = useState("qh"),
    [k, depth] = useState(10),
    [revision, reload] = useState(0);
  useEffect(() => {
    api
      .getValidationSummary()
      .then(setPaper)
      .catch(() => setPaper(false));
  }, []);
  useEffect(() => {
    let active = true;
    setLive(null);
    setError("");
    if (user)
      api
        .getResearcherComparison()
        .then((x) => {
          if (active) setLive(x);
        })
        .catch((e) => {
          if (active) setError(e.message);
        });
    return () => {
      active = false;
    };
  }, [user, revision]);
  const arm = live?.methods.find((m) => m.method_key === mode);
  const panel = "mt-6 rounded-2xl border border-slate-800 bg-slate-900 p-5";
  return (
    <main className="mx-auto max-w-6xl px-4 py-10 text-slate-200">
      <h1 className="text-3xl font-semibold">Feed insights</h1>
      {user && <Activity key={revision} />}
      <section className={panel}>
        <div className="flex flex-wrap items-center justify-between gap-4">
          <h2 className="text-xl font-semibold">Live comparison</h2>
          {user && (
            <button
              className="text-teal-300"
              onClick={() => reload((x) => x + 1)}
            >
              Refresh snapshot ↻
            </button>
          )}
        </div>
        {!user ? (
          <Link to="/login" className="text-teal-300">
            Sign in to inspect your feed →
          </Link>
        ) : (
          error || (!live ? "Loading…" : null)
        )}
        {live && arm && (
          <>
            <p className="my-4 text-amber-300">{live.data_source_label}</p>
            <p>
              {live.candidate_pool_size} candidates ·{" "}
              {live.signals.effective_history_count} recent plays · Q{" "}
              {fmt(live.signals.q_value)} · H {fmt(live.signals.h_value)} ·
              Snapshot {live.snapshot_id.slice(0, 8)}
            </p>
            <div className="mt-5 flex gap-2">
              {[5, 10, 20].map((x) => (
                <button
                  key={x}
                  aria-pressed={x === k}
                  className={
                    "rounded-lg px-4 py-2 " +
                    (x === k ? "bg-teal-300 text-slate-950" : "bg-slate-800")
                  }
                  onClick={() => depth(x)}
                >
                  Top {x}
                </button>
              ))}
            </div>
            <Grid
              columns={[
                "Inspect method",
                "Coefficient rule",
                "Capped g",
                "List size",
                "Distinct tags",
                "First video",
              ]}
              rows={live.methods.map((m) => {
                const items = m.items.slice(0, k);
                return [
                  <button
                    className={
                      mode === m.method_key
                        ? "font-bold text-teal-300"
                        : "underline"
                    }
                    onClick={() => select(m.method_key)}
                  >
                    {m.label}
                  </button>,
                  m.controller.formula,
                  fmt(m.controller.gamma),
                  items.length,
                  new Set(items.map((i) => i.video.category_id)).size,
                  items[0]?.video.title || "—",
                ];
              })}
            />
            <h3 className="text-lg font-semibold">
              {arm.label} · score breakdown
            </h3>
            <p className="mt-2 text-sm text-slate-400">
              Base = 0.75 × normalized CF + 0.25 × normalized hybrid. Each
              repeated tag costs g / (1 − g) once.
            </p>
            <Grid
              columns={[
                "Rank",
                "Video",
                "Tag",
                "CF",
                "Hybrid",
                "Base",
                "Cost",
                "Final",
              ]}
              rows={arm.items
                .slice(0, k)
                .map((i) => [
                  i.rank,
                  i.video.title,
                  i.video.category_name,
                  ...[
                    i.cf_score,
                    i.hybrid_score,
                    i.relevance_score,
                    i.category_penalty,
                    i.final_score,
                  ].map(fmt),
                ])}
            />
            {!arm.items.length && "No unseen items remain."}
          </>
        )}
      </section>
      <section className={panel}>
        <p className="text-xs uppercase tracking-widest text-teal-300">
          Kwai26 · Development validation · Static paper results
        </p>
        <h2 className="my-4 text-xl font-semibold">Target recovery at ten</h2>
        {paper === false
          ? "Validation summary unavailable"
          : paper &&
            paper.split === "development_validation" && (
              <>
                <p>
                  Top-500 retrieval reached {paper.reached} of {paper.users}{" "}
                  users (6.76%) and {paper.retrieved} of {paper.targets}{" "}
                  effective targets.
                </p>
                <Grid
                  columns={[
                    "Method",
                    "NDCG@10",
                    "Users with hits",
                    "Mean distinct tags",
                  ]}
                  rows={paper.rows.map((r) => [
                    r.label,
                    r.ndcg.toFixed(6),
                    r.hits,
                    r.tags.toFixed(3),
                  ])}
                />
                <p className="text-sm text-slate-300">
                  Against repetition alone, QH changed tag counts for 774 users
                  and NDCG for three. Personalized skip benefit and relevance
                  non-inferiority at the 5% margin remain unestablished.
                </p>
              </>
            )}
      </section>
    </main>
  );
}
