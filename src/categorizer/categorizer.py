"""
Categorize papers from the corpus into taxonomy categories.

Supports two strategies:
  - "keyword": Automatic categorization by matching paper title, abstract,
    and TL;DR against category keyword patterns.
  - "manual": Load category assignments from a JSON file that maps paper IDs
    to category names.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.taxonomy.taxonomy import Taxonomy

logger = logging.getLogger(__name__)


# Type alias: mapping from category name to list of (paper_id, paper_metadata)
CategorizedPapers = Dict[str, List[Dict[str, Any]]]


class Categorizer:
    """Assigns papers to taxonomy categories."""

    def __init__(self, taxonomy: Taxonomy, first_match_only: bool = True):
        """Initialize the categorizer.

        Args:
            taxonomy: The taxonomy defining available categories.
            first_match_only: If True, assign each paper to only the first
                matching category. If False, a paper can appear in multiple categories.
        """
        self.taxonomy = taxonomy
        self.first_match_only = first_match_only

    def categorize_by_keywords(
        self,
        corpus: Dict[str, Dict[str, Any]],
        min_year: Optional[int] = None,
    ) -> CategorizedPapers:
        """Categorize papers by matching keywords in their metadata.

        For each paper, concatenates the title, abstract, and TL;DR, then
        checks each category's keyword patterns for a match.

        Args:
            corpus: The loaded paper corpus.
            min_year: Exclude papers published before this year.

        Returns:
            Dictionary mapping category names to lists of paper entries.
        """
        result: CategorizedPapers = {cat.name: [] for cat in self.taxonomy.categories}
        uncategorized = []

        for paper_id, paper in corpus.items():
            year = paper.get("Publication Year")
            if min_year and isinstance(year, int) and year < min_year:
                continue

            searchable_text = " ".join([
                paper.get("Title", ""),
                paper.get("Abstract", ""),
                paper.get("TL;DR", ""),
            ])

            matched = False
            for category in self.taxonomy.categories:
                if category.matches(searchable_text):
                    entry = self._make_entry(paper_id, paper)
                    result[category.name].append(entry)
                    matched = True
                    if self.first_match_only:
                        break

            if not matched:
                uncategorized.append(paper_id)

        total_categorized = sum(len(papers) for papers in result.values())
        logger.info(
            "Categorized %d papers into %d categories (%d uncategorized)",
            total_categorized,
            len([k for k, v in result.items() if v]),
            len(uncategorized),
        )

        if uncategorized:
            logger.debug("Uncategorized paper IDs: %s", uncategorized[:10])

        return result

    def categorize_from_assignments(
        self,
        corpus: Dict[str, Dict[str, Any]],
        assignments_path: str,
    ) -> CategorizedPapers:
        """Categorize papers using a manual assignments file.

        Args:
            corpus: The loaded paper corpus.
            assignments_path: Path to a JSON file mapping paper_id -> category_name.

        Returns:
            Dictionary mapping category names to lists of paper entries.
        """
        path = Path(assignments_path)
        if not path.exists():
            raise FileNotFoundError(f"Assignments file not found: {assignments_path}")

        with open(path, "r", encoding="utf-8") as f:
            assignments: Dict[str, str] = json.load(f)

        result: CategorizedPapers = {cat.name: [] for cat in self.taxonomy.categories}

        for paper_id, category_name in assignments.items():
            if paper_id not in corpus:
                logger.warning("Paper %s in assignments but not in corpus", paper_id)
                continue

            if self.taxonomy.get_category(category_name) is None:
                logger.warning(
                    "Unknown category '%s' for paper %s", category_name, paper_id
                )
                continue

            entry = self._make_entry(paper_id, corpus[paper_id])
            result[category_name].append(entry)

        total_categorized = sum(len(papers) for papers in result.values())
        logger.info("Loaded %d manual assignments", total_categorized)
        return result

    @staticmethod
    def _make_entry(paper_id: str, paper: Dict[str, Any]) -> Dict[str, Any]:
        """Create a standardized paper entry for formatting.

        Args:
            paper_id: The Semantic Scholar paper ID.
            paper: The paper metadata dictionary.

        Returns:
            Standardized entry dictionary.
        """
        return {
            "id": paper_id,
            "title": paper.get("Title", "Untitled"),
            "authors": paper.get("Authors", ""),
            "abstract": paper.get("Abstract", ""),
            "tldr": paper.get("TL;DR", ""),
            "year": paper.get("Publication Year", "Unknown"),
            "venue": paper.get("Venue (Conference/Journal)", ""),
            "link": paper.get("Link", ""),
        }
