import { api } from "../services/api";
import React from "react";
import { Link } from "react-router-dom";
export default function Home() {
  const [catalog,setCatalog] = React.useState(null);
  React.useEffect(()=>{api.catalogStatus().then(setCatalog).catch(()=>setCatalog(null))},[]);
  return (
    <main className="mx-auto max-w-5xl px-6 py-20 text-slate-200">
      {catalog && <p className="mb-5 text-sm text-slate-300">{catalog.assets} verified imports · {Object.keys(catalog.categories).length} topics · {catalog.observed_items} videos with plays</p>}
      <p className="text-xs font-bold uppercase tracking-widest text-teal-300">
        Short video · Recommendation lab
      </p>
      <h1 className="mt-6 max-w-3xl text-5xl font-semibold tracking-tight text-white md:text-7xl">
        When should the next video change topic?
      </h1>
      <p className="my-8 max-w-xl text-lg text-slate-300">
        Watch a clip, leave early, or finish it. Inspect how recent viewing and
        repeated topics shape your next ten recommendations.
      </p>
      <div className="flex flex-wrap gap-4">
        <Link
          className="rounded-xl bg-teal-300 px-6 py-3 font-semibold text-slate-950"
          to="/feed"
        >
          Open feed →
        </Link>
        <Link
          className="rounded-xl border border-slate-600 px-6 py-3"
          to="/research"
        >
          Compare seven methods
        </Link>
      </div>
      <div className="mt-16 grid gap-6 md:grid-cols-3">
        {[
          [
            "01 / Retrieve",
            "Up to 500 unseen videos, with available signals listed in the feed.",
          ],
          [
            "02 / Rank",
            "75% collaborative similarity and 25% popularity, engagement and topic affinity after normalization.",
          ],
          [
            "03 / Diversify",
            "Compare the cost of repeating a topic across seven policies on one shared pool.",
          ],
        ].map(([a, b]) => (
          <section key={a} className="border-t border-slate-700 pt-5">
            <h2 className="mb-3 font-semibold text-teal-300">{a}</h2>
            {b}
          </section>
        ))}
      </div>
    </main>
  );
}
