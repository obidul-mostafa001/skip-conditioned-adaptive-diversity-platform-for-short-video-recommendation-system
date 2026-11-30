"""
Pure-Python user signal computation matching sadproject.ipynb (cell d0c6b3f2).

Formulas preserved verbatim:
  watch_ratio   = playing_time_ms / duration_ms
  skip_severity = 1.0 - min(watch_ratio, 1.0)
  WINDOW_SIZE   = 5 (trailing consumption history strictly prior to recommendation)
  Cold-start:
    len(history) == 0 -> Q(u) = 0.5, H(u) = 0.5
    len(history) == 1 -> Q(u) = skip_severity[0], H(u) = 1.0
    len(history) >= 2 -> Q(u) = mean(recent_skips),
                         H(u) = matching_unordered_category_pairs / total_unordered_pairs
"""

from dataclasses import dataclass
from typing import List, Sequence


CONSUMPTION_EVENT_TYPES = frozenset({"skipped", "completed", "next"})


@dataclass(frozen=True)
class ConsumptionEvent:
    video_id: int
    category_id: int
    playing_time_ms: int
    duration_ms: int
    event_type: str = "completed"


@dataclass(frozen=True)
class UserSignals:
    q_value: float
    h_value: float
    window_size: int
    effective_history_count: int
    recent_skip_severities: List[float]
    recent_categories: List[int]
    is_cold_start: bool


def compute_watch_ratio(playing_time_ms: int, duration_ms: int) -> float:
    """Compute WR = playing_time_ms / duration_ms. Raises ValueError if duration_ms <= 0."""
    if duration_ms <= 0:
        raise ValueError("duration_ms must be strictly positive (> 0)")
    if playing_time_ms < 0:
        raise ValueError("playing_time_ms cannot be negative")
    return float(playing_time_ms) / float(duration_ms)


def compute_skip_severity(playing_time_ms: int, duration_ms: int) -> float:
    """Compute continuous skip severity: 1.0 - min(watch_ratio, 1.0) in [0.0, 1.0]."""
    wr = compute_watch_ratio(playing_time_ms, duration_ms)
    clipped = min(wr, 1.0)
    return max(0.0, 1.0 - clipped)


def detect_skip_event(
    playing_time_ms: int,
    duration_ms: int,
    explicit_skip_clicked: bool = False,
    playback_started: bool = True,
    skip_threshold: float = 0.30,
) -> bool:
    """
    Consistent, documented live skip-detection rule:
    - Navigation away without playback ever starting is NOT counted as a skip.
    - Clicking the explicit Skip button after playback starts counts as a skip.
    - Navigating to the next video after playback starts with watch_ratio < skip_threshold
      also counts as a skip.
    """
    if not playback_started or duration_ms <= 0:
        return False
    if explicit_skip_clicked:
        return True
    wr = compute_watch_ratio(max(0, playing_time_ms), duration_ms)
    return wr < skip_threshold


def compute_user_signals(
    history: Sequence[ConsumptionEvent],
    window_size: int = 5,
) -> UserSignals:
    """
    Compute Q(u) (recent skip signal) and H(u) (recent category homogeneity)
    over the trailing `window_size` consumption events.
    Exact parity with sadproject.ipynb cell d0c6b3f2.
    """
    if window_size <= 0:
        raise ValueError("window_size must be positive")

    consumption = [
        ev for ev in history
        if ev.event_type in CONSUMPTION_EVENT_TYPES and ev.duration_ms > 0
    ]

    if len(consumption) == 0:
        return UserSignals(
            q_value=0.5,
            h_value=0.5,
            window_size=window_size,
            effective_history_count=0,
            recent_skip_severities=[],
            recent_categories=[],
            is_cold_start=True,
        )

    recent = consumption[-window_size:]
    recent_skips = [
        compute_skip_severity(ev.playing_time_ms, ev.duration_ms)
        for ev in recent
    ]
    recent_tags = [int(ev.category_id) for ev in recent]

    # Q(u): arithmetic mean of recent skip severities
    q_val = sum(recent_skips) / len(recent_skips)

    # H(u): proportion of unordered tag pairs that are identical (fallback 1.0 for 1 item)
    if len(recent_tags) > 1:
        pairs = 0
        matches = 0
        for i in range(len(recent_tags)):
            for j in range(i + 1, len(recent_tags)):
                pairs += 1
                if recent_tags[i] == recent_tags[j]:
                    matches += 1
        h_val = matches / pairs
    else:
        h_val = 1.0

    return UserSignals(
        q_value=float(q_val),
        h_value=float(h_val),
        window_size=window_size,
        effective_history_count=len(recent),
        recent_skip_severities=recent_skips,
        recent_categories=recent_tags,
        is_cold_start=False,
    )
