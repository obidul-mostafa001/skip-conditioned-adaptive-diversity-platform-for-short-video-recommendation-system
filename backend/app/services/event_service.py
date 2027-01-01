"""
Real-time interaction ingestion service with idempotency and documented skip detection.
"""

from collections import Counter
from typing import Dict, List, Tuple
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.services.aggregates import add, lock
from sqlalchemy.exc import IntegrityError

from app.config import get_settings
from app.models.interaction import Interaction
from app.models.video import Video
from app.recommendation.user_signals import (
    CONSUMPTION_EVENT_TYPES,
    ConsumptionEvent,
    compute_skip_severity,
    compute_user_signals,
    compute_watch_ratio,
    detect_skip_event,
)
from app.schemas.interaction import InteractionCreateRequest

settings = get_settings()


def record_interaction(
    db: Session,
    user_id: int,
    payload: InteractionCreateRequest,
) -> Tuple[Interaction, bool]:
    """
    Persist an interaction event.
    - Enforces idempotency via `client_event_id` to prevent duplicate clicks.
    - Applies the consistent documented skip-detection rule when `event_type == 'next'`
      or `explicit_skip=True`.
    - Returns `(interaction, deduplicated)`.
    """
    if payload.client_event_id:
        existing = (
            db.query(Interaction)
            .filter(Interaction.client_event_id == payload.client_event_id)
            .first()
        )
        if existing is not None:
            if existing.user_id != user_id or existing.video_id != payload.video_id:
                raise HTTPException(409, "Event identifier already used")
            return existing, True

    video = db.query(Video).filter(Video.id == payload.video_id).first()
    if video is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")

    duration_ms = video.duration_ms
    if duration_ms <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="duration_ms must be > 0")

    playing_time_ms = max(0, int(payload.playing_time_ms)) if payload.playback_started else 0
    watch_ratio = compute_watch_ratio(playing_time_ms, duration_ms)
    skip_severity = compute_skip_severity(playing_time_ms, duration_ms)

    resolved_event_type = payload.event_type
    if payload.event_type in ("skipped", "next"):
        is_skip = detect_skip_event(
            playing_time_ms=playing_time_ms,
            duration_ms=duration_ms,
            explicit_skip_clicked=(payload.explicit_skip or payload.event_type == "skipped"),
            playback_started=payload.playback_started,
            skip_threshold=settings.SKIP_WATCH_RATIO_THRESHOLD,
        )
        if is_skip:
            resolved_event_type = "skipped"
        elif watch_ratio >= 0.90:
            resolved_event_type = "completed"
        else:
            resolved_event_type = "next"

    interaction = Interaction(
        user_id=user_id,
        video_id=video.id,
        category_id=video.category_id,
        event_type=resolved_event_type,
        playing_time_ms=playing_time_ms,
        duration_ms=duration_ms,
        watch_ratio=watch_ratio,
        skip_severity=skip_severity,
        client_event_id=payload.client_event_id,
    )
    try:
        db.add(interaction)

        # Update live demo video popularity only on actual consumption events
        if resolved_event_type in CONSUMPTION_EVENT_TYPES and playing_time_ms > 0:
            lock(db)
            add(db,interaction)
            db.query(Video).filter(Video.id==video.id).update({Video.popularity_count:Video.popularity_count+1})

        db.commit()
    except IntegrityError:
        db.rollback()
        if payload.client_event_id:
            prior = db.query(Interaction).filter_by(client_event_id=payload.client_event_id,
                user_id=user_id,video_id=payload.video_id).first()
            if prior:
                return prior, True
        raise HTTPException(409,"Interaction conflict")
    db.refresh(interaction)
    return interaction, False


def get_user_consumption_events(db: Session, user_id: int) -> List[ConsumptionEvent]:
    """Fetch chronologically ordered consumption events for user_id."""
    rows = (
        db.query(Interaction)
        .filter(
            Interaction.user_id == user_id,
            Interaction.event_type.in_(list(CONSUMPTION_EVENT_TYPES)),
        )
        .order_by(Interaction.timestamp.asc(), Interaction.id.asc())
        .all()
    )
    return [
        ConsumptionEvent(
            video_id=r.video_id,
            category_id=r.category_id,
            playing_time_ms=r.playing_time_ms,
            duration_ms=r.duration_ms,
            event_type=r.event_type,
            timestamp=r.timestamp,
        )
        for r in rows
    ]


def get_user_behavior_summary(db: Session, user_id: int) -> Dict:
    rows = (
        db.query(Interaction, Video)
        .join(Video, Interaction.video_id == Video.id)
        .filter(Interaction.user_id == user_id)
        .order_by(Interaction.timestamp.asc(), Interaction.id.asc())
        .all()
    )

    consumption_rows = [(i, v) for (i, v) in rows if i.event_type in CONSUMPTION_EVENT_TYPES and i.playing_time_ms > 0]
    total_consumption = len(consumption_rows)
    total_skips = sum(1 for (i, _) in consumption_rows if i.event_type == "skipped")
    total_completions = sum(1 for (i, _) in consumption_rows if i.event_type == "completed")
    total_likes = sum(1 for (i, _) in rows if i.event_type == "liked")

    avg_watch_ratio = (
        sum(i.watch_ratio for (i, _) in consumption_rows) / total_consumption
        if total_consumption > 0
        else 0.0
    )
    avg_watch_duration = (
        sum(i.playing_time_ms for (i, _) in consumption_rows) / total_consumption
        if total_consumption > 0
        else 0.0
    )

    events = [
        ConsumptionEvent(
            video_id=i.video_id,
            category_id=i.category_id,
            playing_time_ms=i.playing_time_ms,
            duration_ms=i.duration_ms,
            event_type=i.event_type,
            timestamp=i.timestamp,
        )
        for (i, _) in consumption_rows
    ]
    signals = compute_user_signals(events, window_size=settings.WINDOW_SIZE)

    cat_counter = Counter((v.category_id, v.category_name) for (_, v) in consumption_rows)
    category_distribution = [
        {"category_id": cid, "category_name": cname, "count": cnt}
        for (cid, cname), cnt in cat_counter.most_common()
    ]

    recent_interactions = [
        {
            "id": i.id,
            "video_id": i.video_id,
            "video_title": v.title,
            "category_id": v.category_id,
            "category_name": v.category_name,
            "event_type": i.event_type,
            "playing_time_ms": i.playing_time_ms,
            "duration_ms": i.duration_ms,
            "watch_ratio": round(i.watch_ratio, 4),
            "skip_severity": round(i.skip_severity, 4),
            "timestamp": i.timestamp.isoformat(),
        }
        for (i, v) in consumption_rows[-15:][::-1]
    ]

    return {
        "data_source_label": "live_application_statistics",
        "total_consumption_events": total_consumption,
        "total_skips": total_skips,
        "total_completions": total_completions,
        "total_likes": total_likes,
        "skip_rate": (total_skips / total_consumption) if total_consumption > 0 else 0.0,
        "average_watch_ratio": avg_watch_ratio,
        "average_watch_duration_ms": avg_watch_duration,
        "signals": signals,
        "category_distribution": category_distribution,
        "recent_interactions": recent_interactions,
    }
