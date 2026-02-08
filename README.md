# Awesome List Curation for LLM Post-Training

> Automate the curation of collected academic papers into a structured, categorized awesome-list README for the LLM post-training research community.

## Overview

### What is this?

A pipeline that transforms a raw corpus of academic papers (collected via the Semantic Scholar API) into a well-organized, community-facing awesome-list README. It reads paper metadata, assigns each paper to a topical category, formats entries with venue badges and links, and produces a publish-ready Markdown document.

### Why use this?

Manually curating hundreds of papers into a consistent, categorized list is time-consuming and error-prone. This workflow automates the repetitive parts — loading paper metadata, matching papers to categories by keywords, generating standardized Markdown entries with shields.io badges — so maintainers can focus on editorial decisions rather than formatting.

### When to use this?

Use this workflow when:
- A paper collection corpus has been updated and the awesome-list README needs to reflect new papers
- The survey paper's taxonomy has been revised and existing papers need re-categorization
- You want to bootstrap a new awesome-list from a Semantic Scholar paper corpus

**Example use cases:**
- Generating the [Awesome-LLM-Post-training](https://github.com/mbzuai-oryx/Awesome-LLM-Post-training) README from 2000+ collected papers
- Updating category sections after adding newly published papers to the JSON corpus
- Creating a new awesome-list for a different research topic using the same pipeline

---

## Quick Start

### Prerequisites

- Python 3.10+
- PyYAML (`pip install pyyaml`)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-mbzuai-oryx-awesome-llm-post-training-awesome-list-curation.git
cd workflow-mbzuai-oryx-awesome-llm-post-training-awesome-list-curation
pip install -r requirements.txt
```

### Basic Usage

```bash
# Run with the included sample data
python scripts/curate.py --config config/default.yaml

# Run with your own paper corpus
python scripts/curate.py --corpus path/to/papers.json --taxonomy config/taxonomy.yaml --output output/README.md

# Review corpus quality before curating
python scripts/review_corpus.py --corpus path/to/papers.json --min-year 2022

# Validate a generated README
python scripts/validate_readme.py --readme output/README.md --taxonomy config/taxonomy.yaml
```

---

## Project Structure

```
workflow-mbzuai-oryx-awesome-llm-post-training-awesome-list-curation/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── config/
│   ├── default.yaml                   # Default pipeline configuration
│   └── taxonomy.yaml                  # Category taxonomy definition
├── src/
│   ├── __init__.py
│   ├── corpus/                        # Step 1: Load and review paper corpus
│   │   ├── __init__.py
│   │   └── loader.py                  # JSON corpus loading and quality review
│   ├── taxonomy/                      # Step 2: Category taxonomy management
│   │   ├── __init__.py
│   │   └── taxonomy.py                # Taxonomy and Category data classes
│   ├── categorizer/                   # Step 3: Paper categorization
│   │   ├── __init__.py
│   │   └── categorizer.py             # Keyword-based and manual categorization
│   ├── formatter/                     # Step 4: Markdown formatting
│   │   ├── __init__.py
│   │   ├── badges.py                  # shields.io badge URL generation
│   │   └── markdown.py                # Markdown section formatting (tables/bullets)
│   └── publisher/                     # Step 5: README assembly
│       ├── __init__.py
│       └── readme_builder.py          # Header, TOC, sections, footer assembly
├── scripts/
│   ├── curate.py                      # Main entry point — full curation pipeline
│   ├── review_corpus.py               # Corpus quality review utility
│   └── validate_readme.py             # README validation utility
├── tests/
│   ├── __init__.py
│   ├── test_categorizer.py            # Categorizer unit tests
│   └── test_badges.py                 # Badge generation unit tests
└── examples/
    └── sample_papers.json             # Sample corpus for testing (8 papers)
```

**Why this structure?** The workflow is a data processing pipeline with five distinct stages (load → define taxonomy → categorize → format → publish). Each stage maps to its own module under `src/`, making it straightforward to modify any single stage independently. The `config/` directory separates the taxonomy and pipeline settings from code, so users can customize categories or badge styles without editing Python files.

---

## Configuration

### Pipeline Configuration (`config/default.yaml`)

| Parameter | Description | Default |
|-----------|-------------|---------|
| `corpus_path` | Path to the input paper corpus JSON | `examples/sample_papers.json` |
| `taxonomy_path` | Path to the taxonomy YAML file | `config/taxonomy.yaml` |
| `output_dir` | Directory for generated output | `output` |
| `badges.arxiv_color` | Badge color for arXiv papers | `red` |
| `badges.venue_color` | Badge color for peer-reviewed venues | `blue` |
| `formatting.sort_order` | Sort papers within categories | `date_desc` |
| `formatting.min_year` | Exclude papers before this year | `2020` |
| `categorization.strategy` | `keyword` (auto) or `manual` (from file) | `keyword` |
| `categorization.first_match_only` | Assign each paper to one category only | `true` |

### Taxonomy Configuration (`config/taxonomy.yaml`)

The taxonomy file defines the categories that organize the awesome list. Each category has:

- **name**: Display name used as section header
- **icon**: Emoji icon prefix
- **description**: Brief description for the table of contents
- **format**: `"table"` (for surveys) or `"bullet"` (for paper lists)
- **keywords**: Lowercase patterns matched against paper title, abstract, and TL;DR

To add a new category, append an entry to the `categories` list in `config/taxonomy.yaml`.

---

## Detailed Usage

### Step-by-Step Guide

**1. Prepare your paper corpus**

The input is a JSON file keyed by paper IDs, where each entry contains at minimum `Title`, `Publication Year`, and `Link`. The format matches the output of the [Deep Paper Collection workflow](https://github.com/mbzuai-oryx/Awesome-LLM-Post-training) using the Semantic Scholar API.

**2. Review corpus quality**

```bash
python scripts/review_corpus.py --corpus data/papers.json --min-year 2022 --show-ids
```

This reports papers with missing fields, no abstract, unknown venues, etc.

**3. Customize taxonomy (optional)**

Edit `config/taxonomy.yaml` to add, remove, or reorder categories. Add keyword patterns that match your paper domain.

**4. Run the curation pipeline**

```bash
python scripts/curate.py --config config/default.yaml --corpus data/papers.json
```

**5. Validate the output**

```bash
python scripts/validate_readme.py --readme output/README.md
```

**6. Publish**

Copy `output/README.md` to your awesome-list repository and commit.

### Advanced Options

```bash
# Use manual categorization from an assignments file
python scripts/curate.py --strategy manual --config config/manual.yaml

# Filter to recent papers only
python scripts/curate.py --min-year 2023

# Enable debug logging
python scripts/curate.py --config config/default.yaml -v
```

### Input Format

The paper corpus JSON follows this schema:

```json
{
  "<paper_id>": {
    "Title": "Paper Title",
    "Authors": "Author A, Author B",
    "Abstract": "Full abstract text...",
    "TL;DR": "Short summary...",
    "Publication Year": 2024,
    "Venue (Conference/Journal)": "NeurIPS",
    "Link": "https://arxiv.org/abs/...",
    "References": [],
    "Citations": []
  }
}
```

---

## Development

### Running Tests

```bash
python -m tests.test_categorizer
python -m tests.test_badges
```

### Code Style

The codebase uses type hints throughout and follows standard Python conventions. Modules are organized by pipeline stage for clarity.

---

## References

- [Awesome-LLM-Post-training](https://github.com/mbzuai-oryx/Awesome-LLM-Post-training) — Original curated awesome list
- [LLM Post-Training: A Deep Dive into Reasoning LLMs](https://arxiv.org/abs/2502.21321) — Companion survey paper
- [Semantic Scholar API](https://api.semanticscholar.org/) — Paper metadata source
- [shields.io](https://shields.io/) — Badge generation service

---

## License

This project is released under the MIT License.
