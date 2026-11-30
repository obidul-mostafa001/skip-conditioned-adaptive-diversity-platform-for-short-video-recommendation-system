import React from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export default function ControllerVisualization({ controller, signals, selectedMode, onModeChange }) {
  if (!controller || !signals) return null;

  const chartData = [
    { name: "Q(u) Skip Signal", value: Number(signals.q_value.toFixed(4)) },
    { name: "H(u) Homogeneity", value: Number(signals.h_value.toFixed(4)) },
    { name: "g(Q, H) Sigmoid", value: Number(controller.g_value.toFixed(4)) },
    { name: "Gamma (Diversity)", value: Number(controller.gamma.toFixed(4)) },
  ];

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-semibold text-white">Adaptive Gamma Controller</h2>
          <p className="text-xs text-slate-400">
            Live state computed over trailing window W = {signals.window_size} interactions
            {signals.is_cold_start ? " (Cold-start fallback: Q=0.5, H=0.5)" : ""}
          </p>
        </div>
        {onModeChange && (
          <div className="flex items-center gap-2">
            <label className="text-xs text-slate-400">Controller:</label>
            <select
              value={selectedMode}
              onChange={(e) => onModeChange(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-white"
            >
              <option value="multiplicative">Multiplicative (Default: 2QH - 1)</option>
              <option value="additive">Additive (Experimental: Q + H - 1)</option>
              <option value="fixed_gamma">Fixed Gamma (0.40)</option>
              <option value="relevance_only">Relevance-Only (0.00)</option>
            </select>
          </div>
        )}
      </div>

      {/* Stat Cards */}
      <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
          <div className="text-xs text-slate-400">Q(u) Recent Skip</div>
          <div className="mt-1 text-2xl font-bold text-amber-400">{signals.q_value.toFixed(4)}</div>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
          <div className="text-xs text-slate-400">H(u) Homogeneity</div>
          <div className="mt-1 text-2xl font-bold text-purple-400">{signals.h_value.toFixed(4)}</div>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
          <div className="text-xs text-slate-400">g(Q, H)</div>
          <div className="mt-1 text-2xl font-bold text-sky-400">{controller.g_value.toFixed(4)}</div>
        </div>
        <div className="rounded-xl border border-slate-800 bg-slate-950 p-3">
          <div className="text-xs text-slate-400">Adaptive Gamma (γ)</div>
          <div className="mt-1 text-2xl font-bold text-emerald-400">{controller.gamma.toFixed(4)}</div>
        </div>
      </div>

      {/* Formula + Explanation */}
      <div className="mt-4 rounded-xl border border-blue-500/30 bg-blue-950/25 p-3.5">
        <div className="text-xs font-semibold uppercase tracking-wider text-blue-300">
          Active Formulation ({controller.controller_type})
        </div>
        <div className="formula-box mt-1 text-sm text-white">{controller.formula}</div>
        <p className="mt-2 text-xs leading-relaxed text-slate-300">{controller.explanation}</p>
      </div>

      {/* Visual Bar Chart */}
      <div className="mt-4 h-56 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} margin={{ top: 10, right: 16, left: -12, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
            <XAxis dataKey="name" tick={{ fill: "#94a3b8", fontSize: 11 }} />
            <YAxis domain={[0, 1]} tick={{ fill: "#94a3b8", fontSize: 11 }} />
            <Tooltip
              contentStyle={{ backgroundColor: "#0f172a", border: "1px solid #334155", borderRadius: 8 }}
            />
            <Bar dataKey="value" fill="#3b82f6" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
