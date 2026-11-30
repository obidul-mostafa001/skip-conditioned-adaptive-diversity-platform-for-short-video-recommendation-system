from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.config import get_settings
from app.core.security import get_current_user
from app.database import get_db
from app.models.user import User
from app.recommendation.adaptive_controller import AdaptiveDiversityController
from app.schemas.recommendation import (
    ComparisonResponse,
    ControllerMode,
    ControllerSchema,
    RecommendationBatchResponse,
    UserBehaviorSummary,
    UserSignalSchema,
)
from app.services.event_service import get_user_behavior_summary, get_user_consumption_events
from app.services.recommendation_service import (
    generate_and_log_recommendations,
    generate_controlled_comparison,
    load_offline_metrics,
)
from app.recommendation.user_signals import compute_user_signals

settings = get_settings()
router = APIRouter(prefix="/api/researcher", tags=["Researcher Dashboard"])


@router.get("/user-signals", response_model=UserBehaviorSummary)
def researcher_user_signals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    summary = get_user_behavior_summary(db, current_user.id)
    sig = summary["signals"]
    return UserBehaviorSummary(
        total_consumption_events=summary["total_consumption_events"],
        total_skips=summary["total_skips"],
        total_completions=summary["total_completions"],
        total_likes=summary["total_likes"],
        skip_rate=summary["skip_rate"],
        average_watch_ratio=summary["average_watch_ratio"],
        average_watch_duration_ms=summary["average_watch_duration_ms"],
        signals=UserSignalSchema(
            q_value=sig.q_value,
            h_value=sig.h_value,
            window_size=sig.window_size,
            effective_history_count=sig.effective_history_count,
            recent_skip_severities=sig.recent_skip_severities,
            recent_categories=sig.recent_categories,
            is_cold_start=sig.is_cold_start,
        ),
        category_distribution=summary["category_distribution"],
        recent_interactions=summary["recent_interactions"],
    )


@router.get("/controller", response_model=ControllerSchema)
def researcher_controller(
    controller_type: Optional[ControllerMode] = Query(None),
    fixed_gamma: Optional[float] = Query(None, ge=0.0, le=1.0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    history = get_user_consumption_events(db, current_user.id)
    signals = compute_user_signals(history, window_size=settings.WINDOW_SIZE)
    ctrl = AdaptiveDiversityController().compute(
        q_val=signals.q_value,
        h_val=signals.h_value,
        controller_type=controller_type or settings.DEFAULT_CONTROLLER,
        fixed_gamma_val=fixed_gamma if fixed_gamma is not None else settings.FIXED_GAMMA,
    )
    return ControllerSchema(
        controller_type=ctrl.controller_type,
        q_value=ctrl.q_value,
        h_value=ctrl.h_value,
        g_value=ctrl.g_value,
        gamma=ctrl.gamma,
        formula=ctrl.formula,
        explanation=ctrl.explanation,
    )


@router.get("/explanations", response_model=RecommendationBatchResponse)
def researcher_explanations(
    controller_type: Optional[ControllerMode] = Query(None),
    fixed_gamma: Optional[float] = Query(None, ge=0.0, le=1.0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return generate_and_log_recommendations(
        db=db,
        user_id=current_user.id,
        controller_type=controller_type,
        fixed_gamma_val=fixed_gamma,
        persist_logs=False,
    )


@router.get("/comparison", response_model=ComparisonResponse)
def researcher_comparison(
    fixed_gamma: Optional[float] = Query(None, ge=0.0, le=1.0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return generate_controlled_comparison(
        db=db,
        user_id=current_user.id,
        fixed_gamma_val=fixed_gamma,
    )


@router.get("/offline-metrics")
def researcher_offline_metrics():
    """Public read-only verified offline experimental results imported from Kwai26 notebook."""
    return load_offline_metrics()
