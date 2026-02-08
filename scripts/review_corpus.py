#!/usr/bin/env python3
"""
Review the paper corpus and print a quality summary.

Usage:
    python scripts/review_corpus.py --corpus data/papers.json
    python scripts/review_corpus.py --corpus data/papers.json --min-year 2022
    python scripts/review_corpus.py --help
"""

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.corpus.loader import load_corpus, review_corpus

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--corpus", type=str, required=True,
        help="Path to the paper corpus JSON file",
    )
    parser.add_argument(
        "--min-year", type=int, default=None,
        help="Minimum publication year to consider",
    )
    parser.add_argument(
        "--show-ids", action="store_true",
        help="Print paper IDs for each issue category",
    )
    args = parser.parse_args()

    corpus = load_corpus(args.corpus)
    review = review_corpus(corpus, min_year=args.min_year)

    print("\n=== Corpus Quality Report ===\n")
    print(f"  Total papers:          {review['total']}")
    print(f"  Missing required fields: {len(review['missing_fields'])}")
    print(f"  No abstract:            {len(review['no_abstract'])}")
    print(f"  No venue:               {len(review['no_venue'])}")
    print(f"  Unknown year:           {len(review['unknown_year'])}")
    if args.min_year:
        print(f"  Before {args.min_year}:          {len(review['before_min_year'])}")
    print()

    if args.show_ids:
        for key in ["missing_fields", "no_abstract", "no_venue", "unknown_year", "before_min_year"]:
            ids = review.get(key, [])
            if ids:
                print(f"\n--- {key} ({len(ids)} papers) ---")
                for pid in ids[:20]:
                    title = corpus.get(pid, {}).get("Title", "Unknown")
                    print(f"  {pid[:16]}... | {title[:60]}")
                if len(ids) > 20:
                    print(f"  ... and {len(ids) - 20} more")


if __name__ == "__main__":
    main()
