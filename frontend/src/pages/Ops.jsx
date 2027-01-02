import React, { useState, useEffect } from "react";
import { apiRequest } from "../services/api";
export default function Ops() {
  const [data, set] = useState(),
    [err, error] = useState(""),
    [rev, reload] = useState(0);
  useEffect(() => {
    let active = true;
    apiRequest("/api/ops")
      .then((x) => active && set(x))
      .catch((e) => active && error(e.message));
    return () => {
      active = false;
    };
  }, [rev]);
  if (err || !data)
    return (
      <section className="wrap">{err || "Checking operator access…"}</section>
    );
  return (
    <section className="wrap">
      <small>ADMIN · AGGREGATES ONLY</small>
      <h1>Platform activity</h1>
      <button className="pill" onClick={() => reload(rev + 1)}>
        Refresh totals
      </button>
      <div className="statline">
        <div>
          Accounts<strong>{data.accounts}</strong>
        </div>
        <div>
          Clips
          <strong>
            {Object.values(data.catalog).reduce((s, n) => s + n, 0)}
          </strong>
        </div>
        <div>
          Unlabelled plays<strong>{data.missing}</strong>
        </div>
      </div>
      {["events", "catalog"].map((k) => (
        <section key={k} className="activity">
          <small>{k}</small>
          {Object.entries(data[k]).map(([name, n]) => (
            <div key={name} className="flex gap-5 items-center my-3">
              <span className="w-32">{name}</span>
              <progress
                className="flex-1 min-w-0 accent-teal-300"
                value={n}
                max={Math.max(...Object.values(data[k]), 1)}
              />
              {n}
            </div>
          ))}
          {!Object.keys(data[k]).length && <p>No activity recorded.</p>}
        </section>
      ))}
    </section>
  );
}
