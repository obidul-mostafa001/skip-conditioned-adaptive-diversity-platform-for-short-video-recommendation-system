"""Separate account preferences. No writes to research signals."""
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Column, Integer, ForeignKey, JSON
from sqlalchemy.orm import Session
from sqlalchemy.orm.exc import StaleDataError
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel
from app.core.security import get_current_user
from app.database import get_db, Base
from app.models.video import Video
from app.media_info import CATEGORIES

router = APIRouter(prefix="/api/library")

class Library(Base):
    __tablename__="viewer_library"
    user_id=Column(Integer, ForeignKey("users.id"), primary_key=True)
    version=Column(Integer, nullable=False)
    data=Column(JSON, nullable=False)
    __mapper_args__={"version_id_col":version}

class Change(BaseModel):
    action: Literal["like","dislike","save","follow","topics","consent"]
    video_id: int | None=None
    topics: list[str]=[]
    enabled: bool=True

def empty():
    return dict(like=[],dislike=[],save=[],follow=[],topics=[],ready=False)

@router.get("")
def library(user=Depends(get_current_user), db: Session=Depends(get_db)):
    obj=db.get(Library,user.id)
    return obj.data if obj else empty()

@router.post("")
def change(m:Change,user=Depends(get_current_user),db:Session=Depends(get_db)):
    obj=db.get(Library,user.id)
    data=dict(obj.data) if obj else empty()
    if m.action=="consent":
        from datetime import datetime,timezone
        data.update(consent=m.enabled,changed_at=datetime.now(timezone.utc).isoformat(),notice_version=1)
    elif m.action=="topics":
        if not set(m.topics)<=set(CATEGORIES):
            raise HTTPException(422,"Unknown topic")
        data.update(topics=list(dict.fromkeys(m.topics)),ready=True)
    else:
        video=db.get(Video,m.video_id) if m.video_id else None
        if not video:
            raise HTTPException(404,"Unknown video")
        value=video.creator if m.action=="follow" else video.id
        data[m.action]=([value] if m.enabled else [])+[x for x in data[m.action] if x!=value]
        if m.enabled and m.action in ("like","dislike"):
            other="like" if m.action=="dislike" else "dislike"
            data[other]=[x for x in data[other] if x!=value]
    if not obj:
        obj=Library(user_id=user.id)
        db.add(obj)
    obj.data=data
    try:
        db.commit()
    except (StaleDataError,IntegrityError):
        db.rollback()
        raise HTTPException(409,"Library changed. Refresh to sync.")
    return data
