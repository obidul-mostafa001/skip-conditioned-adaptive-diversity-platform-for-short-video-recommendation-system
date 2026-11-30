"""
Service layer bridging PostgreSQL data models and the pure-Python RecommendationEngine.
Handles engine instantiation, decision logging for reproducibility, and read-only offline metrics.
"""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Dict, List
import uuid
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.interaction import Interaction, RecommendationLog
from app.models.video import Video
from app.recommendation.collaborative_filtering import CooccurrenceCFModel
from app.recommendation.recommendation_engine import RecommendationEngine, RecommendationResult
from app.recommendation.user_signals import CONSUMPTION_EVENT_TYPES
from app.schemas.recommendation import (
    ComparisonMethodResult,
    ComparisonResponse,
    ControllerSchema,
    RecommendationBatchResponse,
    RecommendedVideoItem,
    UserSignalSchema,
)
from app.schemas.video import VideoResponse
from app.services.event_service import get_user_consumption_events
from app.services.seed_service import build_demo_cooccurrence_histories

settings = get_settings()

ARTIFACTS_DIR = Path(__file__).resolve().parents[2] / "artifacts"
OFFLINE_METRICS_PATH = ARTIFACTS_DIR / "offline_metrics.json"


def load_offline_metrics() -> Dict:
    if not OFFLINE_METRICS_PATH.exists():
        return {"error": "offline_metrics.json not found"}
    with open(OFFLINE_METRICS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def build_live_engine(db: Session) -> tuple[RecommendationEngine, Dict[int, Video]]:
    """
    Build RecommendationEngine over current catalog videos + combined seed & live user co-occurrence.
    """
    videos = db.query(Video).order_by(Video.id.asc()).all()
    video_map = {v.id: v for v in videos}
    pop_map = {v.id: v.popularity_count for v in videos}
    video_to_category = {v.id: v.category_id for v in videos}

    # Combine deterministic demo seed histories with live persisted user consumption histories
    histories = build_demo_cooccurrence_histories(videos)
    live_rows = (
        db.query(Interaction.user_id, Interaction.video_id)
        .filter(Interaction.event_type.in_(list(CONSUMPTION_EVENT_TYPES)))
        .all()
    )
    for uid, vid in live_rows:
        histories.setdefault(uid, []).append(vid)

    cf_model = CooccurrenceCFModel.fit_from_user_histories(histories)

    engine = RecommendationEngine(
        cf_model=cf_model,
        pop_map=pop_map,
        video_to_category=video_to_category,
        window_size=settings.WINDOW_SIZE,
        candidate_pool_size=settings.CANDIDATE_POOL_SIZE,
        top_k=settings.TOP_K_RECOMMENDATIONS,
        default_controller=settings.DEFAULT_CONTROLLER,
        fixed_gamma_val=settings.FIXED_GAMMA,
    )
    return engine, video_map


def _to_recommended_items(result: RecommendationResult, video_map: Dict[int, Video]) -> List[RecommendedVideoItem]:
    items: List[RecommendedVideoItem] = []
    for rec in result.recommendations:
        v = video_map[rec.video_id]
        items.append(
            RecommendedVideoItem(
                rank=rec.rank,
                video=VideoResponse.model_validate(v),
                cf_score=rec.cf_score,
                popularity_score=rec.popularity_score,
                relevance_score=rec.relevance_score,
                category_penalty=rec.category_penalty,
                gamma=rec.gamma,
                final_score=rec.final_score,
                reason=rec.reason,
            )
        )
    return items


def _to_signal_schema(signals) -> UserSignalSchema:
    return UserSignalSchema(
        q_value=signals.q_value,
        h_value=signals.h_value,
        window_size=signals.window_size,
        effective_history_count=signals.effective_history_count,
        recent_skip_severities=signals.recent_skip_severities,
        recent_categories=signals.recent_categories,
        is_cold_start=signals.is_cold_start,
    )


def _to_controller_schema(ctrl) -> ControllerSchema:
    return ControllerSchema(
        controller_type=ctrl.controller_type,
        q_value=ctrl.q_value,
        h_value=ctrl.h_value,
        g_value=ctrl.g_value,
        gamma=ctrl.gamma,
        formula=ctrl.formula,
        explanation=ctrl.explanation,
    )


def generate_and_log_recommendations(
    db: Session,
    user_id: int,
    controller_type: str | None = None,
    fixed_gamma_val: float | None = None,
    persist_logs: bool = True,
) -> RecommendationBatchResponse:
    engine, video_map = build_live_engine(db)
    history = get_user_consumption_events(db, user_id)
    result = engine.recommend(
        history=history,
        controller_type=controller_type,
        fixed_gamma_val=fixed_gamma_val,
        exclude_watched=True,
    )

    batch_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)

    if persist_logs:
        for rec in result.recommendations:
            log = RecommendationLog(
                batch_id=batch_id,
                user_id=user_id,
                video_id=rec.video_id,
                category_id=rec.category_id,
                cf_score=rec.cf_score,
                popularity_score=rec.popularity_score,
                relevance_score=rec.relevance_score,
                category_penalty=rec.category_penalty,
                q_value=result.signals.q_value,
                h_value=result.signals.h_value,
                gamma=rec.gamma,
                final_score=rec.final_score,
                rank=rec.rank,
                controller_type=result.controller.controller_type,
                algorithm_version=settings.ALGORITHM_VERSION,
                timestamp=now,
            )
            db.add(log)
        db.commit()

    return RecommendationBatchResponse(
        batch_id=batch_id,
        algorithm_version=settings.ALGORITHM_VERSION,
        controller=_to_controller_schema(result.controller),
        signals=_to_signal_schema(result.signals),
        candidate_pool_size=result.candidate_pool_size,
        intra_list_diversity=result.intra_list_diversity,
        unique_categories=result.unique_categories,
        generated_at=now,
        items=_to_recommended_items(result, video_map),
    )


def generate_controlled_comparison(
    db: Session,
    user_id: int,
    fixed_gamma_val: float | None = None,
) -> ComparisonResponse:
    engine, video_map = build_live_engine(db)
    history = get_user_consumption_events(db, user_id)
    comp = engine.compare_methods(history=history, fixed_gamma_val=fixed_gamma_val, exclude_watched=True)

    labels = {
        "relevance_only": "Relevance-Only Baseline (gamma = 0.0)",
        "fixed_gamma": f"Fixed-Gamma Baseline (gamma = {fixed_gamma_val or settings.FIXED_GAMMA:.2f})",
        "multiplicative": "Multiplicative Adaptive Controller (g_old = sigmoid(2QH - 1))",
        "additive": "Additive Adaptive Controller (g_add = sigmoid(Q + H - 1))",
    }

    methods: List[ComparisonMethodResult] = []
    first_res = next(iter(comp.values()))
    for key in ("relevance_only", "fixed_gamma", "multiplicative", "additive"):
        res = comp[key]
        methods.append(
            ComparisonMethodResult(
                method_key=key,
                label=labels[key],
                controller=_to_controller_schema(res.controller),
                intra_list_diversity=res.intra_list_diversity,
                unique_categories=res.unique_categories,
                items=_to_recommended_items(res, video_map),
            )
        )

    return ComparisonResponse(
        candidate_pool_size=first_res.candidate_pool_size,
        default_controller=settings.DEFAULT_CONTROLLER,
        signals=_to_signal_schema(first_res.signals),
        methods=methods,
    )
