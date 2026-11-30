"""
Relevance scoring preserving exact formula from sadproject.ipynb (cell 4469505b) & Section 3.2:
    Popularity_score(v) = pop_map[v] / max_pop
    If user has no history: Relevance(u, v) = Popularity_score(v)
    Otherwise:              Relevance(u, v) = 0.9 * CF_score(u, v) + 0.1 * Popularity_score(v)
"""

from dataclasses import dataclass
from typing import Mapping, Sequence
from app.recommendation.collaborative_filtering import CooccurrenceCFModel


@dataclass(frozen=True)
class RelevanceBreakdown:
    video_id: int
    cf_score: float
    popularity_score: float
    relevance_score: float
    used_cold_start_fallback: bool


def compute_popularity_score(video_id: int, pop_map: Mapping[int, int], max_pop: int) -> float:
    if max_pop <= 0:
        return 0.0
    return float(pop_map.get(int(video_id), 0)) / float(max_pop)


def compute_relevance_breakdown(
    user_history_ids: Sequence[int],
    candidate_id: int,
    cf_model: CooccurrenceCFModel,
    pop_map: Mapping[int, int],
    max_pop: int,
    cf_weight: float = 0.9,
    pop_weight: float = 0.1,
) -> RelevanceBreakdown:
    pop_score = compute_popularity_score(candidate_id, pop_map, max_pop)
    if not user_history_ids:
        return RelevanceBreakdown(
            video_id=int(candidate_id),
            cf_score=0.0,
            popularity_score=pop_score,
            relevance_score=pop_score,
            used_cold_start_fallback=True,
        )

    cf_score = cf_model.score_candidate(user_history_ids, candidate_id)
    relevance = cf_weight * cf_score + pop_weight * pop_score
    return RelevanceBreakdown(
        video_id=int(candidate_id),
        cf_score=cf_score,
        popularity_score=pop_score,
        relevance_score=relevance,
        used_cold_start_fallback=False,
    )
