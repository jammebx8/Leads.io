"""
Thin wrapper around the official YouTube Data API v3.

Only uses public, official endpoints (search, channels, videos, playlistItems).
No scraping of private data, no auth bypass, no CAPTCHA circumvention.
"""
from datetime import datetime, timezone
from typing import Optional

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from utils.config import settings
from utils.logger import get_logger

logger = get_logger(__name__)


class YouTubeService:
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or settings.youtube_api_key
        if not key:
            raise RuntimeError(
                "YOUTUBE_API_KEY is not set. Add it to your .env file. "
                "Get one at https://console.cloud.google.com/apis/credentials"
            )
        self.youtube = build("youtube", "v3", developerKey=key)

    # ---------------------------------------------------------------
    # Discovery: search for channels matching a niche/keyword
    # ---------------------------------------------------------------
    def search_channels(self, query: str, max_results: int = 25) -> list[str]:
        """Returns a list of channel IDs matching the search query."""
        channel_ids: set[str] = set()
        next_page_token = None

        while len(channel_ids) < max_results:
            try:
                request = self.youtube.search().list(
                    part="snippet",
                    q=query,
                    type="channel",
                    maxResults=min(50, max_results - len(channel_ids)),
                    pageToken=next_page_token,
                )
                response = request.execute()
            except HttpError as e:
                logger.error(f"YouTube search error: {e}")
                break

            for item in response.get("items", []):
                cid = item.get("snippet", {}).get("channelId") or item.get("id", {}).get("channelId")
                if cid:
                    channel_ids.add(cid)

            next_page_token = response.get("nextPageToken")
            if not next_page_token:
                break

        return list(channel_ids)[:max_results]

    # ---------------------------------------------------------------
    # Channel details (stats, snippet, branding)
    # ---------------------------------------------------------------
    def get_channels_details(self, channel_ids: list[str]) -> list[dict]:
        """Batch-fetch channel details, 50 IDs per request (API limit)."""
        results = []
        for i in range(0, len(channel_ids), 50):
            batch = channel_ids[i:i + 50]
            try:
                response = self.youtube.channels().list(
                    part="snippet,statistics,brandingSettings,contentDetails",
                    id=",".join(batch),
                ).execute()
            except HttpError as e:
                logger.error(f"YouTube channels.list error: {e}")
                continue

            for item in response.get("items", []):
                results.append(item)
        return results

    # ---------------------------------------------------------------
    # Latest videos for a channel (via uploads playlist)
    # ---------------------------------------------------------------
    def get_latest_videos(self, uploads_playlist_id: str, max_results: int = 20) -> list[dict]:
        video_ids = []
        try:
            response = self.youtube.playlistItems().list(
                part="contentDetails",
                playlistId=uploads_playlist_id,
                maxResults=min(50, max_results),
            ).execute()
        except HttpError as e:
            logger.error(f"YouTube playlistItems error: {e}")
            return []

        for item in response.get("items", []):
            vid = item.get("contentDetails", {}).get("videoId")
            if vid:
                video_ids.append(vid)

        if not video_ids:
            return []

        try:
            video_response = self.youtube.videos().list(
                part="snippet,statistics,contentDetails",
                id=",".join(video_ids),
            ).execute()
        except HttpError as e:
            logger.error(f"YouTube videos.list error: {e}")
            return []

        return video_response.get("items", [])


def parse_iso_datetime(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def iso8601_duration_to_seconds(duration: str) -> int:
    """Parses e.g. 'PT4M13S' -> seconds. Minimal ISO 8601 duration parser."""
    import re
    match = re.match(
        r"P(?:(?P<days>\d+)D)?T?(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+)S)?",
        duration,
    )
    if not match:
        return 0
    parts = match.groupdict()
    days = int(parts["days"] or 0)
    hours = int(parts["hours"] or 0)
    minutes = int(parts["minutes"] or 0)
    seconds = int(parts["seconds"] or 0)
    return days * 86400 + hours * 3600 + minutes * 60 + seconds
