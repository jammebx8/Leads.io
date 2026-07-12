import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, String, Integer, Float, DateTime, Text

from database.db import Base


def gen_id() -> str:
    return str(uuid.uuid4())


class Lead(Base):
    __tablename__ = "leads"

    id = Column(String, primary_key=True, default=gen_id)

    channel_name = Column(String, nullable=False)
    channel_url = Column(String, nullable=False)
    channel_id = Column(String, nullable=False, index=True)
    custom_url = Column(String, nullable=True)

    subscriber_count = Column(Integer, default=0)
    video_count = Column(Integer, default=0)
    total_views = Column(Integer, default=0)

    description = Column(Text, nullable=True)
    country = Column(String, nullable=True)
    channel_created_at = Column(DateTime, nullable=True)

    profile_image = Column(String, nullable=True)
    banner_image = Column(String, nullable=True)

    # Analysis
    average_views = Column(Float, default=0)
    average_likes = Column(Float, default=0)
    average_comments = Column(Float, default=0)
    average_video_length_seconds = Column(Float, default=0)
    upload_frequency_per_week = Column(Float, default=0)
    videos_per_month = Column(Float, default=0)
    consistency_score = Column(Float, default=0)
    last_upload = Column(DateTime, nullable=True)

    # Niche / scoring
    niche = Column(String, nullable=True)
    score = Column(Float, default=0)
    score_reasons = Column(Text, nullable=True)  # JSON-encoded list of strings

    # Public contact info
    business_email = Column(String, nullable=True)
    instagram = Column(String, nullable=True)
    twitter = Column(String, nullable=True)
    linkedin = Column(String, nullable=True)
    website = Column(String, nullable=True)
    discord = Column(String, nullable=True)
    tiktok = Column(String, nullable=True)

    bookmarked = Column(Integer, default=0)  # 0/1 boolean flag (SQLite-friendly)

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
