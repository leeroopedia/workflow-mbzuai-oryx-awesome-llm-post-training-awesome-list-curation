"""Tests for the paper categorizer."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.taxonomy.taxonomy import Category, Taxonomy
from src.categorizer.categorizer import Categorizer


def test_keyword_categorization():
    """Test that papers are categorized based on keyword matching."""
    categories = [
        Category(
            name="Survey",
            icon="",
            description="",
            format="table",
            keywords=["survey", "overview"],
        ),
        Category(
            name="RL",
            icon="",
            description="",
            format="bullet",
            keywords=["reinforcement learning", "RLHF"],
        ),
    ]
    taxonomy = Taxonomy(categories=categories)
    categorizer = Categorizer(taxonomy=taxonomy, first_match_only=True)

    corpus = {
        "id1": {
            "Title": "A Survey on LLM Training",
            "Abstract": "This is a comprehensive survey.",
            "TL;DR": "Survey paper.",
            "Publication Year": 2024,
            "Venue (Conference/Journal)": "arXiv",
            "Link": "https://example.com/1",
        },
        "id2": {
            "Title": "RLHF for Language Models",
            "Abstract": "Reinforcement learning from human feedback.",
            "TL;DR": "RLHF method.",
            "Publication Year": 2024,
            "Venue (Conference/Journal)": "NeurIPS",
            "Link": "https://example.com/2",
        },
        "id3": {
            "Title": "Unrelated Paper",
            "Abstract": "About cooking recipes.",
            "TL;DR": "Cooking.",
            "Publication Year": 2024,
            "Venue (Conference/Journal)": "Food Journal",
            "Link": "https://example.com/3",
        },
    }

    result = categorizer.categorize_by_keywords(corpus)
    assert len(result["Survey"]) == 1
    assert result["Survey"][0]["title"] == "A Survey on LLM Training"
    assert len(result["RL"]) == 1
    assert result["RL"][0]["title"] == "RLHF for Language Models"
    print("test_keyword_categorization PASSED")


def test_min_year_filter():
    """Test that papers before min_year are excluded."""
    categories = [
        Category(name="All", icon="", description="", keywords=["paper"]),
    ]
    taxonomy = Taxonomy(categories=categories)
    categorizer = Categorizer(taxonomy=taxonomy)

    corpus = {
        "old": {
            "Title": "Old paper",
            "Abstract": "Old paper content",
            "TL;DR": "",
            "Publication Year": 2019,
            "Venue (Conference/Journal)": "",
            "Link": "",
        },
        "new": {
            "Title": "New paper",
            "Abstract": "New paper content",
            "TL;DR": "",
            "Publication Year": 2024,
            "Venue (Conference/Journal)": "",
            "Link": "",
        },
    }

    result = categorizer.categorize_by_keywords(corpus, min_year=2020)
    assert len(result["All"]) == 1
    assert result["All"][0]["title"] == "New paper"
    print("test_min_year_filter PASSED")


def test_first_match_only():
    """Test that first_match_only=True assigns each paper to one category."""
    categories = [
        Category(name="Cat1", icon="", description="", keywords=["machine learning"]),
        Category(name="Cat2", icon="", description="", keywords=["learning"]),
    ]
    taxonomy = Taxonomy(categories=categories)
    categorizer = Categorizer(taxonomy=taxonomy, first_match_only=True)

    corpus = {
        "p1": {
            "Title": "Machine Learning Paper",
            "Abstract": "About machine learning techniques.",
            "TL;DR": "",
            "Publication Year": 2024,
            "Venue (Conference/Journal)": "",
            "Link": "",
        },
    }

    result = categorizer.categorize_by_keywords(corpus)
    assert len(result["Cat1"]) == 1
    assert len(result["Cat2"]) == 0
    print("test_first_match_only PASSED")


if __name__ == "__main__":
    test_keyword_categorization()
    test_min_year_filter()
    test_first_match_only()
    print("\nAll tests passed!")
