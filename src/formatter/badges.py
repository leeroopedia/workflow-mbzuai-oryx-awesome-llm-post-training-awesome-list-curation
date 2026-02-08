"""
Generate shields.io badge URLs for paper venue and date indicators.

Badge patterns follow the original awesome-list conventions:
  - arXiv papers: red badge with "arXiv-YYYY.MM" label
  - Peer-reviewed venues: blue badge with "VenueName-YYYY" label
"""

import re
from typing import Optional

# Well-known peer-reviewed venues (conferences and journals)
KNOWN_VENUES = {
    "NeurIPS", "ICML", "ICLR", "ACL", "EMNLP", "NAACL", "AAAI",
    "CVPR", "ECCV", "ICCV", "COLING", "SIGIR", "KDD", "WWW",
    "IEEE", "Springer", "Oxford Academic", "CoLM", "ICONIP", "NeSy",
    "IJCAI",
}

# Default badge service
BADGE_BASE_URL = "https://img.shields.io/badge"


def make_badge_url(
    venue: str,
    year: object,
    arxiv_color: str = "red",
    venue_color: str = "blue",
) -> Optional[str]:
    """Generate a shields.io badge URL for a paper.

    Args:
        venue: The paper's publication venue string.
        year: The publication year (int or str).
        arxiv_color: Badge color for arXiv papers.
        venue_color: Badge color for peer-reviewed venues.

    Returns:
        The full badge image URL, or None if venue/year are unknown.
    """
    if not year or year == "Unknown Year" or year == "Unknown":
        return None

    year_str = str(year)
    venue_str = (venue or "").strip()

    # Check if it's an arXiv paper
    if _is_arxiv(venue_str):
        label = f"arXiv-{year_str}"
        return f"{BADGE_BASE_URL}/{_escape(label)}-{arxiv_color}"

    # Check for known peer-reviewed venues
    matched_venue = _match_venue(venue_str)
    if matched_venue:
        label = f"{matched_venue}-{year_str}"
        return f"{BADGE_BASE_URL}/{_escape(label)}-{venue_color}"

    # Fallback: use the venue name if non-empty
    if venue_str and venue_str != "Unknown":
        safe_venue = venue_str[:30]  # Truncate long venue names
        label = f"{safe_venue}-{year_str}"
        return f"{BADGE_BASE_URL}/{_escape(label)}-{venue_color}"

    return None


def _is_arxiv(venue: str) -> bool:
    """Check if a venue string indicates an arXiv preprint."""
    lower = venue.lower()
    return "arxiv" in lower or lower == "" or lower == "unknown"


def _match_venue(venue: str) -> Optional[str]:
    """Match a venue string to a known peer-reviewed venue name."""
    venue_lower = venue.lower()
    for known in KNOWN_VENUES:
        if known.lower() in venue_lower:
            return known.replace(" ", "_")
    return None


def _escape(text: str) -> str:
    """Escape special characters for shields.io badge URLs."""
    # shields.io uses dashes as separators; escape literal dashes in text
    return re.sub(r"[-\s]+", "_", text)
