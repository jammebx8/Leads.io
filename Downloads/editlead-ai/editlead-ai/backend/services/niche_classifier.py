"""
Classifies a channel into one of the supported niches.

Default implementation is a transparent, fast keyword/category matcher driven
by the channel's title, description, and YouTube's own topic/category data
(all public fields already returned by the Data API) - no extra API calls
or dependency on a paid LLM required.

To upgrade to an LLM-based classifier, replace `classify_niche` internals
with a call to your model of choice, keeping the same signature.
"""

NICHES = [
    "Finance", "Business", "Gaming", "Education", "Coding", "Fitness",
    "Travel", "Cooking", "Podcast", "Lifestyle", "Technology",
    "Automotive", "Entertainment", "Other",
]

KEYWORDS = {
    "Finance": ["finance", "investing", "stock", "trading", "crypto", "money", "budget", "wealth"],
    "Business": ["business", "entrepreneur", "startup", "marketing", "sales", "ecommerce", "agency"],
    "Gaming": ["gaming", "gameplay", "esports", "twitch", "playthrough", "let's play", "gamer"],
    "Education": ["education", "learn", "tutorial", "course", "study", "university", "school"],
    "Coding": ["coding", "programming", "developer", "software", "code", "javascript", "python"],
    "Fitness": ["fitness", "workout", "gym", "bodybuilding", "training", "health", "muscle"],
    "Travel": ["travel", "vlog", "destination", "trip", "backpacking", "explore"],
    "Cooking": ["cooking", "recipe", "chef", "food", "baking", "kitchen", "meal"],
    "Podcast": ["podcast", "interview", "talk show", "conversation"],
    "Lifestyle": ["lifestyle", "daily vlog", "life", "routine", "self improvement"],
    "Technology": ["technology", "tech review", "gadget", "review", "unboxing", "ai", "software review"],
    "Automotive": ["car", "automotive", "motorsport", "racing", "vehicle", "engine"],
    "Entertainment": ["entertainment", "comedy", "reaction", "celebrity", "movie", "music video"],
}


def classify_niche(title: str, description: str, fallback: str = "Other") -> str:
    text = f"{title} {description}".lower()

    scores = {niche: 0 for niche in KEYWORDS}
    for niche, keywords in KEYWORDS.items():
        for kw in keywords:
            if kw in text:
                scores[niche] += 1

    best_niche = max(scores, key=scores.get)
    if scores[best_niche] == 0:
        return fallback
    return best_niche
