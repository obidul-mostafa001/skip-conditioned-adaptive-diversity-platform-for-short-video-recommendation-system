import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export default function Profile() {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!user) return;
    api
      .getProfile()
      .then(setProfile)
      .catch((err) => setError(err.message));
  }, [user]);

  if (!user) {
    return (
      <div className="mx-auto mt-16 max-w-md px-4 text-center">
        <p className="text-sm text-slate-300">Please sign in to view your profile and persistent history.</p>
        <Link to="/login" className="mt-4 inline-block rounded-xl bg-blue-600 px-5 py-2 text-sm text-white">
          Sign In
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-8">
      <h1 className="text-2xl font-bold text-white">User Profile & Interaction History</h1>
      <p className="mt-1 text-sm text-slate-400">
        Logged in as <strong className="text-white">{user.username}</strong> ({user.email})
      </p>

      {error && <div className="mt-4 rounded-xl bg-red-500/10 p-3 text-xs text-red-300">{error}</div>}

      {profile && (
        <>
          <div className="mt-6 grid grid-cols-2 gap-4 sm:grid-cols-5">
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
              <div className="text-xs text-slate-400">Videos Watched</div>
              <div className="mt-1 text-2xl font-bold text-white">{profile.summary.total_consumption_events}</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
              <div className="text-xs text-slate-400">Total Skips</div>
              <div className="mt-1 text-2xl font-bold text-amber-400">{profile.summary.total_skips}</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
              <div className="text-xs text-slate-400">Avg Watch Ratio</div>
              <div className="mt-1 text-2xl font-bold text-sky-400">
                {profile.summary.average_watch_ratio.toFixed(2)}
              </div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
              <div className="text-xs text-slate-400">Current Q(u)</div>
              <div className="mt-1 text-2xl font-bold text-amber-300">{profile.summary.q_value.toFixed(3)}</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
              <div className="text-xs text-slate-400">Current H(u)</div>
              <div className="mt-1 text-2xl font-bold text-purple-300">{profile.summary.h_value.toFixed(3)}</div>
            </div>
          </div>

          <div className="mt-8 rounded-2xl border border-slate-800 bg-slate-900 p-5">
            <h2 className="text-base font-semibold text-white">Recent Consumption History</h2>
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400">
                    <th className="py-2 pr-3">Video</th>
                    <th className="py-2 pr-3">Category</th>
                    <th className="py-2 pr-3">Event</th>
                    <th className="py-2 pr-3 font-mono">Played / Dur</th>
                    <th className="py-2 pr-3 font-mono">Watch Ratio</th>
                    <th className="py-2 font-mono">Skip Severity</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800">
                  {profile.recent_interactions.map((row) => (
                    <tr key={row.id}>
                      <td className="py-2 pr-3 font-medium text-white">{row.video_title}</td>
                      <td className="py-2 pr-3 text-slate-300">
                        #{row.category_id} ({row.category_name})
                      </td>
                      <td className="py-2 pr-3">
                        <span
                          className={`rounded px-2 py-0.5 text-[11px] font-semibold ${
                            row.event_type === "skipped"
                              ? "bg-amber-500/20 text-amber-300"
                              : "bg-emerald-500/20 text-emerald-300"
                          }`}
                        >
                          {row.event_type}
                        </span>
                      </td>
                      <td className="py-2 pr-3 font-mono text-slate-300">
                        {(row.playing_time_ms / 1000).toFixed(1)}s / {(row.duration_ms / 1000).toFixed(1)}s
                      </td>
                      <td className="py-2 pr-3 font-mono text-sky-300">{row.watch_ratio.toFixed(3)}</td>
                      <td className="py-2 font-mono text-amber-300">{row.skip_severity.toFixed(3)}</td>
                    </tr>
                  ))}
                  {profile.recent_interactions.length === 0 && (
                    <tr>
                      <td colSpan={6} className="py-6 text-center text-slate-400">
                        No interactions recorded yet. Visit the Feed to interact with videos.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
