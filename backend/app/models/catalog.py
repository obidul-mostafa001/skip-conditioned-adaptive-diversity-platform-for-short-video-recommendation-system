from sqlalchemy import Column, ForeignKey, Integer, String, Index
from app.database import Base

class Asset(Base):
    __tablename__ = "catalog_assets"
    video_id = Column(Integer, ForeignKey("videos.id"), primary_key=True)
    source = Column(String(500), nullable=False, unique=True)
    rights = Column(String(500), nullable=False)
    digest = Column(String(64), nullable=False, unique=True)
    fingerprint = Column(String(128), nullable=False, unique=True)
    subcategory = Column(String(80), nullable=False, index=True)

class Totals(Base):
    __tablename__ = "live_totals"
    item = Column(Integer, primary_key=True)
    plays = Column(Integer, nullable=False, default=0)
    viewers = Column(Integer, nullable=False, default=0)
    labelled = Column(Integer, nullable=False, default=0)
    engagement = Column(Integer, nullable=False, default=0)

class Seen(Base):
    __tablename__ = "live_seen"
    viewer = Column(Integer, primary_key=True)
    item = Column(Integer, primary_key=True)

class Pair(Base):
    __tablename__ = "live_pairs"
    left_id = Column(Integer, primary_key=True)
    right_id = Column(Integer, primary_key=True)
    common = Column(Integer, nullable=False)

class Revision(Base):
    __tablename__ = "live_revision"
    id = Column(Integer, primary_key=True)
    value = Column(Integer, nullable=False)

class Provenance(Base):
    __tablename__ = "live_feedback_sources"
    interaction_id = Column(Integer, ForeignKey("interaction_feedback.interaction_id"), primary_key=True)
    provider = Column(String(120), nullable=False)
    receipt = Column(String(160), nullable=False, unique=True)
