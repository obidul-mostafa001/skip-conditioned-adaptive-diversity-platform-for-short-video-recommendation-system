import React from "react";

export default function RecommendationExplanation({ batch }) {
  if (!batch?.items) return null;

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-lg font-semibold text-white">
            Category-Overlap-Penalty Reranking Explanation (Top-5)
          </h2>
          <p className="formula-box mt-0.5 text-xs text-slate-400">
            Score(v) = (1 - γ) × Rel(v) - γ × CategoryPenalty(v) &nbsp;|&nbsp; MMR-inspired category-overlap reranker
          </p>
        </div>
        <div className="flex gap-2 text-xs">
          <span className="rounded-full bg-slate-800 px-3 py-1 text-emerald-300">
            ILD: {batch.intra_list_diversity.toFixed(4)}
          </span>
          <span className="rounded-full bg-slate-800 px-3 py-1 text-blue-300">
            Unique Categories: {batch.unique_categories} / {batch.items.length}
          </span>
        </div>
      </div>

      <div className="mt-4 overflow-x-auto">
        <table className="w-full min-w-[780px] text-left text-xs">
          <thead>
            <tr className="border-b border-slate-800 text-slate-400">
              <th className="py-2 pr-3">Rank</th>
              <th className="py-2 pr-3">Video</th>
              <th className="py-2 pr-3">Category</th>
              <th className="py-2 pr-3 font-mono">CF</th>
              <th className="py-2 pr-3 font-mono">Pop</th>
              <th className="py-2 pr-3 font-mono">Rel(v)</th>
              <th className="py-2 pr-3 font-mono">Penalty</th>
              <th className="py-2 pr-3 font-mono">γ</th>
              <th className="py-2 pr-3 font-mono">Final Score</th>
              <th className="py-2">Selection Reason</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {batch.items.map((item) => (
              <tr key={item.video.id} className="hover:bg-slate-800/40">
                <td className="py-2.5 pr-3 font-bold text-blue-400">#{item.rank}</td>
                <td className="py-2.5 pr-3">
                  <div className="font-medium text-white">{item.video.title}</div>
                  <div className="text-[11px] text-slate-500">ID #{item.video.id}</div>
                </td>
                <td className="py-2.5 pr-3 text-slate-300">
                  #{item.video.category_id} ({item.video.category_name})
                </td>
                <td className="py-2.5 pr-3 font-mono text-slate-300">{item.cf_score.toFixed(4)}</td>
                <td className="py-2.5 pr-3 font-mono text-slate-300">{item.popularity_score.toFixed(4)}</td>
                <td className="py-2.5 pr-3 font-mono text-sky-300">{item.relevance_score.toFixed(4)}</td>
                <td className="py-2.5 pr-3 font-mono text-amber-300">{item.category_penalty.toFixed(4)}</td>
                <td className="py-2.5 pr-3 font-mono text-purple-300">{item.gamma.toFixed(4)}</td>
                <td className="py-2.5 pr-3 font-mono font-semibold text-emerald-400">
                  {item.final_score.toFixed(4)}
                </td>
                <td className="py-2.5 text-slate-300">{item.reason}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
