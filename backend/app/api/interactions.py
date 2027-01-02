from typing import List
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user
from app.database import get_db
from app.models.interaction import Interaction
from app.models.user import User
from app.models.video import Video
from app.schemas.interaction import InteractionCreateRequest, InteractionResponse
from app.services.event_service import record_interaction

router = APIRouter(prefix="/api/interactions", tags=["Interactions"])


@router.post("", response_model=InteractionResponse, status_code=status.HTTP_201_CREATED)
def create_interaction(
    payload: InteractionCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    from app.config import get_settings
    from app.api.library import Library
    from fastapi import HTTPException
    if get_settings().REQUIRE_CONSENT or get_settings().PRODUCTION:
        prefs=db.get(Library,current_user.id)
        if not prefs or not prefs.data.get("consent"):
            raise HTTPException(403,"Playback consent required")
        if not payload.client_event_id:
            raise HTTPException(422,"Event ID required")
    interaction, deduplicated = record_interaction(db, current_user.id, payload)
    video = db.query(Video).filter(Video.id == interaction.video_id).first()
    return InteractionResponse(
        id=interaction.id,
        user_id=interaction.user_id,
        video_id=interaction.video_id,
        category_id=interaction.category_id,
        event_type=interaction.event_type,
        playing_time_ms=interaction.playing_time_ms,
        duration_ms=interaction.duration_ms,
        watch_ratio=interaction.watch_ratio,
        skip_severity=interaction.skip_severity,
        timestamp=interaction.timestamp,
        deduplicated=deduplicated,
        video_title=video.title if video else None,
        category_name=video.category_name if video else None,
    )


@router.get("/history", response_model=List[InteractionResponse])
def interaction_history(
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Interaction, Video)
        .join(Video, Interaction.video_id == Video.id)
        .filter(Interaction.user_id == current_user.id)
        .order_by(Interaction.timestamp.desc(), Interaction.id.desc())
        .limit(limit)
        .all()
    )
    return [
        InteractionResponse(
            id=i.id,
            user_id=i.user_id,
            video_id=i.video_id,
            category_id=i.category_id,
            event_type=i.event_type,
            playing_time_ms=i.playing_time_ms,
            duration_ms=i.duration_ms,
            watch_ratio=i.watch_ratio,
            skip_severity=i.skip_severity,
            timestamp=i.timestamp,
            deduplicated=False,
            video_title=v.title,
            category_name=v.category_name,
        )
        for (i, v) in rows
    ]
