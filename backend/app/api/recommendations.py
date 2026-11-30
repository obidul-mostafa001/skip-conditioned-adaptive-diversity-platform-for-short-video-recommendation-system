from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.recommendation import ControllerMode, NextRecommendationRequest, RecommendationBatchResponse
from app.services.recommendation_service import generate_and_log_recommendations

router = APIRouter(prefix="/api/recommendations", tags=["Recommendations"])


@router.get("", response_model=RecommendationBatchResponse)
def get_recommendations(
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
        persist_logs=True,
    )


@router.post("/next", response_model=RecommendationBatchResponse)
def next_recommendations(
    payload: NextRecommendationRequest = NextRecommendationRequest(),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return generate_and_log_recommendations(
        db=db,
        user_id=current_user.id,
        controller_type=payload.controller_type,
        fixed_gamma_val=payload.fixed_gamma,
        persist_logs=True,
    )
