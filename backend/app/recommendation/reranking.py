"""
MMR-inspired Category-Overlap-Penalty Reranker (exact parity with sadproject.ipynb cell a1c40d52).

Formula:
    Score(v) = (1 - gamma) * Rel(v) - gamma * CategoryPenalty(v)
where CategoryPenalty(v) is the fraction of already-selected items sharing candidate v's category.

Note: This is an MMR-inspired category-overlap-penalty reranker, NOT canonical MMR.
"""

from dataclasses import dataclass
from typing import List, Mapping, Sequence
from app.recommendation.relevance import RelevanceBreakdown


@dataclass(frozen=True)
class RankedRecommendation:
    rank: int
    video_id: int
    category_id: int
    cf_score: float
    popularity_score: float
    relevance_score: float
    category_penalty: float
    gamma: float
    final_score: float
    reason: str


def category_overlap_rerank(
    candidate_pool: Sequence[int],
    relevance_map: Mapping[int, RelevanceBreakdown],
    video_to_category: Mapping[int, int],
    gamma: float,
    top_n: int = 5,
) -> List[RankedRecommendation]:
    """
    Greedily select `top_n` videos maximizing:
        Score(v) = (1.0 - gamma) * Rel(v) - gamma * CategoryPenalty(v)
    Preserves exact tie-breaking semantics of sadproject.ipynb (strict `>` over candidate_pool order).
    """
    selected_ids: List[int] = []
    selected_categories: List[int] = []
    candidates_left: List[int] = list(candidate_pool)
    results: List[RankedRecommendation] = []

    while len(selected_ids) < top_n and candidates_left:
        best_score = -float("inf")
        best_cand: int | None = None
        best_penalty = 0.0
        best_breakdown: RelevanceBreakdown | None = None
        best_tag = -1

        for cand in candidates_left:
            breakdown = relevance_map[cand]
            rel = breakdown.relevance_score
            cand_tag = int(video_to_category.get(cand, -1))

            if selected_ids:
                matches = sum(1 for t in selected_categories if t == cand_tag)
                penalty = matches / float(len(selected_ids))
            else:
                penalty = 0.0

            score = (1.0 - gamma) * rel - gamma * penalty

            if score > best_score:
                best_score = score
                best_cand = cand
                best_penalty = penalty
                best_breakdown = breakdown
                best_tag = cand_tag

        if best_cand is None or best_breakdown is None:
            break

        rank = len(selected_ids) + 1
        if rank == 1:
            reason = (
                f"Selected at Rank #1 with highest relevance ({best_breakdown.relevance_score:.4f}); "
                f"no prior selected items so CategoryPenalty = 0.0000."
            )
        elif best_penalty == 0.0:
            reason = (
                f"Selected at Rank #{rank}: category {best_tag} has 0 overlap with Ranks 1-{rank-1} "
                f"(Penalty = 0.0000), maximizing (1-{gamma:.3f})*{best_breakdown.relevance_score:.4f}."
            )
        else:
            reason = (
                f"Selected at Rank #{rank}: despite CategoryPenalty = {best_penalty:.4f} for repeated category {best_tag}, "
                f"relevance ({best_breakdown.relevance_score:.4f}) outweighed the diversity penalty at gamma = {gamma:.4f}."
            )

        results.append(
            RankedRecommendation(
                rank=rank,
                video_id=best_cand,
                category_id=best_tag,
                cf_score=best_breakdown.cf_score,
                popularity_score=best_breakdown.popularity_score,
                relevance_score=best_breakdown.relevance_score,
                category_penalty=best_penalty,
                gamma=gamma,
                final_score=best_score,
                reason=reason,
            )
        )
        selected_ids.append(best_cand)
        selected_categories.append(best_tag)
        candidates_left.remove(best_cand)

    return results


def calculate_ild(video_ids: Sequence[int], video_to_category: Mapping[int, int]) -> float:
    """
    Intra-List Diversity (ILD) using category tag dissimilarity (exact parity with sadproject.ipynb).
    """
    n = len(video_ids)
    if n <= 1:
        return 1.0
    diff_count = 0
    total_pairs = 0
    for i in range(n):
        tag_i = video_to_category.get(video_ids[i], -1)
        for j in range(i + 1, n):
            tag_j = video_to_category.get(video_ids[j], -1)
            total_pairs += 1
            if tag_i != tag_j:
                diff_count += 1
    return diff_count / float(total_pairs)
