"""
Fixed-input unit tests verifying mathematical correctness and exact numerical parity
between the live backend recommendation modules and `sadproject.ipynb`.
"""

import math
import pytest

from app.recommendation.adaptive_controller import AdaptiveDiversityController
from app.recommendation.candidate_generation import generate_popularity_candidates
from app.recommendation.collaborative_filtering import CooccurrenceCFModel
from app.recommendation.recommendation_engine import RecommendationEngine
from app.recommendation.relevance import compute_relevance_breakdown
from app.recommendation.reranking import calculate_ild, category_overlap_rerank
from app.recommendation.user_signals import (
    ConsumptionEvent,
    compute_skip_severity,
    compute_user_signals,
    compute_watch_ratio,
    detect_skip_event,
)


def test_watch_ratio_and_skip_severity():
    assert math.isclose(compute_watch_ratio(5000, 20000), 0.25)
    assert math.isclose(compute_skip_severity(5000, 20000), 0.75)
    # Loop playback > 100% clips to 1.0 -> skip severity = 0.0
    assert math.isclose(compute_watch_ratio(30000, 15000), 2.0)
    assert math.isclose(compute_skip_severity(30000, 15000), 0.0)
    with pytest.raises(ValueError):
        compute_watch_ratio(1000, 0)


def test_skip_detection_rule():
    # Unstarted impression is never a skip
    assert detect_skip_event(0, 15000, explicit_skip_clicked=False, playback_started=False) is False
    # Explicit skip click after start IS a skip
    assert detect_skip_event(8000, 15000, explicit_skip_clicked=True, playback_started=True) is True
    # Early navigation below threshold IS a skip
    assert detect_skip_event(2000, 15000, explicit_skip_clicked=False, playback_started=True, skip_threshold=0.30) is True
    # Sufficient watch ratio is NOT a skip
    assert detect_skip_event(9000, 15000, explicit_skip_clicked=False, playback_started=True, skip_threshold=0.30) is False


def test_user_signals_notebook_parity():
    # Cold start: Q = 0.5, H = 0.5
    s0 = compute_user_signals([], window_size=5)
    assert s0.q_value == 0.5 and s0.h_value == 0.5 and s0.is_cold_start is True

    # Single item: exact parity with notebook cell d0c6b3f2 (row 1 -> row 2)
    e1 = ConsumptionEvent(video_id=1, category_id=380, playing_time_ms=1299, duration_ms=10000, event_type="skipped")
    s1 = compute_user_signals([e1], window_size=5)
    assert math.isclose(s1.q_value, 0.8701, abs_tol=1e-4)
    assert s1.h_value == 1.0

    # Two distinct categories: H = 0.0
    e2 = ConsumptionEvent(video_id=2, category_id=386, playing_time_ms=10047, duration_ms=10000, event_type="completed")
    s2 = compute_user_signals([e1, e2], window_size=5)
    assert math.isclose(s2.q_value, 0.8701 / 2.0, abs_tol=1e-4)
    assert s2.h_value == 0.0

    # 5 items with 2 sharing category 381 (1 matching pair out of C(5,2)=10 -> H = 0.1)
    events = [
        ConsumptionEvent(1, 381, 10000, 10000, "completed"),
        ConsumptionEvent(2, 382, 9000, 10000, "completed"),
        ConsumptionEvent(3, 401, 9500, 10000, "completed"),
        ConsumptionEvent(4, 381, 7000, 10000, "next"),
        ConsumptionEvent(5, 380, 2000, 10000, "skipped"),
    ]
    s5 = compute_user_signals(events, window_size=5)
    assert math.isclose(s5.h_value, 0.1, abs_tol=1e-6)
    expected_q = (0.0 + 0.1 + 0.05 + 0.3 + 0.8) / 5.0
    assert math.isclose(s5.q_value, expected_q, abs_tol=1e-6)


def test_adaptive_controller_multiplicative_and_additive_calibration():
    ctrl = AdaptiveDiversityController()

    # Exact outputs verified against sadproject.ipynb cell c495aeb5
    c_ll = ctrl.compute(0.1, 0.1, "multiplicative")
    assert math.isclose(c_ll.g_value, 0.2729, abs_tol=1e-4)
    assert math.isclose(c_ll.gamma, 0.2637, abs_tol=1e-4)

    c_hl = ctrl.compute(0.9, 0.1, "multiplicative")
    assert math.isclose(c_hl.g_value, 0.3058, abs_tol=1e-4)
    assert math.isclose(c_hl.gamma, 0.2835, abs_tol=1e-4)

    c_hh = ctrl.compute(0.9, 0.9, "multiplicative")
    assert math.isclose(c_hh.g_value, 0.6502, abs_tol=1e-4)
    assert math.isclose(c_hh.gamma, 0.4901, abs_tol=1e-4)

    # Additive formulation: g_add = sigmoid(Q + H - 1), gamma = 0.1 + 0.6 * g_add
    a_hl = ctrl.compute(0.9, 0.1, "additive")
    assert math.isclose(a_hl.g_value, 0.5000, abs_tol=1e-4)
    assert math.isclose(a_hl.gamma, 0.4000, abs_tol=1e-4)

    a_hh = ctrl.compute(0.9, 0.9, "additive")
    assert math.isclose(a_hh.g_value, 0.6900, abs_tol=1e-4)
    assert math.isclose(a_hh.gamma, 0.5140, abs_tol=1e-4)


