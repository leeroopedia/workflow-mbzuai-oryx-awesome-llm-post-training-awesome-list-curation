"""Tests for badge URL generation."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.formatter.badges import make_badge_url


def test_arxiv_badge():
    """Test badge generation for arXiv papers."""
    url = make_badge_url("arXiv.org", 2025)
    assert url is not None
    assert "red" in url
    assert "arXiv" in url
    assert "2025" in url
    print("test_arxiv_badge PASSED")


def test_venue_badge():
    """Test badge generation for peer-reviewed venues."""
    url = make_badge_url("NeurIPS", 2024)
    assert url is not None
    assert "blue" in url
    assert "NeurIPS" in url
    assert "2024" in url
    print("test_venue_badge PASSED")


def test_unknown_venue():
    """Test badge with empty/unknown venue defaults to arXiv style."""
    url = make_badge_url("", 2024)
    assert url is not None
    assert "arXiv" in url
    print("test_unknown_venue PASSED")


def test_no_year():
    """Test that no badge is generated when year is unknown."""
    url = make_badge_url("arXiv", "Unknown Year")
    assert url is None
    print("test_no_year PASSED")


if __name__ == "__main__":
    test_arxiv_badge()
    test_venue_badge()
    test_unknown_venue()
    test_no_year()
    print("\nAll tests passed!")
