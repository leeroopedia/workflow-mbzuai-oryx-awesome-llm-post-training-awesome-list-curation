"""
Load and review the paper corpus produced by the Deep Paper Collection workflow.

The corpus is a JSON file keyed by Semantic Scholar paper IDs, where each
value contains metadata fields: Title, Authors, Abstract, TL;DR,
Publication Year, Venue, Link, References, and Citations.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Expected fields in each paper entry
REQUIRED_FIELDS = {"Title", "Publication Year", "Link"}
OPTIONAL_FIELDS = {"Authors", "Abstract", "TL;DR", "Venue (Conference/Journal)", "References", "Citations"}


def load_corpus(corpus_path: str) -> Dict[str, Dict[str, Any]]:
    """Load the paper corpus from a JSON file.

    Args:
        corpus_path: Path to the JSON corpus file.

    Returns:
        Dictionary keyed by paper ID with metadata values.

    Raises:
        FileNotFoundError: If the corpus file does not exist.
        json.JSONDecodeError: If the file contains invalid JSON.
    """
    path = Path(corpus_path)
    if not path.exists():
        raise FileNotFoundError(f"Corpus file not found: {corpus_path}")

    logger.info("Loading corpus from %s", corpus_path)
    with open(path, "r", encoding="utf-8") as f:
        corpus = json.load(f)

    if not isinstance(corpus, dict):
        raise ValueError(
            f"Expected a JSON object (dict) keyed by paper IDs, got {type(corpus).__name__}"
        )

    logger.info("Loaded %d papers from corpus", len(corpus))
    return corpus


def review_corpus(
    corpus: Dict[str, Dict[str, Any]],
    min_year: Optional[int] = None,
) -> Dict[str, List[str]]:
    """Review corpus quality and return a summary report.

    Checks each paper for missing required fields, incomplete metadata,
    and optionally filters by minimum year.

    Args:
        corpus: The loaded paper corpus dictionary.
        min_year: If set, papers older than this year are flagged.

    Returns:
        Dictionary with review results:
          - "total": total paper count
          - "missing_fields": list of paper IDs with missing required fields
          - "no_abstract": list of paper IDs without abstracts
          - "no_venue": list of paper IDs without venue information
          - "unknown_year": list of paper IDs with unknown publication year
          - "before_min_year": list of paper IDs published before min_year
    """
    results: Dict[str, Any] = {
        "total": len(corpus),
        "missing_fields": [],
        "no_abstract": [],
        "no_venue": [],
        "unknown_year": [],
        "before_min_year": [],
    }

    for paper_id, paper in corpus.items():
        # Check required fields
        missing = REQUIRED_FIELDS - set(paper.keys())
        if missing:
            results["missing_fields"].append(paper_id)
            logger.warning("Paper %s missing required fields: %s", paper_id, missing)
            continue

        # Check abstract
        abstract = paper.get("Abstract", "")
        if not abstract or abstract == "No abstract available":
            results["no_abstract"].append(paper_id)

        # Check venue
        venue = paper.get("Venue (Conference/Journal)", "")
        if not venue or venue == "Unknown":
            results["no_venue"].append(paper_id)

        # Check year
        year = paper.get("Publication Year")
        if year is None or year == "Unknown Year":
            results["unknown_year"].append(paper_id)
        elif min_year and isinstance(year, int) and year < min_year:
            results["before_min_year"].append(paper_id)

    logger.info(
        "Corpus review: %d total, %d missing fields, %d no abstract, "
        "%d no venue, %d unknown year, %d before %s",
        results["total"],
        len(results["missing_fields"]),
        len(results["no_abstract"]),
        len(results["no_venue"]),
        len(results["unknown_year"]),
        len(results["before_min_year"]),
        min_year,
    )

    return results
