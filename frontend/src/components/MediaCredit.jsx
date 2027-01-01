import React from "react";
export default function MediaCredit({video}){
  const c=video.media_credit;
  if(!c) return <span>{video.creator}</span>;
  return <details className="text-xs leading-5 text-slate-300">
    <summary className="cursor-pointer text-teal-300">{c.license} · Silent excerpt · Credits</summary>
    <div className="max-h-32 overflow-y-auto break-words bg-slate-950 p-2">
      <a href={video.source_url} target="_blank" rel="noreferrer" className="underline">{c.source_title}</a> by {c.attribution} via Wikimedia Commons.
      {c.credit && <div>{c.credit}</div>}
      Excerpt from {c.start_seconds}s, muted, resized and transcoded. Poster extracted from the excerpt. Both under
      {" "}<a href={c.license_url} target="_blank" rel="noreferrer" className="underline">{c.license}</a>.
    </div>
  </details>
}
