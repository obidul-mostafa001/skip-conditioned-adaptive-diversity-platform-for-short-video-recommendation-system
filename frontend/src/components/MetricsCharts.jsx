import React from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export default function MetricsCharts({ behavior, offlineMetrics }) {
  const catData = behavior?.category_distribution || [];
  const testAblations = offlineMetrics?.test_ablation_results || [];

  return (
    <div className="space-y-6">
      {/* Live Category Distribution */}
      {behavior && (
        <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-5">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-semibold text-white">Live Session Category Exposure</h3>
              <p className="text-xs text-slate-400">
                Real-time interaction counts from your current account (Live Application Data)
              </p>
            </div>
            <span className="rounded-full bg-emerald-500/15 px-3 py-1 text-[11px] font-semibold text-emerald-300">
              LIVE TELEMETRY
            </span>
          </div>

          {catData.length === 0 ? (
            <p className="mt-4 text-sm text-slate-400">
              Watch or skip a few videos on the Feed page to populate live category analytics.
            </p>
          ) : (
            <div className="mt-4 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={catData} margin={{ top: 10, right: 16, left: -12, bottom: 20 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="category_name" tick={{ fill: "#94a3b8", fontSize: 10 }} angle={-15} textAnchor="end" />
                  <YAxis allowDecimals={false} tick={{ fill: "#94a3b8", fontSize: 11 }} />
                  <Tooltip contentStyle={{ backgroundColor: "#0f172a", border: "1px solid #334155" }} />
                  <Bar dataKey="count" name="Interactions" fill="#6366f1" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      )}

      {/* Verified Offline Kwai26 Benchmark Results */}
      {offlineMetrics && (
        <div className="rounded-2xl border border-amber-500/30 bg-slate-900/80 p-5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-base font-semibold text-white">
                Verified Offline Benchmark Results ({offlineMetrics.dataset_name})
              </h3>
              <p className="mt-0.5 text-xs text-slate-400">{offlineMetrics.integrity_notice}</p>
            </div>
            <span className="rounded-full bg-amber-500/15 px-3 py-1 text-[11px] font-semibold text-amber-300">
              OFFLINE RESEARCH BENCHMARK (READ-ONLY)
            </span>
          </div>

          {/* Candidate Recall KPIs */}
          <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
            <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
              <div className="text-[11px] text-slate-400">Val Candidate Recall@500</div>
              <div className="mt-1 text-lg font-bold text-white">
                {(offlineMetrics.candidate_generation_diagnostics.val_candidate_recall_at_500 * 100).toFixed(2)}%
              </div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
              <div className="text-[11px] text-slate-400">Test Candidate Recall@500</div>
              <div className="mt-1 text-lg font-bold text-white">
                {(offlineMetrics.candidate_generation_diagnostics.test_interaction_recall_at_500 * 100).toFixed(2)}%
              </div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
              <div className="text-[11px] text-slate-400">Top-500 Unique Categories</div>
              <div className="mt-1 text-lg font-bold text-white">
                {offlineMetrics.candidate_generation_diagnostics.top500_unique_categories}
              </div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
              <div className="text-[11px] text-slate-400">Effective Category Count (1/HHI)</div>
              <div className="mt-1 text-lg font-bold text-white">
                {offlineMetrics.candidate_generation_diagnostics.top500_effective_category_count}
              </div>
            </div>
          </div>

          {/* Test Set Ablation ILD Chart */}
          <div className="mt-5 h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={testAblations} margin={{ top: 10, right: 16, left: -12, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="mode" tick={{ fill: "#94a3b8", fontSize: 11 }} />
                <YAxis domain={[0.9, 1.0]} tick={{ fill: "#94a3b8", fontSize: 11 }} />
                <Tooltip contentStyle={{ backgroundColor: "#0f172a", border: "1px solid #334155" }} />
                <Legend />
                <Bar dataKey="ild" name="Test Intra-List Diversity (ILD)" fill="#10b981" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Exact Offline Table */}
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400">
                  <th className="py-2">Test Mode</th>
                  <th className="py-2 font-mono">NDCG@5</th>
                  <th className="py-2 font-mono">Precision@5</th>
                  <th className="py-2 font-mono">Recall@5</th>
                  <th className="py-2 font-mono">ILD</th>
                  <th className="py-2 font-mono">Catalog Coverage</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {testAblations.map((row) => (
                  <tr key={row.mode}>
                    <td className="py-2 font-medium text-white">{row.mode}</td>
                    <td className="py-2 font-mono text-slate-300">{row.ndcg_at_5.toFixed(4)}</td>
                    <td className="py-2 font-mono text-slate-300">{row.precision_at_5.toFixed(4)}</td>
                    <td className="py-2 font-mono text-slate-300">{row.recall_at_5.toFixed(4)}</td>
                    <td className="py-2 font-mono text-emerald-400">{row.ild.toFixed(4)}</td>
                    <td className="py-2 font-mono text-slate-300">{row.catalog_coverage.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
