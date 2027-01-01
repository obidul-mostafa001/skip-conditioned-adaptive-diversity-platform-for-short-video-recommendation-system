import MediaCredit from "./MediaCredit";
import React, { useEffect, useRef, useState } from "react";
import { Pause, Play, Volume2, VolumeX } from "lucide-react";

/**
 * Vertical Short-Video Player:
 * - Muted by default so audio never autoplays unexpectedly.
 * - Explicit Play/Pause & Mute/Unmute controls.
 * - Fires onPlayStart, onPause, and onEnded callbacks for accurate watch tracking.
 */
export default function VideoPlayer({
  video,
  watchRatio,
  playingTimeMs,
  onPlay,
  onPause,
  onEnded,
}) {
  const videoRef = useRef(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isMuted, setIsMuted] = useState(true);

  useEffect(() => {
    setIsPlaying(false);
    const el = videoRef.current;
    if (el) {
      el.currentTime = 0;
      el.muted = true;
      setIsMuted(true);
    }
  }, [video?.id]);

  const togglePlay = async () => {
    const el = videoRef.current;
    if (!el) return;
    if (el.paused) {
      try {
        await el.play();
        setIsPlaying(true);
      } catch {
        // Browser autoplay guard fallback
      }
    } else {
      el.pause();
      setIsPlaying(false);
    }
  };

  const toggleMute = () => {
    const el = videoRef.current;
    if (!el) return;
    el.muted = !el.muted;
    setIsMuted(el.muted);
  };

  if (!video) return null;

  const pct = Math.min(100, Math.round(watchRatio * 100));

  return (
    <div className="relative mx-auto w-full max-w-sm overflow-hidden rounded-2xl border border-slate-800 bg-black shadow-2xl">
      <div className="relative aspect-[9/14] w-full bg-slate-900">
        <video
          ref={videoRef}
          src={video.video_url}
          poster={video.thumbnail_url}
          muted={isMuted}
          playsInline
          onWaiting={onPause}
          onSeeking={onPause}
          onPlaying={() => {
            setIsPlaying(true);
            onPlay?.();
          }}
          onPause={() => {
            setIsPlaying(false);
            onPause?.();
          }}
          onEnded={() => {
            setIsPlaying(false);
            onPause?.();
            onEnded?.();
          }}
          onClick={togglePlay}
          className="h-full w-full cursor-pointer object-contain"
        />

        {/* Top overlay badges */}
        <div className="pointer-events-none absolute left-3 right-3 top-3 flex items-center justify-between gap-2">
          <span className="rounded-full bg-blue-600/90 px-2.5 py-1 text-xs font-semibold text-white">
            Cat #{video.category_id} • {video.category_name}
          </span>
          <span className="rounded-full bg-slate-950/80 px-2.5 py-1 text-xs font-mono text-emerald-300">
            WR: {watchRatio.toFixed(2)} ({(playingTimeMs / 1000).toFixed(1)}s /{" "}
            {(video.duration_ms / 1000).toFixed(0)}s)
          </span>
        </div>

        {/* Center play button when paused */}
        {!isPlaying && (
          <button
            onClick={togglePlay}
            className="absolute inset-0 m-auto flex h-16 w-16 items-center justify-center rounded-full bg-slate-950/75 text-white ring-2 ring-white/30 transition hover:scale-105"
            aria-label="Play video"
          >
            <Play className="ml-1 h-8 w-8" />
          </button>
        )}

        {/* Bottom metadata & audio toggle */}
        <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/90 via-black/50 to-transparent p-4">
          <div className="flex items-end justify-between gap-2">
            <div>
              <p className="text-xs font-medium text-blue-300">
                {video.source_url ? <a href={video.source_url} target="_blank" rel="noreferrer" className="underline">{video.creator} ↗</a> : video.creator} {video.subcategory}
              </p>
              <h3 className="text-base font-semibold text-white">
                {video.title}
              </h3>
              <MediaCredit video={video} />
            </div>
            <div className="flex gap-1.5">
              <button
                onClick={togglePlay}
                className="rounded-full bg-slate-800/80 p-2 text-white hover:bg-slate-700"
                title={isPlaying ? "Pause" : "Play"}
              >
                {isPlaying ? (
                  <Pause className="h-4 w-4" />
                ) : (
                  <Play className="h-4 w-4" />
                )}
              </button>
              <button
                hidden={!!video.media_credit}
                onClick={toggleMute}
                className="rounded-full bg-slate-800/80 p-2 text-white hover:bg-slate-700"
                title={isMuted ? "Unmute" : "Mute"}
              >
                {isMuted ? (
                  <VolumeX className="h-4 w-4" />
                ) : (
                  <Volume2 className="h-4 w-4" />
                )}
              </button>
            </div>
          </div>

          {/* Watch Ratio Progress Bar */}
          <div className="mt-3 h-1.5 w-full overflow-hidden rounded-full bg-slate-700">
            <div
              className="h-full bg-blue-500 transition-all duration-150"
              style={{ width: `${pct}%` }}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
