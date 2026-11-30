"""
Popularity-based Top-K candidate generation (Top-500 in offline research).
Previously watched items are excluded while preserving deterministic popularity rank order.
"""

from typing import Iterable, List, Mapping, Sequence, Set


def generate_popularity_candidates(
    popularity_ranked_ids: Sequence[int],
    watched_video_ids: Iterable[int],
    pool_size: int = 500,
) -> List[int]:
    """
    Return up to `pool_size` most popular video IDs excluding previously watched items.
    """
    if pool_size <= 0:
        return []
    seen: Set[int] = set(watched_video_ids)
    candidates: List[int] = []
    for vid in popularity_ranked_ids:
        if vid not in seen:
            candidates.append(vid)
            if len(candidates) >= pool_size:
                break
    return candidates


def rank_ids_by_popularity(pop_map: Mapping[int, int]) -> List[int]:
    """Deterministically rank video IDs descending by popularity count, tie-breaking by ID."""
    return [
        vid
        for vid, _ in sorted(pop_map.items(), key=lambda kv: (-kv[1], kv[0]))
    ]
