import React,{useEffect,useState} from "react";
import {Link} from "react-router-dom";
import {api} from "../services/api";
import MediaCredit from "../components/MediaCredit";
const categories=["Technology","Sports","Nature","Travel","Food","Animals","Education","Entertainment","Science","Lifestyle"];
const size=20;
export default function Catalog(){
 const [category,choose]=useState(null),[offset,page]=useState(0),[search,query]=useState("");
 const [items,replace]=useState(null),[error,fail]=useState(""),[current,play]=useState(null);
 useEffect(()=>{
   let live=true;
   play(null);replace(null);fail("");
   const timer=setTimeout(()=>api.catalogPage({limit:size+1,offset,...(category?{category_id:category}:{}),...(search?{search}:{})})
     .then(rows=>{if(live)replace(rows)}).catch(e=>{if(live)fail(e.message)}),180);
   return ()=>{live=false;clearTimeout(timer)};
 },[category,offset,search]);
 return <div className="mx-auto max-w-6xl space-y-6 px-5 py-10">
   <header className="flex flex-wrap items-center justify-between gap-4">
    <div><h1 className="text-3xl font-semibold tracking-tight">Video catalog</h1>
    <p className="mt-2 text-sm text-slate-400">Silent previews. Only plays in the <Link className="text-teal-300" to="/feed">personal feed</Link> inform rankings.</p></div>
    <input className="rounded-xl border border-slate-700 bg-slate-900 px-4 py-2" type="search" value={search} maxLength={120} placeholder="Search titles" aria-label="Search titles" onChange={e=>{page(0);query(e.target.value)}}/>
   </header>
   <div className="flex flex-wrap gap-2">{["All",...categories].map((name,i)=>{
    const id=i?10+i:null;
    return <button key={name} aria-pressed={category===id} className={"rounded-full px-4 py-2 text-sm "+(category===id?"bg-teal-300 text-slate-950":"bg-slate-800 hover:bg-slate-700")} onClick={()=>{page(0);choose(id)}}>{name}</button>
   })}</div>
   {error?<p role="alert">{error}</p>:items===null?<p>Loading clips…</p>:items.length===0?<p>No matching clips.</p>:<>
   <div className="grid grid-cols-1 gap-x-4 gap-y-7 sm:grid-cols-2 lg:grid-cols-4">{items.slice(0,size).map(v=>
     <article key={v.id} className="min-w-0 space-y-2">
       {current===v.id?<video key={v.id} muted controls autoPlay playsInline className="aspect-video w-full rounded-xl bg-black object-contain" src={v.video_url}/>:<button onClick={()=>play(v.id)} aria-label={"Play "+v.title} className="relative block aspect-video w-full overflow-hidden rounded-xl rounded-xl bg-black"><img alt="" loading="lazy" src={v.thumbnail_url} className="h-full w-full object-contain"/><span className="absolute bottom-2 right-2 rounded bg-black/80 px-2 py-1 text-xs">▶ {(v.duration_ms/1000).toFixed(1)}s</span></button>}
       <p className="text-xs font-medium text-slate-400">{v.category_name} / {v.subcategory}</p>
       <h2 className="line-clamp-2 break-words font-medium">{v.title}</h2>
       <MediaCredit video={v}/>
     </article>)}</div>
   <footer className="flex items-center justify-between border-t border-slate-800 pt-5">
    <button className="disabled:opacity-30" disabled={!offset} onClick={()=>{page(offset-size);window.scrollTo(0,0)}}>← Previous</button>
    <span>{offset+1}–{offset+Math.min(items.length,size)}</span>
    <button className="disabled:opacity-30" disabled={items.length<=size} onClick={()=>{page(offset+size);window.scrollTo(0,0)}}>Next →</button>
   </footer></>}
 </div>
}