def test_relevance_scoring_and_reranking_math():
    cf = CooccurrenceCFModel.fit_from_user_histories({1: [10, 20, 30], 2: [10, 20, 40]})
    pop_map = {10: 100, 20: 80, 30: 60, 40: 50, 50: 40, 60: 30}
    tags = {10: 1, 20: 1, 30: 1, 40: 2, 50: 3, 60: 4}

    # Cold start user -> Relevance equals Popularity_score
    b_cold = compute_relevance_breakdown([], 20, cf, pop_map, 100)
    assert b_cold.used_cold_start_fallback is True
    assert math.isclose(b_cold.relevance_score, 0.8)

    # Warm user watched [10]: cooccurrence(10, 20) = 2 -> cf = 2.0, pop = 0.8 -> rel = 0.9*2 + 0.1*0.8 = 1.88
    b_warm = compute_relevance_breakdown([10], 20, cf, pop_map, 100)
    assert math.isclose(b_warm.cf_score, 2.0)
    assert math.isclose(b_warm.popularity_score, 0.8)
    assert math.isclose(b_warm.relevance_score, 1.88)

    # Candidate exclusion
    cands = generate_popularity_candidates([10, 20, 30, 40, 50, 60], watched_video_ids=[10], pool_size=500)
    assert 10 not in cands
    assert cands == [20, 30, 40, 50, 60]

    # Category-overlap penalty reduces same-category repeat at high gamma
    rel_map = {cid: compute_relevance_breakdown([10], cid, cf, pop_map, 100) for cid in cands}
    # Video 20 (cat 1, rel=1.88) wins rank 1. Video 30 (cat 1, rel=0.96) vs Video 40 (cat 2, rel=0.95):
    # At gamma=0.0, rank 2 is video 30; at gamma=0.5, penalty=1.0 on cat 1 makes video 40 beat video 30!
    recs_rel = category_overlap_rerank(cands, rel_map, tags, gamma=0.0, top_n=5)
    recs_div = category_overlap_rerank(cands, rel_map, tags, gamma=0.5, top_n=5)
    assert recs_rel[1].video_id == 30
    assert recs_div[1].video_id == 40
    assert math.isclose(calculate_ild([20, 40, 50, 60, 30], tags), 0.9)


def test_engine_controlled_comparison_and_scenarios():
    cf = CooccurrenceCFModel.fit_from_user_histories({
        101: [1, 2, 3, 4, 5],
        102: [1, 2, 6, 7, 8],
        103: [2, 3, 9, 10],
    })
    pop_map = {i: 100 - i * 5 for i in range(1, 13)}
    tags = {1: 381, 2: 381, 3: 381, 4: 381, 5: 380, 6: 403, 7: 386, 8: 391, 9: 390, 10: 379, 11: 392, 12: 381}
    engine = RecommendationEngine(cf_model=cf, pop_map=pop_map, video_to_category=tags, top_k=5)

    # Scenario D: Repeated skips + homogeneous category (381) -> higher gamma than diverse watched
    diverse_history = [
        ConsumptionEvent(5, 380, 15000, 15000, "completed"),
        ConsumptionEvent(6, 403, 15000, 15000, "completed"),
        ConsumptionEvent(7, 386, 15000, 15000, "completed"),
    ]
    fatigued_history = [
        ConsumptionEvent(1, 381, 1000, 15000, "skipped"),
        ConsumptionEvent(2, 381, 1500, 15000, "skipped"),
        ConsumptionEvent(3, 381, 1000, 15000, "skipped"),
    ]
    res_diverse = engine.recommend(diverse_history, controller_type="multiplicative")
    res_fatigued = engine.recommend(fatigued_history, controller_type="multiplicative")

    assert res_fatigued.signals.q_value > res_diverse.signals.q_value
    assert res_fatigued.signals.h_value > res_diverse.signals.h_value
    assert res_fatigued.controller.gamma > res_diverse.controller.gamma

    comp = engine.compare_methods(fatigued_history)
    assert set(comp.keys()) == {"relevance_only", "fixed_gamma", "multiplicative", "additive"}
    pool_sizes = {v.candidate_pool_size for v in comp.values()}
    assert len(pool_sizes) == 1  # Controlled identical candidate pool
