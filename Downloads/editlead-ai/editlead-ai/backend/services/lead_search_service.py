"""
Orchestrates the full lead-generation pipeline:

  1. Search YouTube for channels matching the niche
  2. Pull channel details/statistics
  3. Filter by subscriber/country criteria
  4. Fetch latest videos + compute engagement/upload metrics
  5. Extract public contact info from the description
  6. Classify niche + compute opportunity score
  7. Persist as a Lead

Exposed as a generator so the API layer can stream progress events
(matches the "Search Progress" spec: searching -> analyzing -> ... -> completed).
"""
from typing import Iterator

from sqlalchemy.orm import Session

from database.lead_repository import LeadRepository
from models.schemas import SearchRequest
from services.youtube_service import YouTubeService, parse_iso_datetime
from services.channel_analyzer import analyze_videos
from services.contact_extractor import extract_from_description
from services.niche_classifier import classify_niche
from services.opportunity_scorer import compute_opportunity_score
from utils.config import settings
from utils.logger import get_logger

logger = get_logger(__name__)


def run_lead_search(db: Session, req: SearchRequest) -> Iterator[dict]:
    repo = LeadRepository(db)

    try:
        yt = YouTubeService()
    except RuntimeError as e:
        yield {"stage": "error", "message": str(e), "percent": 100, "leads_found": 0}
        return

    yield {"stage": "searching", "message": "Searching channels...", "percent": 5, "leads_found": 0}

    query_terms = req.niche
    if req.language:
        query_terms += f" {req.language}"

    search_pool = min(req.max_leads * 3, 150)  # over-fetch since many will be filtered out
    channel_ids = yt.search_channels(query_terms, max_results=search_pool)

    if not channel_ids:
        yield {"stage": "completed", "message": "No channels found for this niche.", "percent": 100, "leads_found": 0}
        return

    yield {
        "stage": "collecting",
        "message": f"Collecting statistics for {len(channel_ids)} channels...",
        "percent": 20,
        "leads_found": 0,
    }

    channel_details = yt.get_channels_details(channel_ids)

    leads_found = 0
    total = len(channel_details)

    for idx, channel in enumerate(channel_details):
        if leads_found >= req.max_leads:
            break

        snippet = channel.get("snippet", {})
        stats = channel.get("statistics", {})
        branding = channel.get("brandingSettings", {}).get("image", {})
        content_details = channel.get("contentDetails", {})

        subscriber_count = int(stats.get("subscriberCount", 0)) if not stats.get("hiddenSubscriberCount") else 0
        video_count = int(stats.get("videoCount", 0))
        total_views = int(stats.get("viewCount", 0))
        country = snippet.get("country")

        # --- Filter: subscriber range & country ---
        if subscriber_count < req.min_subscribers or subscriber_count > req.max_subscribers:
            continue
        if req.country and country and country.upper() != req.country.upper():
            continue

        percent = 20 + int((idx / max(total, 1)) * 60)
        yield {
            "stage": "analyzing",
            "message": f"Analyzing videos for {snippet.get('title', 'channel')}...",
            "percent": percent,
            "leads_found": leads_found,
        }

        # --- Fetch latest videos & compute metrics ---
        uploads_playlist = content_details.get("relatedPlaylists", {}).get("uploads")
        videos = yt.get_latest_videos(uploads_playlist, settings.youtube_max_videos_per_channel) if uploads_playlist else []
        metrics = analyze_videos(videos)

        if metrics.average_views < req.min_average_views:
            continue
        if metrics.upload_frequency_per_week < req.min_uploads_per_week:
            continue

        # --- Public contact info ---
        description = snippet.get("description", "")
        contact_info = extract_from_description(description)

        # --- Niche classification ---
        niche = classify_niche(snippet.get("title", ""), description, fallback=req.niche.title())

        # --- Opportunity score ---
        score, reasons = compute_opportunity_score(
            subscriber_count=subscriber_count,
            average_views=metrics.average_views,
            consistency_score=metrics.consistency_score,
            last_upload=metrics.last_upload,
            upload_frequency_per_week=metrics.upload_frequency_per_week,
            business_email=contact_info["business_email"],
            instagram=contact_info["instagram"],
            twitter=contact_info["twitter"],
            website=contact_info["website"],
        )

        lead_data = {
            "channel_name": snippet.get("title", "Unknown"),
            "channel_url": f"https://www.youtube.com/channel/{channel.get('id')}",
            "channel_id": channel.get("id"),
            "custom_url": snippet.get("customUrl"),
            "subscriber_count": subscriber_count,
            "video_count": video_count,
            "total_views": total_views,
            "description": description,
            "country": country,
            "channel_created_at": parse_iso_datetime(snippet.get("publishedAt")),
            "profile_image": snippet.get("thumbnails", {}).get("high", {}).get("url"),
            "banner_image": branding.get("bannerExternalUrl"),
            "niche": niche,
            "score": score,
            "score_reasons": reasons,
            **metrics.as_dict(),
            **contact_info,
        }

        lead = repo.upsert(lead_data)
        leads_found += 1

        yield {
            "stage": "analyzing",
            "message": f"Found lead: {lead.channel_name} (score {score})",
            "percent": percent,
            "leads_found": leads_found,
        }

    yield {"stage": "scoring", "message": "Generating scores...", "percent": 95, "leads_found": leads_found}
    yield {
        "stage": "completed",
        "message": f"Completed. {leads_found} leads found.",
        "percent": 100,
        "leads_found": leads_found,
    }
