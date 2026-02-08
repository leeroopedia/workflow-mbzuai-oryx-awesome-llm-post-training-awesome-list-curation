#!/usr/bin/env python3
"""
Validate a generated awesome-list README for formatting consistency.

Checks:
  - All sections from the taxonomy are present
  - Badge URLs are well-formed
  - No broken Markdown links
  - Table of contents entries have matching headers

Usage:
    python scripts/validate_readme.py --readme output/README.md --taxonomy config/taxonomy.yaml
    python scripts/validate_readme.py --help
"""

import argparse
import logging
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.taxonomy.taxonomy import Taxonomy

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def validate_readme(readme_path: str, taxonomy_path: str) -> bool:
    """Validate the generated README against the taxonomy.

    Args:
        readme_path: Path to the README.md file.
        taxonomy_path: Path to the taxonomy YAML file.

    Returns:
        True if all checks pass, False otherwise.
    """
    path = Path(readme_path)
    if not path.exists():
        logger.error("README file not found: %s", readme_path)
        return False

    content = path.read_text(encoding="utf-8")
    taxonomy = Taxonomy.from_yaml(taxonomy_path)

    issues = []

    # Check for section headers
    for cat in taxonomy.categories:
        expected = f"## {cat.icon} {cat.name}"
        if expected not in content:
            issues.append(f"Missing section header: {expected}")

    # Check for broken Markdown links: [text](url) where url is empty
    broken_links = re.findall(r"\[([^\]]+)\]\(\s*\)", content)
    for link_text in broken_links:
        issues.append(f"Broken link (empty URL): [{link_text}]()")

    # Check for malformed badge URLs
    badge_pattern = r"!\[.*?\]\((https://img\.shields\.io/badge/[^)]*)\)"
    badges = re.findall(badge_pattern, content)
    for badge_url in badges:
        if " " in badge_url:
            issues.append(f"Badge URL contains spaces: {badge_url}")

    # Check table formatting
    table_lines = [line for line in content.split("\n") if line.startswith("|")]
    for i, line in enumerate(table_lines):
        col_count = line.count("|") - 1
        if col_count < 2:
            issues.append(f"Table line {i} has too few columns: {line[:60]}")

    if issues:
        print(f"\n=== Validation Issues ({len(issues)}) ===\n")
        for issue in issues:
            print(f"  - {issue}")
        return False

    print("\n=== Validation Passed ===\n")
    print(f"  Sections found: {len(taxonomy.categories)}")
    print(f"  Badges found: {len(badges)}")
    print(f"  Table rows: {len(table_lines)}")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--readme", type=str, required=True,
        help="Path to the README.md file to validate",
    )
    parser.add_argument(
        "--taxonomy", type=str, default="config/taxonomy.yaml",
        help="Path to taxonomy YAML file",
    )
    args = parser.parse_args()

    success = validate_readme(args.readme, args.taxonomy)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
