from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


EventType = Literal["impression", "started", "skipped", "completed", "liked", "next"]


class InteractionCreateRequest(BaseModel):
    video_id: int = Field(..., gt=0)
    event_type: EventType
    playing_time_ms: int = Field(0, ge=0)
    duration_ms: Optional[int] = Field(None, gt=0)
    playback_started: bool = True
    explicit_skip: bool = False
    client_event_id: Optional[str] = Field(None, max_length=128)


class InteractionResponse(BaseModel):
    id: int
    user_id: int
    video_id: int
    category_id: int
    event_type: str
    playing_time_ms: int
    duration_ms: int
    watch_ratio: float
    skip_severity: float
    timestamp: datetime
    deduplicated: bool = False
    video_title: Optional[str] = None
    category_name: Optional[str] = None

    model_config = {"from_attributes": True}
