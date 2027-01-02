from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class VideoResponse(BaseModel):
    portrait_url: Optional[str] = None
    id: int
    title: str
    source_url: Optional[str] = None
    media_credit: Optional[dict] = None
    subcategory: Optional[str] = None
    creator: str
    category_id: int
    category_name: str
    video_url: str
    thumbnail_url: str
    duration_ms: int
    kwai_proxy_photo_id: Optional[str] = None
    popularity_count: int
    is_demo_asset: bool
    created_at: datetime

    model_config = {"from_attributes": True}
