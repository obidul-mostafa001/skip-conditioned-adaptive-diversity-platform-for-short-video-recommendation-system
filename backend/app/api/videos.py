from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.video import Video
from app.models.catalog import Asset, Totals
from app.schemas.video import VideoResponse

router = APIRouter(prefix="/api/videos", tags=["Videos"])


@router.get("", response_model=List[VideoResponse])
def list_videos(
    category_id: Optional[int] = Query(None),
    search: Optional[str] = Query(None, max_length=120),
    subcategory: Optional[str] = Query(None),
    offset: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
):
    query = db.query(Video)
    if search:
        query = query.filter(Video.title.icontains(search.strip(), autoescape=True))
    if category_id is not None:
        query = query.filter(Video.category_id == category_id)
    if subcategory:
        query = query.join(Asset).filter(Asset.subcategory==subcategory)
    videos = query.order_by(Video.popularity_count.desc(), Video.id.asc()).offset(offset).limit(limit).all()
    return [VideoResponse.model_validate(v) for v in videos]


@router.get("/{video_id}", response_model=VideoResponse)
def get_video(video_id: int, db: Session = Depends(get_db)):
    video = db.query(Video).filter(Video.id == video_id).first()
    if video is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video not found")
    return VideoResponse.model_validate(video)


@router.get("/catalog/status")
def catalog_status(db:Session=Depends(get_db)):
    from collections import Counter
    rows=db.query(Video.category_name,Asset.subcategory).join(Asset).all()
    totals=db.query(Totals).all()
    return dict(assets=len(rows),categories=dict(Counter(c for c,s in rows)),
                subcategories=dict(Counter(s for c,s in rows)), observed_items=len(totals),
                missing_flags=sum(t.plays-t.labelled for t in totals))
