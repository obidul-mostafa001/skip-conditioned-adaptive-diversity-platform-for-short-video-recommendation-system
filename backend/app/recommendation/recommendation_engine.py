"""
Pure-Python Recommendation Engine orchestrating all five research stages:
1. Popularity-based Top-K candidate generation (excluding watched items)
2. Relevance scoring: 0.9 * CF_score + 0.1 * Popularity_score
3. Adaptive user signals: Q(u) & H(u) over trailing window W=5
4. Adaptive gamma controller (multiplicative or additive)
5. Category-overlap-penalty reranking (Top-5)
"""

from dataclasses import dataclass
from typing import Dict, List, Mapping, Sequence

from app.recommendation.adaptive_controller import AdaptiveDiversityController, ControllerOutput
from app.recommendation.candidate_generation import generate_popularity_candidates, rank_ids_by_popularity
from app.recommendation.collaborative_filtering import CooccurrenceCFModel
from app.recommendation.relevance import RelevanceBreakdown, compute_relevance_breakdown
from app.recommendation.reranking import RankedRecommendation, calculate_ild, category_overlap_rerank
from app.recommendation.user_signals import ConsumptionEvent, UserSignals, compute_user_signals


@dataclass(frozen=True)
class RecommendationResult:
    signals: UserSignals
    controller: ControllerOutput
    candidate_pool_size: int
    recommendations: List[RankedRecommendation]
    intra_list_diversity: float
    unique_categories: int


class RecommendationEngine:
    def __init__(
        self,
        cf_model: CooccurrenceCFModel,
        pop_map: Mapping[int, int],
        video_to_category: Mapping[int, int],
        window_size: int = 5,
        candidate_pool_size: int = 500,
        top_k: int = 5,
        default_controller: str = "multiplicative",
        fixed_gamma_val: float = 0.4,
    ):
        self.cf_model = cf_model
        self.pop_map = dict(pop_map)
        self.max_pop = max(self.pop_map.values()) if self.pop_map else 1
        self.popularity_ranked_ids = rank_ids_by_popularity(self.pop_map)
        self.video_to_category = {int(k): int(v) for k, v in video_to_category.items()}
        self.window_size = window_size
        self.candidate_pool_size = candidate_pool_size
        self.top_k = top_k
        self.default_controller = default_controller
        self.fixed_gamma_val = fixed_gamma_val
        self.controller = AdaptiveDiversityController()

    def _score_candidates(
        self,
        watched_ids: Sequence[int],
        candidate_pool: Sequence[int],
    ) -> Dict[int, RelevanceBreakdown]:
        return {
            cid: compute_relevance_breakdown(
                user_history_ids=watched_ids,
                candidate_id=cid,
                cf_model=self.cf_model,
                pop_map=self.pop_map,
                max_pop=self.max_pop,
            )
            for cid in candidate_pool
        }

    def recommend(
        self,
        history: Sequence[ConsumptionEvent],
        controller_type: str | None = None,
        fixed_gamma_val: float | None = None,
        exclude_watched: bool = True,
    ) -> RecommendationResult:
        mode = controller_type or self.default_controller
        fixed_g = self.fixed_gamma_val if fixed_gamma_val is None else fixed_gamma_val

        signals = compute_user_signals(history, window_size=self.window_size)
        controller_out = self.controller.compute(
            q_val=signals.q_value,
            h_val=signals.h_value,
            controller_type=mode,
            fixed_gamma_val=fixed_g,
        )

        watched_ids = [ev.video_id for ev in history]
        candidate_pool = generate_popularity_candidates(
            popularity_ranked_ids=self.popularity_ranked_ids,
            watched_video_ids=watched_ids if exclude_watched else [],
            pool_size=self.candidate_pool_size,
        )
        # If user has exhausted entire small demo catalog, transparently reopen full pool
        if len(candidate_pool) < self.top_k:
            candidate_pool = generate_popularity_candidates(
                popularity_ranked_ids=self.popularity_ranked_ids,
                watched_video_ids=[],
                pool_size=self.candidate_pool_size,
            )

        relevance_map = self._score_candidates(watched_ids, candidate_pool)
        ranked = category_overlap_rerank(
            candidate_pool=candidate_pool,
            relevance_map=relevance_map,
            video_to_category=self.video_to_category,
            gamma=controller_out.gamma,
            top_n=self.top_k,
        )
        rec_ids = [r.video_id for r in ranked]
        ild = calculate_ild(rec_ids, self.video_to_category)
        unique_cats = len({r.category_id for r in ranked})

        return RecommendationResult(
            signals=signals,
            controller=controller_out,
            candidate_pool_size=len(candidate_pool),
            recommendations=ranked,
            intra_list_diversity=ild,
            unique_categories=unique_cats,
        )

    def compare_methods(
        self,
        history: Sequence[ConsumptionEvent],
        fixed_gamma_val: float | None = None,
        exclude_watched: bool = True,
    ) -> Dict[str, RecommendationResult]:
        """
        Controlled 4-way comparison over the EXACT SAME frozen candidate pool and relevance scores:
          1. relevance_only
          2. fixed_gamma
          3. multiplicative
          4. additive
        """
        fixed_g = self.fixed_gamma_val if fixed_gamma_val is None else fixed_gamma_val
        signals = compute_user_signals(history, window_size=self.window_size)
        watched_ids = [ev.video_id for ev in history]

        frozen_pool = generate_popularity_candidates(
            popularity_ranked_ids=self.popularity_ranked_ids,
            watched_video_ids=watched_ids if exclude_watched else [],
            pool_size=self.candidate_pool_size,
        )
        if len(frozen_pool) < self.top_k:
            frozen_pool = generate_popularity_candidates(
                popularity_ranked_ids=self.popularity_ranked_ids,
                watched_video_ids=[],
                pool_size=self.candidate_pool_size,
            )

        frozen_relevance = self._score_candidates(watched_ids, frozen_pool)
        comparison: Dict[str, RecommendationResult] = {}

        for mode in ("relevance_only", "fixed_gamma", "multiplicative", "additive"):
            ctrl = self.controller.compute(
                q_val=signals.q_value,
                h_val=signals.h_value,
                controller_type=mode,
                fixed_gamma_val=fixed_g,
            )
            ranked = category_overlap_rerank(
                candidate_pool=frozen_pool,
                relevance_map=frozen_relevance,
                video_to_category=self.video_to_category,
                gamma=ctrl.gamma,
                top_n=self.top_k,
            )
            rec_ids = [r.video_id for r in ranked]
            comparison[mode] = RecommendationResult(
                signals=signals,
                controller=ctrl,
                candidate_pool_size=len(frozen_pool),
                recommendations=ranked,
                intra_list_diversity=calculate_ild(rec_ids, self.video_to_category),
                unique_categories=len({r.category_id for r in ranked}),
            )

        return comparison
