import React from "react";
import { FastForward, Heart, SkipForward } from "lucide-react";

export default function InteractionControls({ disabled, liked, onLike, onSkip, onNext }) {
  return (
    <div className="mx-auto mt-4 flex w-full max-w-sm items-center justify-between gap-2">
      <button
        onClick={onLike}
        disabled={disabled || liked}
        className={`flex flex-1 items-center justify-center gap-2 rounded-xl border px-3 py-2.5 text-sm font-medium transition ${
          liked
            ? "border-rose-500/60 bg-rose-500/20 text-rose-300"
            : "border-slate-700 bg-slate-900 text-slate-200 hover:border-rose-500 hover:text-rose-300"
        } disabled:opacity-50`}
      >
        <Heart className={`h-4 w-4 ${liked ? "fill-rose-400" : ""}`} />
        {liked ? "Liked" : "Like"}
      </button>

      <button
        onClick={onSkip}
        disabled={disabled}
        className="flex flex-1 items-center justify-center gap-2 rounded-xl border border-amber-500/40 bg-amber-500/15 px-3 py-2.5 text-sm font-semibold text-amber-300 transition hover:bg-amber-500/25 disabled:opacity-50"
      >
        <FastForward className="h-4 w-4" />
        Skip Video
      </button>

      <button
        onClick={onNext}
        disabled={disabled}
        className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-blue-600 px-3 py-2.5 text-sm font-semibold text-white transition hover:bg-blue-500 disabled:opacity-50"
      >
        <SkipForward className="h-4 w-4" />
        Next
      </button>
    </div>
  );
}
