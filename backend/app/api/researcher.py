from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.recommendation import (
    ComparisonResponse,
    ControllerMode,
    ControllerSchema,
    RecommendationBatchResponse,
    UserBehaviorSummary,
    UserSignalSchema,
)
from app.services.event_service import get_user_behavior_summary
from app.services.recommendation_service import (
    generate_and_log_recommendations,
    generate_controlled_comparison,
    load_validation_summary,
)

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
    return generate_and_log_recommendations(db, current_user.id, controller_type, fixed_gamma, False)["controller"]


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


@router.get("/validation-summary")
def researcher_validation_summary():
    """Published development-validation aggregates only."""
    return load_validation_summary()
