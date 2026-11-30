import React from "react";
import { Link } from "react-router-dom";
import { Activity, ArrowRight, Compass, Cpu, Eye, Layers, ShieldCheck } from "lucide-react";

export default function Home() {
  const steps = [
    { step: "1", title: "Top-500 Popularity Pool", desc: "Retrieves top popular unseen candidates while filtering out watched items." },
    { step: "2", title: "Relevance Scoring", desc: "Rel(u,v) = 0.9 × CF_score(u,v) + 0.1 × Popularity_score(v)" },
    { step: "3", title: "User Signals Q(u) & H(u)", desc: "Computes trailing skip severity Q(u) and pairwise category homogeneity H(u) over W = 5." },
    { step: "4", title: "Adaptive γ Controller", desc: "Maps (Q, H) through sigmoid controller to scale diversity weight γ ∈ [0.1, 0.7]." },
    { step: "5", title: "Category-Overlap Reranking", desc: "Selects Top-5 via Score(v) = (1 - γ)Rel(v) - γ·CategoryPenalty(v)." },
  ];

  return (
    <div className="mx-auto max-w-7xl px-4 py-10">
      {/* Hero */}
      <section className="rounded-3xl border border-slate-800 bg-gradient-to-br from-slate-900 via-slate-900 to-blue-950/40 p-8 sm:p-12">
        <span className="inline-flex items-center gap-2 rounded-full border border-blue-500/30 bg-blue-500/10 px-3 py-1 text-xs font-semibold text-blue-300">
          Academic Research Demonstration Platform • Kwai26 Methodology
        </span>
        <h1 className="mt-4 max-w-4xl text-3xl font-bold tracking-tight text-white sm:text-5xl">
          Skip-Conditioned Adaptive Diversity Control for Short-Video Recommendation
        </h1>
        <p className="mt-4 max-w-3xl text-base leading-relaxed text-slate-300">
          In auto-playing short-video feeds, passive negative feedback (skipping early) is ambiguous:
          a skip can indicate item-level disinterest or session-level repetition fatigue. This platform
          faithfully demonstrates our research pipeline—computing live skip severity <strong>Q(u)</strong> and
          recent category homogeneity <strong>H(u)</strong> to dynamically adjust diversity weight{" "}
          <strong>γ</strong> during Top-5 category-overlap-penalty reranking.
        </p>

        <div className="mt-8 flex flex-wrap gap-4">
          <Link
            to="/feed"
            className="inline-flex items-center gap-2 rounded-xl bg-blue-600 px-6 py-3 text-sm font-semibold text-white shadow-lg shadow-blue-600/20 transition hover:bg-blue-500"
          >
            <Compass className="h-4 w-4" />
            Explore Recommendations
            <ArrowRight className="h-4 w-4" />
          </Link>
          <Link
            to="/research"
            className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-900 px-6 py-3 text-sm font-semibold text-slate-100 transition hover:border-blue-500"
          >
            <Activity className="h-4 w-4" />
            Open Researcher Dashboard
          </Link>
        </div>
      </section>

      {/* Visual Architecture Pipeline Diagram */}
      <section className="mt-12">
        <h2 className="text-xl font-bold text-white">How the Adaptive Recommendation Pipeline Works</h2>
        <p className="mt-1 text-sm text-slate-400">
          Every stage below runs verbatim in our modular Python recommendation engine—no hardcoded or random lists.
        </p>
        <div className="mt-5 grid gap-4 md:grid-cols-5">
          {steps.map((s) => (
            <div key={s.step} className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4">
              <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-blue-600/20 text-xs font-bold text-blue-300">
                {s.step}
              </div>
              <h3 className="mt-3 text-sm font-semibold text-white">{s.title}</h3>
              <p className="mt-1.5 text-xs leading-relaxed text-slate-400">{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Research Objectives & Platform Features */}
      <section className="mt-12 grid gap-6 md:grid-cols-3">
        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
          <Cpu className="h-6 w-6 text-blue-400" />
          <h3 className="mt-3 text-base font-semibold text-white">Dual Controller Comparison</h3>
          <p className="mt-2 text-sm text-slate-400">
            Compare the multiplicative default <code className="text-blue-300">sigmoid(2QH - 1)</code> against
            the additive formulation <code className="text-blue-300">sigmoid(Q + H - 1)</code>, fixed-γ, and
            relevance-only baselines over the exact same candidate pool.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
          <Eye className="h-6 w-6 text-emerald-400" />
          <h3 className="mt-3 text-base font-semibold text-white">Full Algorithmic Transparency</h3>
          <p className="mt-2 text-sm text-slate-400">
            Inspect every recommended video&apos;s CF score, normalized popularity, category overlap penalty,
            live γ output, and final reranking score in real time.
          </p>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-6">
          <ShieldCheck className="h-6 w-6 text-amber-400" />
          <h3 className="mt-3 text-base font-semibold text-white">Strict Research Integrity</h3>
          <p className="mt-2 text-sm text-slate-400">
            Verified Kwai26 offline benchmark metrics are strictly separated from live demonstration
            interactions. Demo media assets are clearly labeled and kept separate from Kwai26 logs.
          </p>
        </div>
      </section>

      {/* Key Mathematical Formulas Reference */}
      <section className="mt-12 rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
        <div className="flex items-center gap-2">
          <Layers className="h-5 w-5 text-blue-400" />
          <h2 className="text-lg font-semibold text-white">Core Research Formulations Preserved</h2>
        </div>
        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          <div className="formula-box rounded-xl bg-slate-950 p-3 text-xs text-slate-200">
            Relevance(u, v) = 0.9 × CF_score(u, v) + 0.1 × Popularity_score(v)
          </div>
          <div className="formula-box rounded-xl bg-slate-950 p-3 text-xs text-slate-200">
            SkipSeverity = 1.0 - min(playing_time_ms / duration_ms, 1.0)
          </div>
          <div className="formula-box rounded-xl bg-slate-950 p-3 text-xs text-slate-200">
            Multiplicative: g_old = σ(2QH - 1), γ_old = 0.1 + 0.6 × g_old
          </div>
          <div className="formula-box rounded-xl bg-slate-950 p-3 text-xs text-slate-200">
            Rerank: Score(v) = (1 - γ) × Rel(v) - γ × CategoryPenalty(v)
          </div>
        </div>
      </section>
    </div>
  );
}
