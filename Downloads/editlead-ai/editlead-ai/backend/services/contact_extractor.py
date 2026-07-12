"""
Extracts publicly visible contact links/handles from a YouTube channel's
"About" description text (the same text any visitor sees on the channel page).

This does NOT scrape private data, bypass login, or crawl beyond what the
official API already returns. Linked external websites are fetched only via
plain HTTP GET (no auth bypass) to look for a visible mailto: link or contact
email already published on that public page.
"""
import re
from typing import Optional

import requests
from bs4 import BeautifulSoup

from utils.logger import get_logger

logger = get_logger(__name__)

EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")

SOCIAL_PATTERNS = {
    "instagram": re.compile(r"(https?://)?(www\.)?instagram\.com/[A-Za-z0-9_.\-/]+", re.I),
    "twitter": re.compile(r"(https?://)?(www\.)?(twitter|x)\.com/[A-Za-z0-9_.\-/]+", re.I),
    "linkedin": re.compile(r"(https?://)?(www\.)?linkedin\.com/[A-Za-z0-9_.\-/]+", re.I),
    "discord": re.compile(r"(https?://)?(www\.)?discord\.(gg|com)/[A-Za-z0-9_.\-/]+", re.I),
    "tiktok": re.compile(r"(https?://)?(www\.)?tiktok\.com/@?[A-Za-z0-9_.\-/]+", re.I),
}

GENERIC_URL_RE = re.compile(r"https?://[^\s)\]]+", re.I)
KNOWN_SOCIAL_DOMAINS = ("instagram.com", "twitter.com", "x.com", "linkedin.com",
                         "discord.gg", "discord.com", "tiktok.com", "youtube.com", "youtu.be")


def extract_from_description(description: str) -> dict:
    """Pulls email + social links directly out of the public channel description."""
    result = {
        "business_email": None,
        "instagram": None,
        "twitter": None,
        "linkedin": None,
        "discord": None,
        "tiktok": None,
        "website": None,
    }
    if not description:
        return result

    email_match = EMAIL_RE.search(description)
    if email_match:
        result["business_email"] = email_match.group(0)

    for key, pattern in SOCIAL_PATTERNS.items():
        match = pattern.search(description)
        if match:
            url = match.group(0)
            if not url.startswith("http"):
                url = "https://" + url
            result[key] = url

    # Any other generic URL that isn't a known social platform -> candidate website
    for url in GENERIC_URL_RE.findall(description):
        if not any(domain in url for domain in KNOWN_SOCIAL_DOMAINS):
            result["website"] = url
            break

    return result


def try_find_email_on_website(url: str, timeout: int = 5) -> Optional[str]:
    """
    Best-effort: fetches a public website's homepage (plain GET, no login,
    no CAPTCHA bypass) and looks for a visible email address or mailto: link.
    Returns None on any failure - this is optional enrichment, not required.
    """
    try:
        resp = requests.get(url, timeout=timeout, headers={"User-Agent": "EditLeadAI/1.0"})
        if resp.status_code != 200:
            return None
        soup = BeautifulSoup(resp.text, "html.parser")

        mailto = soup.select_one('a[href^="mailto:"]')
        if mailto:
            return mailto["href"].replace("mailto:", "").split("?")[0].strip()

        match = EMAIL_RE.search(soup.get_text())
        if match:
            return match.group(0)
    except requests.RequestException as e:
        logger.info(f"Could not fetch {url} for contact enrichment: {e}")
    return None
