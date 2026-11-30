import { useCallback, useEffect, useRef, useState } from "react";

/**
 * Tracks active playback time (ms) for the current video accurately:
 * - Only accumulates time while the HTML5 <video> is actively playing.
 * - Pauses accumulation on tab blur/hidden or video pause.
 * - Exposes watchRatio and skipSeverity = 1 - min(watchRatio, 1.0) in real time.
 */
export function useWatchTracker(videoId, durationMs) {
  const [playingTimeMs, setPlayingTimeMs] = useState(0);
  const [playbackStarted, setPlaybackStarted] = useState(false);
  const isPlayingRef = useRef(false);
  const lastTickRef = useRef(null);
  const accumulatedRef = useRef(0);

  useEffect(() => {
    // Reset cleanly when switching videos
    accumulatedRef.current = 0;
    isPlayingRef.current = false;
    lastTickRef.current = null;
    setPlayingTimeMs(0);
    setPlaybackStarted(false);
  }, [videoId]);

  useEffect(() => {
    const timer = setInterval(() => {
      if (isPlayingRef.current && lastTickRef.current !== null && !document.hidden) {
        const now = performance.now();
        accumulatedRef.current += Math.max(0, now - lastTickRef.current);
        lastTickRef.current = now;
        setPlayingTimeMs(Math.round(accumulatedRef.current));
      }
    }, 150);

    const onVisibilityChange = () => {
      if (document.hidden && isPlayingRef.current && lastTickRef.current !== null) {
        accumulatedRef.current += Math.max(0, performance.now() - lastTickRef.current);
        lastTickRef.current = null;
        setPlayingTimeMs(Math.round(accumulatedRef.current));
      } else if (!document.hidden && isPlayingRef.current) {
        lastTickRef.current = performance.now();
      }
    };

    document.addEventListener("visibilitychange", onVisibilityChange);
    return () => {
      clearInterval(timer);
      document.removeEventListener("visibilitychange", onVisibilityChange);
    };
  }, []);

  const markPlaying = useCallback(() => {
    setPlaybackStarted(true);
    isPlayingRef.current = true;
    lastTickRef.current = performance.now();
  }, []);

  const markPaused = useCallback(() => {
    if (isPlayingRef.current && lastTickRef.current !== null) {
      accumulatedRef.current += Math.max(0, performance.now() - lastTickRef.current);
      setPlayingTimeMs(Math.round(accumulatedRef.current));
    }
    isPlayingRef.current = false;
    lastTickRef.current = null;
  }, []);

  const getCurrentPlayingMs = useCallback(() => {
    let total = accumulatedRef.current;
    if (isPlayingRef.current && lastTickRef.current !== null) {
      total += Math.max(0, performance.now() - lastTickRef.current);
    }
    return Math.round(total);
  }, []);

  const safeDuration = durationMs > 0 ? durationMs : 15000;
  const watchRatio = playingTimeMs / safeDuration;
  const skipSeverity = Math.max(0, 1.0 - Math.min(watchRatio, 1.0));

  return {
    playingTimeMs,
    playbackStarted,
    watchRatio,
    skipSeverity,
    markPlaying,
    markPaused,
    getCurrentPlayingMs,
  };
}
