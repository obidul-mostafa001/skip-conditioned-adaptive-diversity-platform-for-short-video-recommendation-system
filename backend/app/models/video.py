from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Integer, String
from sqlalchemy.orm import relationship
from app.database import Base


class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    creator = Column(String(120), nullable=False)
    category_id = Column(Integer, index=True, nullable=False)
    category_name = Column(String(80), nullable=False)
    video_url = Column(String(500), nullable=False)
    thumbnail_url = Column(String(500), nullable=False)
    duration_ms = Column(Integer, nullable=False)
    # Optional transparent linkage to a Kwai26 category/proxy item for research demo
    kwai_proxy_photo_id = Column(String(64), nullable=True, index=True)
    popularity_count = Column(Integer, default=1, nullable=False, index=True)
    is_demo_asset = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    asset = relationship("Asset", uselist=False, lazy="joined")

    @property
    def subcategory(self):
        return self.asset.subcategory if self.asset else None

    @property
    def source_url(self):
        return self.asset.source if self.asset else None

    @property
    def media_credit(self):
        from app.media_info import credits
        return credits().get(self.asset.digest) if self.asset else None

    interactions = relationship("Interaction", back_populates="video")
    recommendation_logs = relationship("RecommendationLog", back_populates="video")

    @property
    def portrait_url(self):
        from app.media_info import portrait
        variant=portrait().get(self.asset.digest) if self.asset else None
        if variant:
            return self.video_url.rsplit("/",1)[0]+"/portrait/"+variant["hash"]+".mp4"
