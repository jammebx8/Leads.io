"""
Computes a 0-100 "Opportunity Score" for a lead, indicating how promising
this channel is as an outreach target for a freelance video editor.

Scoring factors (weighted):
  - Upload consistency        25%
  - Subscriber count (growth-stage sweet spot, not just "biggest")  20%
  - Average views relative to subscribers (engagement)              20%
  - Recency of last upload (still active)                           15%
  - Upload frequency (has real, ongoing editing needs)               10%
  - Public business contact availability (reachable)                 10%
"""
from datetime import datetime, timezone


def _clamp(value: float, lo: float = 0, hi: float = 100) -> float:
    return max(lo, min(hi, value))


def _subscriber_sweet_spot_score(subs: int) -> float:
    """
    Channels with 10k-500k subs are the classic sweet spot: big enough to
    afford an editor, small enough to still need one (not yet in-house).
    """
    if subs <= 0:
        return 0
    if 10_000 <= subs <= 500_000:
        return 100
    if subs < 10_000:
        return _clamp((subs / 10_000) * 100)
    # Above 500k, taper off (large channels often have in-house teams)
    overflow = subs - 500_000
    return _clamp(100 - (overflow / 50_000) * 5, lo=20)


def _engagement_score(avg_views: float, subs: int) -> float:
    if subs <= 0:
        return 0
    ratio = avg_views / subs
    # A view/subscriber ratio of ~0.1-0.3 is healthy for a mid-size channel
    return _clamp(ratio * 300)


def _recency_score(last_upload: datetime | None) -> float:
    if not last_upload:
        return 0
    now = datetime.now(timezone.utc)
    if last_upload.tzinfo is None:
        last_upload = last_upload.replace(tzinfo=timezone.utc)
    days = (now - last_upload).days
    if days <= 7:
        return 100
    if days <= 30:
        return 80
    if days <= 90:
        return 50
    if days <= 180:
        return 20
    return 0


def _frequency_score(uploads_per_week: float) -> float:
    # 1-7 uploads/week = actively producing content that needs editing
    return _clamp((uploads_per_week / 3) * 100)


def _contact_score(has_email: bool, has_any_social: bool) -> float:
    if has_email:
        return 100
    if has_any_social:
        return 50
    return 0


def compute_opportunity_score(
    *,
    subscriber_count: int,
    average_views: float,
    consistency_score: float,
    last_upload: datetime | None,
    upload_frequency_per_week: float,
    business_email: str | None,
    instagram: str | None,
    twitter: str | None,
    website: str | None,
) -> tuple[float, list[str]]:
    has_email = bool(business_email)
    has_social = any([instagram, twitter, website])

    sub_score = _subscriber_sweet_spot_score(subscriber_count)
    engagement = _engagement_score(average_views, subscriber_count)
    recency = _recency_score(last_upload)
    frequency = _frequency_score(upload_frequency_per_week)
    contact = _contact_score(has_email, has_social)

    weighted = (
        consistency_score * 0.25
        + sub_score * 0.20
        + engagement * 0.20
        + recency * 0.15
        + frequency * 0.10
        + contact * 0.10
    )
    final_score = round(_clamp(weighted), 1)

    reasons = []
    if consistency_score >= 70:
        reasons.append("Uploads consistently")
    if 10_000 <= subscriber_count <= 500_000:
        reasons.append("Growing audience in the ideal outreach range")
    if engagement >= 50:
        reasons.append("Strong view-to-subscriber engagement")
    if recency >= 80:
        reasons.append("Recently active")
    if frequency >= 60:
        reasons.append("Frequent uploads suggest ongoing editing needs")
    if has_email:
        reasons.append("Public business contact information available")
    elif has_social:
        reasons.append("Public social links available for outreach")

    if not reasons:
        reasons.append("Limited public signals available")

    return final_score, reasons
