import React, { useState, useEffect } from "react";
import { api } from "../services/api";
export default function Activity() {
  const [stats, set] = useState(null),
    [err, error] = useState("");
  useEffect(() => {
    let active = true;
    Promise.all([api.getProfile(), api.getHistory(200)])
      .then(([p, h]) => {
        if (!active) return;
        const plays = h
          .filter(
            (x) =>
              ["skipped", "completed", "next"].includes(x.event_type) &&
              x.playing_time_ms > 0,
          )
          .reverse()
          .slice(-20);
        set({ ...p.summary, plays });
      })
      .catch((e) => error(e.message));
    return () => {
      active = false;
    };
  }, []);
  if (!stats) return <p>{err || "Loading activity…"}</p>;
  return (
    <section className="activity">
      <small>YOUR FEED · ACCOUNT TOTALS</small>
      <div className="statline">
        {Object.entries({
          Plays: stats.total_consumption_events,
          Completed: stats.total_completions,
          "Skip rate": (stats.skip_rate * 100).toFixed(1) + "%",
          "Mean watch":
            (stats.average_watch_duration_ms / 1000).toFixed(1) + "s",
        }).map(([label, n]) => (
          <div key={label}>
            {label}
            <strong>{n}</strong>
          </div>
        ))}
      </div>
      <h2>Recent watch ratios</h2>
      {stats.plays.length ? (
        <>
          <div className="bars">
            {stats.plays.map((p) => (
              <div
                key={p.id}
                tabIndex={0}
                aria-label={
                  p.video_title +
                  " " +
                  Math.round(100 * p.watch_ratio) +
                  "% " +
                  p.event_type
                }
                style={{
                  height: Math.max(3, Math.min(100, 100 * p.watch_ratio)) + "%",
                  background:
                    p.event_type === "skipped" ? "#ff997d" : "var(--mint)",
                }}
              >
                <span>
                  {p.category_name} · {Math.round(100 * p.watch_ratio)}% ·{" "}
                  {p.event_type}
                </span>
              </div>
            ))}
          </div>
          <p>
            Oldest to newest ·{" "}
            <span style={{ color: "#ff997d" }}>Coral marks skips</span> · Up to
            20 plays from 200 events
          </p>
        </>
      ) : (
        <p>Watch clips in For you to see your activity.</p>
      )}
    </section>
  );
}
