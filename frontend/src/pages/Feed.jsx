import React, { useCallback, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { RefreshCw } from "lucide-react";
import InteractionControls from "../components/InteractionControls";
import RecommendationCard from "../components/RecommendationCard";
import VideoPlayer from "../components/VideoPlayer";
import { useAuth } from "../context/AuthContext";
import { useWatchTracker } from "../hooks/useWatchTracker";
import { api } from "../services/api";

export default function Feed() {
  const { user } = useAuth();
  const [batch, setBatch] = useState(null);
  const [activeIndex, setActiveIndex] = useState(0);
  const [controllerType, setControllerType] = useState("qh");
  const [likedIds, setLikedIds] = useState(new Set());
  const [busy, setBusy] = useState(false);
  const [statusMsg, setStatusMsg] = useState("");
  const [error, setError] = useState("");
  const requestId = useRef(0);
  const impressionSentRef = useRef(new Set());

  const activeItem = batch?.items?.[activeIndex] || null;
  const activeVideo = activeItem?.video || null;

  const tracker = useWatchTracker(
    activeVideo?.id,
    activeVideo?.duration_ms || 15000,
  );

  const loadRecommendations = useCallback(
    async (mode = controllerType, useNextEndpoint = false) => {
      if (!user) return;
      const id = ++requestId.current;
      setBusy(true);
      setError("");
      try {
        const res = useNextEndpoint
          ? await api.nextRecommendations(mode)
          : await api.getRecommendations(mode);
        if (id !== requestId.current) return;
        setBatch(res);
        setActiveIndex(0);
      } catch (err) {
        if (id === requestId.current)
          setError(err.message || "Failed to load recommendations");
      } finally {
        if (id === requestId.current) setBusy(false);
      }
    },
    [user, controllerType],
  );

  useEffect(() => {
    if (user) {
      loadRecommendations(controllerType, false);
    }
  }, [user, controllerType, loadRecommendations]);

  // Log video impression once per batch item
  useEffect(() => {
    if (!user || !batch || !activeVideo) return;
    const key = `${batch.batch_id}-${activeVideo.id}-impression`;
    if (impressionSentRef.current.has(key)) return;
    impressionSentRef.current.add(key);

    api
      .recordInteraction({
        video_id: activeVideo.id,
        event_type: "impression",
        playing_time_ms: 0,
        duration_ms: activeVideo.duration_ms,
        playback_started: false,
        explicit_skip: false,
        client_event_id: key,
      })
      .catch(() => {});
  }, [user, batch, activeVideo]);

  const makeEventId = (suffix) =>
    `${batch?.batch_id || "b"}-${activeVideo?.id || 0}-${suffix}-${Date.now()}`;

  const handlePlay = () => {
    tracker.markPlaying();
    if (!user || !activeVideo) return;
    const key = `${batch?.batch_id}-${activeVideo.id}-started`;
    if (impressionSentRef.current.has(key)) return;
    impressionSentRef.current.add(key);
    api
      .recordInteraction({
        video_id: activeVideo.id,
        event_type: "started",
        playing_time_ms: 0,
        duration_ms: activeVideo.duration_ms,
        playback_started: true,
        explicit_skip: false,
        client_event_id: key,
      })
      .catch(() => {});
  };

  const handleLike = async () => {
    if (!activeVideo || busy || likedIds.has(activeVideo.id)) return;
    setBusy(true);
    try {
      await api.recordInteraction({
        video_id: activeVideo.id,
        event_type: "liked",
        playing_time_ms: tracker.getCurrentPlayingMs(),
        duration_ms: activeVideo.duration_ms,
        playback_started: tracker.playbackStarted,
        explicit_skip: false,
        client_event_id: makeEventId("like"),
      });
      setLikedIds((prev) => new Set([...prev, activeVideo.id]));
      setStatusMsg(`Liked "${activeVideo.title}".`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleAdvance = async (explicitSkip) => {
    if (!activeVideo || busy) return;
    setBusy(true);
    tracker.markPaused();
    const playedMs = tracker.getCurrentPlayingMs();
    if (!playedMs) {
      setBusy(false);
      setStatusMsg("No playback recorded. Choose another clip from the queue.");
      return;
    }
    try {
      const saved = await api.recordInteraction({
        video_id: activeVideo.id,
        event_type: explicitSkip ? "skipped" : "next",
        playing_time_ms: playedMs,
        duration_ms: activeVideo.duration_ms,
        playback_started: tracker.playbackStarted,
        explicit_skip: explicitSkip,
        client_event_id: makeEventId(explicitSkip ? "skip" : "next"),
      });
      setStatusMsg(
        `Recorded ${saved.event_type.toUpperCase()} (WR=${saved.watch_ratio.toFixed(
          2,
        )}, SkipSeverity=${saved.skip_severity.toFixed(2)}) — refreshing adaptive Top-10...`,
      );
      await loadRecommendations(controllerType, true);
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  };

  const handleEnded = async () => {
    if (!activeVideo || busy) return;
    setBusy(true);
    try {
      await api.recordInteraction({
        video_id: activeVideo.id,
        event_type: "completed",
        playing_time_ms: tracker.getCurrentPlayingMs(),
        duration_ms: activeVideo.duration_ms,
        playback_started: true,
        explicit_skip: false,
        client_event_id: makeEventId("completed"),
      });
      setStatusMsg(
        `Completed "${activeVideo.title}" — recalculating Q(u), H(u), γ...`,
      );
      await loadRecommendations(controllerType, true);
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  };

  if (!user) {
    return (
      <div className="mx-auto mt-16 max-w-lg px-4 text-center">
        <div className="rounded-2xl border border-slate-800 bg-slate-900 p-8">
          <h1 className="text-xl font-bold text-white">
            Sign in to Use the Adaptive Feed
          </h1>
          <p className="mt-2 text-sm text-slate-400">
            Authentication ensures your skip history, watch ratios, Q(u), and
            H(u) persist across sessions.
          </p>
          <div className="mt-6 flex justify-center gap-3">
            <Link
              to="/login"
              className="rounded-xl bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white"
            >
              Sign In
            </Link>
            <Link
              to="/register"
              className="rounded-xl border border-slate-700 px-5 py-2.5 text-sm font-semibold text-slate-200"
            >
              Register
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-6">
      <div className="grid gap-8 lg:grid-cols-12">
        {/* Left/Center: Short Video Player & Controls */}
        <div className="lg:col-span-6">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <h1 className="text-xl font-bold text-white">
                Adaptive Short-Video Feed
              </h1>
              <p className="text-xs text-slate-400">
                Each Skip, Next, or Completion dynamically recalculates Q(u),
                H(u), γ, and Top-10 reranking.
              </p>
            </div>
            <select
              value={controllerType}
              disabled={busy}
              onChange={(e) => setControllerType(e.target.value)}
              className="rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-white"
            >
              {Object.entries({
                qh: "Skip × repetition",
                none: "Relevance only",
                fixed: "Fixed",
                h: "Repetition only",
                fixed_ref: "Fixed reference",
                h_ref: "Repetition reference",
                mean_q: "Historical mean Q",
              }).map(([key, name]) => (
                <option key={key} value={key}>
                  {name}
                </option>
              ))}
            </select>
          </div>

          {batch && (
            <p className="mb-3 text-xs text-amber-300">
              {batch.data_source_label} · {batch.candidate_pool_size} candidates
            </p>
          )}
          {error && (
            <div className="mb-3 rounded-xl border border-red-500/40 bg-red-500/10 p-3 text-xs text-red-300">
              {error}
            </div>
          )}

          {activeVideo ? (
            <>
              <VideoPlayer
                video={activeVideo}
                watchRatio={tracker.watchRatio}
                playingTimeMs={tracker.playingTimeMs}
                onPlay={handlePlay}
                onPause={tracker.markPaused}
                onEnded={handleEnded}
              />
              <InteractionControls
                disabled={busy}
                liked={likedIds.has(activeVideo.id)}
                onLike={handleLike}
                onSkip={() => handleAdvance(true)}
                onNext={() => handleAdvance(false)}
              />
            </>
          ) : (
            <div className="flex h-96 items-center justify-center rounded-2xl border border-slate-800 bg-slate-900 text-sm text-slate-400">
              {batch
                ? "No unseen videos left in this catalog."
                : "Loading recommendations…"}
            </div>
          )}

          {statusMsg && (
            <div className="mx-auto mt-4 max-w-sm rounded-xl border border-blue-500/30 bg-blue-950/30 p-3 text-xs text-blue-200">
              {statusMsg}
            </div>
          )}
        </div>

        {/* Right: Live Adaptive Telemetry + Current Top-10 Queue */}
        <div className="space-y-5 lg:col-span-6">
          {batch && (
            <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-5">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-semibold uppercase tracking-wider text-blue-300">
                  Live Adaptive Controller State
                </h2>
                <button
                  onClick={() => loadRecommendations(controllerType, true)}
                  disabled={busy}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-700 px-2.5 py-1 text-xs text-slate-300 hover:bg-slate-800"
                >
                  <RefreshCw
                    className={`h-3.5 w-3.5 ${busy ? "animate-spin" : ""}`}
                  />
                  Refresh Top-10
                </button>
              </div>

              <div className="mt-3 grid grid-cols-3 gap-3">
                <div className="rounded-xl bg-slate-950 p-3">
                  <div className="text-[11px] text-slate-400">Q(u) Skip</div>
                  <div className="text-xl font-bold text-amber-400">
                    {batch.signals.q_value.toFixed(4)}
                  </div>
                </div>
                <div className="rounded-xl bg-slate-950 p-3">
                  <div className="text-[11px] text-slate-400">H(u) Homog.</div>
                  <div className="text-xl font-bold text-purple-400">
                    {batch.signals.h_value.toFixed(4)}
                  </div>
                </div>
                <div className="rounded-xl bg-slate-950 p-3">
                  <div className="text-[11px] text-slate-400">Gamma (γ)</div>
                  <div className="text-xl font-bold text-emerald-400">
                    {batch.controller.gamma.toFixed(4)}
                  </div>
                </div>
              </div>

              <p className="mt-3 text-xs leading-relaxed text-slate-300">
                {batch.controller.explanation}
              </p>
              <Link
                to="/research"
                className="mt-3 inline-block text-xs font-semibold text-blue-400 hover:underline"
              >
                Inspect full math & 7-way comparison in Researcher Dashboard →
              </Link>
            </div>
          )}

          {/* Current Top-10 Ranked Slate */}
          <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-5">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-semibold text-white">
                Current Top-10 Ranked Slate
              </h2>
              {batch && (
                <span className="text-xs text-emerald-300">
                  ILD: {batch.intra_list_diversity.toFixed(3)} •{" "}
                  {batch.unique_categories} Categories
                </span>
              )}
            </div>
            <div className="mt-3 space-y-2.5">
              {batch?.items?.map((item, idx) => (
                <RecommendationCard
                  key={item.video.id}
                  item={item}
                  active={idx === activeIndex}
                  onSelect={() => setActiveIndex(idx)}
                />
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
