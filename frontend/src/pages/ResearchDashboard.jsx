import React, { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { RefreshCw } from "lucide-react";
import ControllerVisualization from "../components/ControllerVisualization";
import MetricsCharts from "../components/MetricsCharts";
import RecommendationExplanation from "../components/RecommendationExplanation";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export default function ResearchDashboard() {
  const { user } = useAuth();
  const [selectedMode, setSelectedMode] = useState("multiplicative");
  const [behavior, setBehavior] = useState(null);
  const [controller, setController] = useState(null);
  const [explanations, setExplanations] = useState(null);
  const [comparison, setComparison] = useState(null);
  const [offlineMetrics, setOfflineMetrics] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const offline = await api.getOfflineMetrics();
      setOfflineMetrics(offline);

      if (user) {
        const [sig, ctrl, exp, comp] = await Promise.all([
          api.getResearcherSignals(),
          api.getResearcherController(selectedMode),
          api.getResearcherExplanations(selectedMode),
          api.getResearcherComparison(0.4),
        ]);
        setBehavior(sig);
        setController(ctrl);
        setExplanations(exp);
        setComparison(comp);
      }
    } catch (err) {
      setError(err.message || "Failed to load researcher telemetry");
    } finally {
      setLoading(false);
    }
  }, [user, selectedMode]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Researcher Explainability Dashboard</h1>
          <p className="mt-1 text-sm text-slate-400">
            Transparent inspection of live signals Q(u), H(u), γ, category-overlap reranking,
            4-way controlled comparisons, and read-only verified Kwai26 offline benchmarks.
          </p>
        </div>
        <button
          onClick={loadAll}
          disabled={loading}
          className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-900 px-4 py-2 text-xs font-semibold text-white hover:border-blue-500"
        >
          <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
          Refresh Dashboard
        </button>
      </div>

      {error && (
        <div className="rounded-xl border border-red-500/40 bg-red-500/10 p-3 text-xs text-red-300">
          {error}
        </div>
      )}

      {!user && (
        <div className="rounded-2xl border border-blue-500/30 bg-blue-950/30 p-5 text-sm text-blue-200">
          <strong>Offline benchmark metrics are shown below.</strong> To inspect live user behavior,
          adaptive controller updates, per-video reranking math, and controlled 4-way comparisons,{" "}
          <Link to="/login" className="font-semibold underline">
            sign in
          </Link>{" "}
          and interact with the Feed.
        </div>
      )}

      {/* 6.1 User Behavior Analysis */}
      {behavior && (
        <section className="rounded-2xl border border-slate-800 bg-slate-900/80 p-5">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-white">1. Live User Behavior Analysis</h2>
            <span className="rounded-full bg-emerald-500/15 px-3 py-1 text-[11px] font-semibold text-emerald-300">
              LIVE APPLICATION INTERACTION STATISTICS
            </span>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-5">
            <div className="rounded-xl bg-slate-950 p-3">
              <div className="text-xs text-slate-400">Total Watched</div>
              <div className="mt-1 text-2xl font-bold text-white">{behavior.total_consumption_events}</div>
            </div>
            <div className="rounded-xl bg-slate-950 p-3">
              <div className="text-xs text-slate-400">Total Skips</div>
              <div className="mt-1 text-2xl font-bold text-amber-400">{behavior.total_skips}</div>
            </div>
            <div className="rounded-xl bg-slate-950 p-3">
              <div className="text-xs text-slate-400">Skip Rate</div>
              <div className="mt-1 text-2xl font-bold text-rose-400">
                {(behavior.skip_rate * 100).toFixed(1)}%
              </div>
            </div>
            <div className="rounded-xl bg-slate-950 p-3">
              <div className="text-xs text-slate-400">Avg Watch Ratio</div>
              <div className="mt-1 text-2xl font-bold text-sky-400">
                {behavior.average_watch_ratio.toFixed(3)}
              </div>
            </div>
            <div className="rounded-xl bg-slate-950 p-3">
              <div className="text-xs text-slate-400">Avg Watch Duration</div>
              <div className="mt-1 text-2xl font-bold text-emerald-400">
                {(behavior.average_watch_duration_ms / 1000).toFixed(1)}s
              </div>
            </div>
          </div>
        </section>
      )}

      {/* 6.2 Adaptive Controller Visualization */}
      {controller && behavior && (
        <ControllerVisualization
          controller={controller}
          signals={behavior.signals}
          selectedMode={selectedMode}
          onModeChange={setSelectedMode}
        />
      )}

      {/* 6.3 Recommendation Explanation */}
      {explanations && <RecommendationExplanation batch={explanations} />}

      {/* 6.4 Controlled 4-Way Recommendation Comparison */}
      {comparison && (
        <section className="rounded-2xl border border-slate-800 bg-slate-900/80 p-5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-lg font-semibold text-white">
                4. Controlled Side-by-Side Comparison (Identical Candidate Pool: {comparison.candidate_pool_size} Videos)
              </h2>
              <p className="text-xs text-slate-400">
                Default research controller: <strong>{comparison.default_controller}</strong>. All 4
                methods rank the exact same frozen candidate set and relevance scores.
              </p>
            </div>
            <span className="rounded-full bg-purple-500/15 px-3 py-1 text-[11px] font-semibold text-purple-300">
              CONTROLLED COUNTERFACTUAL COMPARISON
            </span>
          </div>

          <div className="mt-4 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
            {comparison.methods.map((m) => (
              <div key={m.method_key} className="rounded-xl border border-slate-800 bg-slate-950 p-4">
                <div className="text-xs font-bold text-blue-300">{m.label}</div>
                <div className="mt-1 flex gap-2 text-[11px] font-mono text-slate-400">
                  <span>γ = {m.controller.gamma.toFixed(4)}</span>
                  <span>•</span>
                  <span className="text-emerald-400">ILD = {m.intra_list_diversity.toFixed(3)}</span>
                  <span>•</span>
                  <span>Cats: {m.unique_categories}</span>
                </div>
                <ol className="mt-3 space-y-2 text-xs">
                  {m.items.map((item) => (
                    <li key={item.video.id} className="rounded-lg border border-slate-800/80 bg-slate-900/60 p-2">
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-white">
                          #{item.rank} {item.video.title}
                        </span>
                      </div>
                      <div className="mt-0.5 flex justify-between font-mono text-[10px] text-slate-400">
                        <span>Cat #{item.video.category_id}</span>
                        <span>Pen:{item.category_penalty.toFixed(2)} | S:{item.final_score.toFixed(3)}</span>
                      </div>
                    </li>
                  ))}
                </ol>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* 6.5 Live Charts + Strictly Separated Verified Offline Research Metrics */}
      <MetricsCharts behavior={behavior} offlineMetrics={offlineMetrics} />
    </div>
  );
}
