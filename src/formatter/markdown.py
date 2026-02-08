"""
Format categorized papers into Markdown for the awesome-list README.

Supports two entry formats matching the original repository conventions:
  - Table format: used for Survey sections with columns Title | Date | Link
  - Bullet format: used for other sections with paper links and badges
"""

import logging
from typing import Any, Dict, List

from src.formatter.badges import make_badge_url
from src.taxonomy.taxonomy import Category, Taxonomy

logger = logging.getLogger(__name__)

# Type alias
CategorizedPapers = Dict[str, List[Dict[str, Any]]]


class MarkdownFormatter:
    """Generates Markdown content from categorized paper data."""

    def __init__(
        self,
        taxonomy: Taxonomy,
        sort_order: str = "date_desc",
        arxiv_color: str = "red",
        venue_color: str = "blue",
    ):
        """Initialize the formatter.

        Args:
            taxonomy: Taxonomy defining categories and their formats.
            sort_order: "date_desc" for newest first, "date_asc" for oldest first.
            arxiv_color: Badge color for arXiv papers.
            venue_color: Badge color for peer-reviewed venues.
        """
        self.taxonomy = taxonomy
        self.sort_order = sort_order
        self.arxiv_color = arxiv_color
        self.venue_color = venue_color

    def format_all_sections(self, categorized: CategorizedPapers) -> str:
        """Format all categorized papers into Markdown sections.

        Args:
            categorized: Dictionary from category names to paper entry lists.

        Returns:
            Complete Markdown string with all sections.
        """
        sections = []

        for category in self.taxonomy.categories:
            papers = categorized.get(category.name, [])
            if not papers:
                continue

            section = self._format_section(category, papers)
            sections.append(section)

        return "\n\n---\n\n".join(sections)

    def _format_section(self, category: Category, papers: List[Dict[str, Any]]) -> str:
        """Format a single category section.

        Args:
            category: The taxonomy category.
            papers: List of paper entries in this category.

        Returns:
            Markdown string for this section.
        """
        sorted_papers = self._sort_papers(papers)

        header = f"## {category.icon} {category.name}\n"

        if category.format == "table":
            body = self._format_table(sorted_papers)
        else:
            body = self._format_bullets(sorted_papers)

        return header + "\n" + body

    def _format_table(self, papers: List[Dict[str, Any]]) -> str:
        """Format papers as a Markdown table.

        Args:
            papers: Sorted list of paper entries.

        Returns:
            Markdown table string.
        """
        lines = [
            "| Title | Publication Date | Link |",
            "|-------|-----------------|------|",
        ]
        for paper in papers:
            title = paper["title"]
            year = paper["year"]
            link = paper["link"]

            if link and link != "No URL available":
                link_cell = f"[Link]({link})"
            else:
                link_cell = "—"

            lines.append(f"| {title} | {year} | {link_cell} |")

        return "\n".join(lines)

    def _format_bullets(self, papers: List[Dict[str, Any]]) -> str:
        """Format papers as a Markdown bullet list with badges.

        Args:
            papers: Sorted list of paper entries.

        Returns:
            Markdown bullet list string.
        """
        lines = []
        for paper in papers:
            title = paper["title"]
            link = paper["link"]
            venue = paper["venue"]
            year = paper["year"]

            # Build the entry
            if link and link != "No URL available":
                entry = f"* {title} [[Paper]]({link})"
            else:
                entry = f"* {title}"

            # Add badge
            badge_url = make_badge_url(
                venue, year,
                arxiv_color=self.arxiv_color,
                venue_color=self.venue_color,
            )
            if badge_url:
                entry += f" ![]({badge_url})"

            lines.append(entry)

        return "\n".join(lines)

    def _sort_papers(self, papers: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Sort papers by publication year.

        Args:
            papers: List of paper entries.

        Returns:
            Sorted list.
        """
        def sort_key(p: Dict[str, Any]) -> int:
            year = p.get("year", 0)
            return int(year) if isinstance(year, (int, float)) else 0

        reverse = self.sort_order == "date_desc"
        return sorted(papers, key=sort_key, reverse=reverse)
