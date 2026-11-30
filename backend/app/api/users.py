from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse
from app.services.event_service import get_user_behavior_summary

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/profile")
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    summary = get_user_behavior_summary(db, current_user.id)
    return {
        "user": UserResponse.model_validate(current_user),
        "summary": {
            "total_consumption_events": summary["total_consumption_events"],
            "total_skips": summary["total_skips"],
            "total_completions": summary["total_completions"],
            "total_likes": summary["total_likes"],
            "skip_rate": summary["skip_rate"],
            "average_watch_ratio": summary["average_watch_ratio"],
            "average_watch_duration_ms": summary["average_watch_duration_ms"],
            "q_value": summary["signals"].q_value,
            "h_value": summary["signals"].h_value,
        },
        "recent_interactions": summary["recent_interactions"],
    }
