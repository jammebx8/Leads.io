"""
Computes per-channel analytics from a list of recent video items
returned by the YouTube Data API (videos.list response items).
"""
from datetime import datetime, timezone
from statistics import pstdev, mean

from services.youtube_service import parse_iso_datetime, iso8601_duration_to_seconds


class ChannelMetrics:
    def __init__(self):
        self.average_views: float = 0
        self.average_likes: float = 0
        self.average_comments: float = 0
        self.average_video_length_seconds: float = 0
        self.upload_frequency_per_week: float = 0
        self.videos_per_month: float = 0
        self.consistency_score: float = 0
        self.last_upload: datetime | None = None

    def as_dict(self) -> dict:
        return {
            "average_views": round(self.average_views, 1),
            "average_likes": round(self.average_likes, 1),
            "average_comments": round(self.average_comments, 1),
            "average_video_length_seconds": round(self.average_video_length_seconds, 1),
            "upload_frequency_per_week": round(self.upload_frequency_per_week, 2),
            "videos_per_month": round(self.videos_per_month, 2),
            "consistency_score": round(self.consistency_score, 1),
            "last_upload": self.last_upload,
        }


def analyze_videos(videos: list[dict]) -> ChannelMetrics:
    metrics = ChannelMetrics()
    if not videos:
        return metrics

    views, likes, comments, durations, publish_dates = [], [], [], [], []

    for v in videos:
        stats = v.get("statistics", {})
        snippet = v.get("snippet", {})
        content = v.get("contentDetails", {})

        views.append(int(stats.get("viewCount", 0)))
        likes.append(int(stats.get("likeCount", 0)))
        comments.append(int(stats.get("commentCount", 0)))
        durations.append(iso8601_duration_to_seconds(content.get("duration", "PT0S")))

        published_at = parse_iso_datetime(snippet.get("publishedAt"))
        if published_at:
            publish_dates.append(published_at)

    metrics.average_views = mean(views) if views else 0
    metrics.average_likes = mean(likes) if likes else 0
    metrics.average_comments = mean(comments) if comments else 0
    metrics.average_video_length_seconds = mean(durations) if durations else 0

    if publish_dates:
        publish_dates.sort(reverse=True)
        metrics.last_upload = publish_dates[0]

        span_days = (publish_dates[0] - publish_dates[-1]).days or 1
        upload_count = len(publish_dates)

        metrics.upload_frequency_per_week = (upload_count / span_days) * 7
        metrics.videos_per_month = (upload_count / span_days) * 30

        # Consistency: lower variance in gaps between uploads = higher score.
        gaps = [
            (publish_dates[i] - publish_dates[i + 1]).total_seconds() / 86400
            for i in range(len(publish_dates) - 1)
        ]
        if gaps:
            avg_gap = mean(gaps)
            variance = pstdev(gaps) if len(gaps) > 1 else 0
            # Normalize: tight, regular gaps -> near 100. Wild gaps -> near 0.
            if avg_gap > 0:
                irregularity = min(variance / avg_gap, 3) / 3  # 0 (regular) - 1 (chaotic)
                metrics.consistency_score = max(0.0, (1 - irregularity) * 100)
            else:
                metrics.consistency_score = 100.0
        else:
            metrics.consistency_score = 100.0

    return metrics


def days_since(dt: datetime | None) -> int | None:
    if not dt:
        return None
    now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return (now - dt).days
