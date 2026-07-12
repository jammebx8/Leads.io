from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    niche: str = Field(..., description="e.g. Finance, Gaming, Fitness")
    min_subscribers: int = 0
    max_subscribers: int = 10_000_000
    min_average_views: int = 0
    min_uploads_per_week: float = 0
    country: Optional[str] = None
    language: Optional[str] = None
    max_leads: int = Field(default=25, le=200)


class LeadOut(BaseModel):
    id: str
    channel_name: str
    channel_url: str
    channel_id: str
    custom_url: Optional[str] = None
    subscriber_count: int
    video_count: int
    total_views: int
    description: Optional[str] = None
    country: Optional[str] = None
    channel_created_at: Optional[datetime] = None
    profile_image: Optional[str] = None
    banner_image: Optional[str] = None

    average_views: float
    average_likes: float
    average_comments: float
    average_video_length_seconds: float
    upload_frequency_per_week: float
    videos_per_month: float
    consistency_score: float
    last_upload: Optional[datetime] = None

    niche: Optional[str] = None
    score: float
    score_reasons: Optional[List[str]] = None

    business_email: Optional[str] = None
    instagram: Optional[str] = None
    twitter: Optional[str] = None
    linkedin: Optional[str] = None
    website: Optional[str] = None
    discord: Optional[str] = None
    tiktok: Optional[str] = None

    bookmarked: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


class ProgressEvent(BaseModel):
    stage: str
    message: str
    percent: int
    leads_found: int = 0
