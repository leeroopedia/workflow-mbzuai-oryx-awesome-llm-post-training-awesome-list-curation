"""
Define and load the category taxonomy for the awesome list.

The taxonomy is derived from the companion survey paper's structure and
defines the sections, ordering, and keyword patterns used for categorization.
"""

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

import yaml

logger = logging.getLogger(__name__)


@dataclass
class Category:
    """A single taxonomy category for organizing papers.

    Attributes:
        name: Display name of the category.
        icon: Emoji icon for the section header.
        description: Brief description of what papers belong here.
        format: Entry format — "bullet" or "table".
        keywords: Lowercase keyword patterns for automatic categorization.
    """
    name: str
    icon: str
    description: str
    format: str = "bullet"
    keywords: List[str] = field(default_factory=list)

    def matches(self, text: str) -> bool:
        """Check if text matches any of this category's keywords.

        Args:
            text: Text to check (typically title + abstract + TL;DR).

        Returns:
            True if any keyword pattern is found in the text.
        """
        text_lower = text.lower()
        return any(kw.lower() in text_lower for kw in self.keywords)


class Taxonomy:
    """Manages the full set of categories for the awesome list.

    Loads categories from a YAML file and provides lookup methods.
    """

    def __init__(self, categories: Optional[List[Category]] = None):
        self.categories: List[Category] = categories or []

    @classmethod
    def from_yaml(cls, taxonomy_path: str) -> "Taxonomy":
        """Load taxonomy from a YAML configuration file.

        Args:
            taxonomy_path: Path to the taxonomy YAML file.

        Returns:
            Taxonomy instance with loaded categories.

        Raises:
            FileNotFoundError: If the taxonomy file does not exist.
        """
        path = Path(taxonomy_path)
        if not path.exists():
            raise FileNotFoundError(f"Taxonomy file not found: {taxonomy_path}")

        logger.info("Loading taxonomy from %s", taxonomy_path)
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        categories = []
        for cat_data in data.get("categories", []):
            cat = Category(
                name=cat_data["name"],
                icon=cat_data.get("icon", ""),
                description=cat_data.get("description", ""),
                format=cat_data.get("format", "bullet"),
                keywords=cat_data.get("keywords", []),
            )
            categories.append(cat)

        logger.info("Loaded %d categories", len(categories))
        return cls(categories=categories)

    def get_category(self, name: str) -> Optional[Category]:
        """Get a category by name.

        Args:
            name: Category name to look up.

        Returns:
            The Category if found, else None.
        """
        for cat in self.categories:
            if cat.name == name:
                return cat
        return None

    def list_names(self) -> List[str]:
        """Return the ordered list of category names."""
        return [cat.name for cat in self.categories]
