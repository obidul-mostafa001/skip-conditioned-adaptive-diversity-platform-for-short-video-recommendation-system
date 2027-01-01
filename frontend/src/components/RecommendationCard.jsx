import React from "react";

export default function RecommendationCard({ item, active = false, onSelect }) {
  return (
    <button
      onClick={() => onSelect?.(item)}
      className={`w-full rounded-xl border p-3 text-left transition ${
        active
          ? "border-blue-500 bg-blue-950/40"
          : "border-slate-800 bg-slate-900/70 hover:border-slate-700"
      }`}
    >
      <div className="flex items-center justify-between gap-2">
        <span className="rounded bg-slate-800 px-2 py-0.5 text-xs font-bold text-blue-300">
          Rank #{item.rank}
        </span>
        <span className="text-xs text-slate-400">
          Cat #{item.video.category_id} • {item.video.category_name}
        </span>
      </div>
      <div className="mt-1.5 text-sm font-semibold text-white">{item.video.title}</div>
      <div className="mt-1 flex flex-wrap gap-3 text-[11px] font-mono text-slate-400">
        <span>Rel: {item.relevance_score.toFixed(4)}</span>
        <span>Pen: {item.category_penalty.toFixed(3)}</span>
        <span className="text-emerald-400">Score: {item.final_score.toFixed(4)}</span>
      </div>
    </button>
  );
}
