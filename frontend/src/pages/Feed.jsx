import React, { useState, useEffect, useRef, useContext } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import {
  Heart,
  ThumbsDown,
  Bookmark,
  UserPlus,
  UserCheck,
  Play,
  Pause,
  Maximize,
  Minimize,
  ArrowDown,
  SkipForward,
  ChevronRight,
  VolumeX,
  Expand,
  Shrink,
  ArrowUp,
  ArrowRight,
} from "lucide-react";
import { Store } from "../App";
import MediaCredit from "../components/MediaCredit";
import { api } from "../services/api";
import { useWatchTracker } from "../hooks/useWatchTracker";
export default function Feed() {
  const [params] = useSearchParams();
  return (
    <Stream
      key={params.toString()}
      mode={params.get("mode") || "home"}
      clip={Number(params.get("clip"))}
    />
  );
}
function Stream({ mode, clip }) {
  const { videos, user, lib, change } = useContext(Store),
    [batch, set] = useState(null),
    [pos, move] = useState(0),
    [err, error] = useState(""),
    [busy, wait] = useState(false);
  const needsChoice = user && mode === "home" && !clip && !lib.consent;
  const live = user && mode === "home" && !clip && lib.consent;
  const restricted =
    navigator.connection?.saveData ||
    /2g/.test(navigator.connection?.effectiveType || "");
  const first =
    clip ||
    videos.find((v) => v.portrait_url && v.category_name === "Nature")?.id ||
    videos.find((v) => v.title.startsWith("Sipi Falls"))?.id;
  const pool =
    mode === "mix"
      ? videos.filter((v) => lib.topics.includes(v.category_name))
      : mode === "following"
        ? videos.filter((v) => lib.follow.includes(v.creator))
        : [
            ...videos.filter((v) => v.id === first),
            ...videos.filter((v) => v.id !== first),
          ];
  const rows = live ? batch?.items.map((i) => i.video) || [] : pool;
  const v = rows[pos % rows.length];
  useEffect(() => {
    let active = true;
    if (live)
      api
        .getRecommendations("qh")
        .then((b) => {
          if (active) set(b);
        })
        .catch((e) => error(e.message));
    return () => {
      active = false;
    };
  }, [live]);
  const upcoming = rows[(pos + 1) % rows.length];
  useEffect(() => {
    if (!upcoming || restricted || needsChoice || rows.length < 2) return;
    const player = document.createElement("video");
    player.muted = true;
    player.preload = live ? "metadata" : "auto";
    player.src = upcoming.portrait_url || upcoming.video_url;
    return () => {
      player.removeAttribute("src");
      player.load();
    };
  }, [upcoming, needsChoice, live]);
  if (needsChoice)
    return (
      <section className="wrap">
        <small>FOR YOU</small>
        <h1>Your feed, your choice</h1>
        <p>
          Allow Drift to save video IDs, watch duration, skips, likes and
          timestamps to personalize your feed and show analytics. Change this in
          Profile at any time. Existing history stays saved. Preview mode only
          saves explicit library choices.
        </p>
        <div className="chips">
          <button
            className="primary"
            onClick={() =>
              change({ action: "consent", enabled: true }).catch((e) =>
                error(e.message),
              )
            }
          >
            Allow feed history
          </button>
          <Link to="/catalog">Browse without tracking →</Link>
        </div>
        {err}
      </section>
    );
  async function next() {
    if (!live) {
      move((i) => i + 1);
      return;
    }
    wait(true);
    try {
      set(await api.nextRecommendations("qh"));
      move(0);
    } catch (e) {
      error(e.message);
    } finally {
      wait(false);
    }
  }
  const suggestions = rows
    .filter((x) => x !== v && x.category_name !== v?.category_name)
    .filter(
      (x, i, a) =>
        a.findIndex((y) => y.category_name === x.category_name) === i,
    )
    .slice(0, 4);
  return (
    <div className="watch">
      <div className="column">
        <header className="switcher">
          {clip ? (
            <>
              <Link to="/catalog">Explore</Link>
              <strong>Preview</strong>
              <Link to="/feed">Watch</Link>
            </>
          ) : (
            ["home", "mix", "following"].map((m, i) => (
              <Link
                key={m}
                className={m === mode ? "chosen" : ""}
                to={
                  m === "home" ? "/feed" : !user ? "/login" : "/feed?mode=" + m
                }
              >
                {i === 0
                  ? user
                    ? "For you"
                    : "Discover"
                  : i === 1
                    ? "My mix"
                    : "Following"}
              </Link>
            ))
          )}
        </header>
        {err ? (
          <div className="empty">
            {err}
            <button className="primary" onClick={() => location.reload()}>
              Retry
            </button>
          </div>
        ) : v ? (
          <Player
            key={v.id + "-" + pos + "-" + batch?.batch_id}
            v={v}
            next={next}
            live={live}
            busy={busy}
            back={!live && pos > 0 ? () => move(pos - 1) : null}
          />
        ) : (
          <div className="empty">
            {!videos.length || (live && !batch) ? (
              "Loading clips…"
            ) : mode === "mix" ? (
              <Link to="/topics">Choose your interests →</Link>
            ) : mode === "following" ? (
              "Follow creators from a clip to see them here."
            ) : (
              "No unseen clips left."
            )}
          </div>
        )}
      </div>
      <section className="side">
        <div className="flex items-center justify-between">
          <h2>More to explore</h2>
          <Link className="mint" to="/catalog">
            <ChevronRight />
          </Link>
        </div>
        {suggestions.map((x) => (
          <Link className="rowclip" key={x.id} to={"/feed?clip=" + x.id}>
            <img src={x.thumbnail_url} />
            <div>
              <strong>{x.title}</strong>
              <p>
                {x.category_name} · {Math.round(x.duration_ms / 1000)}s
              </p>
            </div>
          </Link>
        ))}
        {!user ? (
          <div className="invite">
            <h2>Make it yours</h2>
            <p>Build a personal feed and save your favorite clips.</p>
            <Link className="primary" to="/register">
              Create account <ArrowRight size={17} />
            </Link>
          </div>
        ) : batch ? (
          <Link className="invite block" to="/research">
            <h2>Feed insights ↗</h2>
            <p>
              {batch.unique_categories} categories · {batch.candidate_pool_size}{" "}
              candidates
            </p>
            <p>{batch.data_source_label}</p>
          </Link>
        ) : (
          <Link className="mint" to="/topics">
            Edit interests →
          </Link>
        )}
        <p className="hint">Space to pause · ↓ for next</p>
      </section>
    </div>
  );
}
function Player({ v, next, back, live, busy }) {
  const { lib, change, user } = useContext(Store),
    go = useNavigate(),
    el = useRef(),
    lock = useRef(false),
    start = useRef(),
    seen = useRef(new Set()),
    token = useRef(crypto.randomUUID?.() || Date.now() + "-" + Math.random()),
    pending = useRef(null);
  const [paused, pause] = useState(true),
    [fallback, revert] = useState(false),
    [fill, fit] = useState(Boolean(v.portrait_url)),
    [full, screen] = useState(!!document.fullscreenElement),
    [err, error] = useState(""),
    [bad, broken] = useState(false),
    [saving, save] = useState(false),
    [progress, tick] = useState(0);
  const tr = useWatchTracker(v.id, v.duration_ms);
  function record(type, ms = 0) {
    return api.recordInteraction({
      video_id: v.id,
      event_type: type,
      playing_time_ms: ms,
      playback_started: type !== "impression",
      explicit_skip: type === "skipped",
      client_event_id: token.current + "-" + type,
    });
  }
  function once(type) {
    if (!live || seen.current.has(type)) return;
    seen.current.add(type);
    record(type).catch(() => error("Event sync interrupted"));
  }
  useEffect(() => {
    once("impression");
    const media = el.current;
    function hide() {
      if (document.hidden) media.pause();
    }
    function resize() {
      screen(!!document.fullscreenElement);
    }
    document.addEventListener("visibilitychange", hide);
    document.addEventListener("fullscreenchange", resize);
    return () => {
      document.removeEventListener("visibilitychange", hide);
      document.removeEventListener("fullscreenchange", resize);
    };
  }, []);
  function play() {
    if (lock.current || pending.current) return;
    const m = el.current;
    if (m.paused) m.play().catch(() => error("Tap to retry playback"));
    else m.pause();
  }
  async function advance(type = "next") {
    if (lock.current || busy || (saving && type !== "completed")) return;
    lock.current = true;
    el.current.pause();
    tr.markPaused();
    const ms = tr.getCurrentPlayingMs();
    try {
      if (live && !bad) {
        if (!ms && !pending.current) {
          error("Play the clip first");
          lock.current = false;
          return;
        }
        pending.current ??= { type, ms };
        await record(pending.current.type, pending.current.ms);
      }
      await next();
      if (!live) lock.current = false;
    } catch (e) {
      lock.current = false;
      error("Could not sync. Tap to retry.");
    }
  }
  useEffect(() => {
    const keys = (e) => {
      if (
        ["BUTTON", "A", "SUMMARY", "INPUT"].includes(e.target.tagName) &&
        e.code === "Space"
      )
        return;
      if (e.code === "Space") {
        e.preventDefault();
        play();
      }
      if (e.key === "ArrowDown") {
        e.preventDefault();
        advance();
      }
      if (e.key === "ArrowUp" && back) back();
    };
    window.addEventListener("keydown", keys);
    return () => window.removeEventListener("keydown", keys);
  });
  async function act(action, on) {
    if (!user) return go("/login");
    if (saving) return;
    save(true);
    try {
      await change({ video_id: v.id, action, enabled: !on });
      if (live && action === "like" && !on)
        await record("liked", tr.getCurrentPlayingMs());
    } catch (e) {
      error(e.message);
    } finally {
      save(false);
    }
  }
  const followed = lib.follow.includes(v.creator);
  return (
    <div className="cinema">
      <div
        className="film"
        onTouchStart={(e) => (start.current = e.touches[0].clientY)}
        onTouchEnd={(e) => {
          const d = start.current - e.changedTouches[0].clientY;
          if (d > 55) advance();
          if (d < -55 && back) back();
        }}
        onWheel={(e) => {
          if (
            e.deltaY > 38 &&
            !e.target.closest("details") &&
            el.current.currentTime > 0.35
          )
            advance();
        }}
      >
        <img className="blurback" src={v.thumbnail_url} />
        <video
          autoPlay
          muted
          playsInline
          disablePictureInPicture
          ref={el}
          preload="auto"
          src={
            (!fallback &&
              !navigator.connection?.saveData &&
              !/2g/.test(navigator.connection?.effectiveType || "") &&
              v.portrait_url) ||
            v.video_url
          }
          poster={v.thumbnail_url}
          style={{ objectFit: fill ? "cover" : "contain" }}
          onClick={play}
          onPlaying={() => {
            if (document.hidden) return el.current.pause();
            pause(false);
            tr.markPlaying();
            once("started");
          }}
          onWaiting={tr.markPaused}
          onPause={() => {
            pause(true);
            tr.markPaused();
          }}
          onTimeUpdate={(e) =>
            tick((e.target.currentTime * 1000) / v.duration_ms)
          }
          onEnded={() => advance("completed")}
          onError={() =>
            !fallback && v.portrait_url ? revert(true) : broken(true)
          }
        />
        <div className="topline">
          <span>
            <VolumeX size={15} />
            {live ? "For you" : "Preview"}
          </span>
          <button aria-label="Fit video" onClick={() => fit(!fill)}>
            {fill ? <Shrink size={18} /> : <Expand size={18} />}
          </button>
        </div>
        {paused && !busy && !bad && (
          <button className="centerplay" aria-label="Resume" onClick={play}>
            <Play fill="white" />
          </button>
        )}
        {bad && (
          <button
            className="notice"
            onClick={() => (live ? location.assign("/catalog") : advance())}
          >
            Unavailable · {live ? "Open Explore" : "Next clip"}
          </button>
        )}
        {err && (
          <button
            className="notice"
            onClick={() => (pending.current ? advance() : error(""))}
          >
            {err}
          </button>
        )}
        <div className="caption">
          <small>{v.category_name}</small>
          <h1>{v.title}</h1>
          <button
            className="creator"
            aria-label={followed ? "Unfollow" : "Follow"}
            onClick={() => act("follow", followed)}
          >
            <b>{v.creator[0]}</b>
            <span>{v.creator}</span>
            {followed ? <UserCheck size={17} /> : <UserPlus size={17} />}
          </button>
          <MediaCredit video={v} />
        </div>
        <div className="transport">
          <button onClick={play} aria-label={paused ? "Play" : "Pause"}>
            {paused ? <Play size={18} /> : <Pause size={18} />}
          </button>
          <div>
            <i style={{ width: Math.min(100, progress * 100) + "%" }} />
          </div>
          0:0{Math.floor((progress * v.duration_ms) / 1000)} / 0:0
          {Math.round(v.duration_ms / 1000)}
          <button
            aria-label="Fullscreen"
            onClick={() => {
              if (full) document.exitFullscreen();
              else if (document.querySelector(".column").requestFullscreen)
                document
                  .querySelector(".column")
                  .requestFullscreen()
                  .catch(() => error("Fullscreen unavailable"));
              else el.current.webkitEnterFullscreen?.();
            }}
          >
            {full ? <Minimize size={17} /> : <Maximize size={17} />}
          </button>
        </div>
      </div>
      <div className="actions">
        {[
          ["like", Heart, "Like"],
          ["dislike", ThumbsDown, "Dislike"],
          ["save", Bookmark, "Save"],
        ].map(([k, I, label]) => {
          const on = lib[k].includes(v.id);
          return (
            <button
              key={k}
              disabled={saving}
              aria-pressed={on}
              onClick={() => act(k, on)}
            >
              <i>
                <I fill={on ? "currentColor" : "none"} />
              </i>
              {label}
            </button>
          );
        })}
        {back && (
          <button onClick={back}>
            <i>
              <ArrowUp />
            </i>
            Back
          </button>
        )}
        {live && (
          <button onClick={() => advance("skipped")}>
            <i>
              <SkipForward />
            </i>
            Skip
          </button>
        )}
        <button onClick={() => advance()}>
          <i>
            <ArrowDown />
          </i>
          Next
        </button>
      </div>
    </div>
  );
}
