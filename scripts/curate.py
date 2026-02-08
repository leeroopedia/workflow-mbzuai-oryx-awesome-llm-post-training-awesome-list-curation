#!/usr/bin/env python3
"""
Awesome List Curation — main entry point.

Runs the full curation pipeline:
  1. Load paper corpus
  2. Load taxonomy
  3. Categorize papers
  4. Format as Markdown
  5. Build and write README

Usage:
    python scripts/curate.py --config config/default.yaml
    python scripts/curate.py --corpus data/papers.json --taxonomy config/taxonomy.yaml
    python scripts/curate.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.corpus.loader import load_corpus, review_corpus
from src.taxonomy.taxonomy import Taxonomy
from src.categorizer.categorizer import Categorizer
from src.formatter.markdown import MarkdownFormatter
from src.publisher.readme_builder import ReadmeBuilder

try:
    import yaml
except ImportError:
    print("Error: PyYAML is required. Install with: pip install pyyaml")
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def load_config(config_path: str) -> dict:
    """Load configuration from a YAML file."""
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config", type=str, default="config/default.yaml",
        help="Path to configuration YAML file (default: config/default.yaml)",
    )
    parser.add_argument(
        "--corpus", type=str, default=None,
        help="Path to paper corpus JSON file (overrides config)",
    )
    parser.add_argument(
        "--taxonomy", type=str, default=None,
        help="Path to taxonomy YAML file (overrides config)",
    )
    parser.add_argument(
        "--output", type=str, default=None,
        help="Output file path (overrides config)",
    )
    parser.add_argument(
        "--strategy", type=str, choices=["keyword", "manual"], default=None,
        help="Categorization strategy (overrides config)",
    )
    parser.add_argument(
        "--min-year", type=int, default=None,
        help="Minimum publication year to include (overrides config)",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true",
        help="Enable debug logging",
    )
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Load configuration
    config = load_config(args.config)

    # Override config with CLI arguments
    corpus_path = args.corpus or config.get("corpus_path", "examples/sample_papers.json")
    taxonomy_path = args.taxonomy or config.get("taxonomy_path", "config/taxonomy.yaml")
    output_dir = config.get("output_dir", "output")
    output_filename = config.get("output_filename", "README.md")
    output_path = args.output or str(Path(output_dir) / output_filename)
    strategy = args.strategy or config.get("categorization", {}).get("strategy", "keyword")
    min_year = args.min_year or config.get("formatting", {}).get("min_year")

    # Step 1: Load and review corpus
    logger.info("Step 1: Loading paper corpus...")
    corpus = load_corpus(corpus_path)
    review = review_corpus(corpus, min_year=min_year)
    logger.info(
        "Corpus review: %d total papers, %d with missing fields, %d without abstract",
        review["total"], len(review["missing_fields"]), len(review["no_abstract"]),
    )

    # Step 2: Load taxonomy
    logger.info("Step 2: Loading taxonomy...")
    taxonomy = Taxonomy.from_yaml(taxonomy_path)
    logger.info("Taxonomy categories: %s", taxonomy.list_names())

    # Step 3: Categorize papers
    logger.info("Step 3: Categorizing papers (strategy=%s)...", strategy)
    categorizer = Categorizer(
        taxonomy=taxonomy,
        first_match_only=config.get("categorization", {}).get("first_match_only", True),
    )

    if strategy == "keyword":
        categorized = categorizer.categorize_by_keywords(corpus, min_year=min_year)
    else:
        assignments_path = config.get("categorization", {}).get("assignments_path", "")
        categorized = categorizer.categorize_from_assignments(corpus, assignments_path)

    for cat_name, papers in categorized.items():
        if papers:
            logger.info("  %s: %d papers", cat_name, len(papers))

    # Step 4: Format as Markdown
    logger.info("Step 4: Formatting Markdown sections...")
    badge_config = config.get("badges", {})
    formatter = MarkdownFormatter(
        taxonomy=taxonomy,
        sort_order=config.get("formatting", {}).get("sort_order", "date_desc"),
        arxiv_color=badge_config.get("arxiv_color", "red"),
        venue_color=badge_config.get("venue_color", "blue"),
    )
    sections_md = formatter.format_all_sections(categorized)

    # Step 5: Build and write README
    logger.info("Step 5: Building README...")
    readme_config = config.get("readme", {})
    builder = ReadmeBuilder(
        taxonomy=taxonomy,
        title=readme_config.get("title", "Awesome LLM Post-Training"),
        description=readme_config.get("description", ""),
        repo_url=readme_config.get("repo_url", ""),
        arxiv_id=readme_config.get("arxiv_id", ""),
        license_type=readme_config.get("license", "CC-BY-NC-SA-4.0"),
    )
    readme_content = builder.build(sections_md)
    builder.write(readme_content, output_path)

    logger.info("Curation complete! README written to %s", output_path)


if __name__ == "__main__":
    main()
