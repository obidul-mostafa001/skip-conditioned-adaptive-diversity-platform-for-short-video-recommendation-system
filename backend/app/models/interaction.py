from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Index, Integer, String
from sqlalchemy.orm import relationship
from app.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    video_id = Column(Integer, ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(Integer, nullable=False, index=True)
    event_type = Column(String(32), nullable=False, index=True)
    # Valid event types: impression, started, skipped, completed, liked, next
    playing_time_ms = Column(Integer, nullable=False, default=0)
    duration_ms = Column(Integer, nullable=False)
    watch_ratio = Column(Float, nullable=False, default=0.0)
    skip_severity = Column(Float, nullable=False, default=0.0)
    client_event_id = Column(String(128), unique=True, nullable=True, index=True)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    user = relationship("User", back_populates="interactions")
    video = relationship("Video", back_populates="interactions")

    __table_args__ = (
        Index("ix_interactions_user_timestamp", "user_id", "timestamp"),
    )


class RecommendationLog(Base):
    __tablename__ = "recommendation_logs"

    id = Column(Integer, primary_key=True, index=True)
    batch_id = Column(String(64), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    video_id = Column(Integer, ForeignKey("videos.id", ondelete="CASCADE"), nullable=False, index=True)
    category_id = Column(Integer, nullable=False)
    cf_score = Column(Float, nullable=False)
    popularity_score = Column(Float, nullable=False)
    relevance_score = Column(Float, nullable=False)
    category_penalty = Column(Float, nullable=False)
    q_value = Column(Float, nullable=False)
    h_value = Column(Float, nullable=False)
    gamma = Column(Float, nullable=False)
    final_score = Column(Float, nullable=False)
    rank = Column(Integer, nullable=False)
    controller_type = Column(String(32), nullable=False)
    algorithm_version = Column(String(64), nullable=False)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    user = relationship("User", back_populates="recommendation_logs")
    video = relationship("Video", back_populates="recommendation_logs")

    __table_args__ = (
        Index("ix_reclogs_user_timestamp", "user_id", "timestamp"),
    )


class InteractionFeedback(Base):
    """Trusted ingestion only. Missing flags must never be inferred from duration."""
    __tablename__ = "interaction_feedback"
    interaction_id = Column(Integer, ForeignKey("interactions.id", ondelete="CASCADE"), primary_key=True)
    effective_view_flag = Column(Boolean, nullable=False)
    long_view_flag = Column(Boolean, nullable=False)
