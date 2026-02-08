"""
Assemble the final awesome-list README from formatted sections.

Combines a header template (title, badges, description, table of contents)
with the formatted paper sections and a footer (contributing, citation, license).
"""

import logging
from pathlib import Path
from typing import Any, Dict, Optional

from src.taxonomy.taxonomy import Taxonomy

logger = logging.getLogger(__name__)


class ReadmeBuilder:
    """Builds the complete README.md by combining header, sections, and footer."""

    def __init__(
        self,
        taxonomy: Taxonomy,
        title: str = "Awesome LLM Post-Training",
        description: str = "",
        repo_url: str = "",
        arxiv_id: str = "",
        license_type: str = "CC-BY-NC-SA-4.0",
    ):
        """Initialize the README builder.

        Args:
            taxonomy: Taxonomy for generating the table of contents.
            title: The awesome list title.
            description: One-line description.
            repo_url: GitHub repository URL (for star history).
            arxiv_id: ArXiv paper ID for the companion survey.
            license_type: License identifier.
        """
        self.taxonomy = taxonomy
        self.title = title
        self.description = description
        self.repo_url = repo_url
        self.arxiv_id = arxiv_id
        self.license_type = license_type

    def build(self, formatted_sections: str) -> str:
        """Build the complete README content.

        Args:
            formatted_sections: Pre-formatted Markdown sections string.

        Returns:
            Complete README Markdown content.
        """
        parts = [
            self._build_header(),
            self._build_toc(),
            formatted_sections,
            self._build_footer(),
        ]
        return "\n\n".join(parts) + "\n"

    def _build_header(self) -> str:
        """Build the README header with title, badges, and description."""
        lines = [f"# {self.title}", ""]

        # Badges
        badges = []
        if self.arxiv_id:
            badges.append(
                f"[![arXiv](https://img.shields.io/badge/arXiv-{self.arxiv_id}-b31b1b.svg)]"
                f"(https://arxiv.org/abs/{self.arxiv_id})"
            )
        badges.append(
            "[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg)]()"
        )
        badges.append(
            "[![Contributions Welcome](https://img.shields.io/badge/Contributions-welcome-blue)]()"
        )

        if badges:
            lines.append("  ".join(badges))
            lines.append("")

        if self.description:
            lines.append(f"> {self.description}")
            lines.append("")

        return "\n".join(lines)

    def _build_toc(self) -> str:
        """Build the table of contents from taxonomy categories."""
        lines = ["## Contents", ""]
        lines.append("| Section | Description |")
        lines.append("|---------|-------------|")

        for cat in self.taxonomy.categories:
            anchor = cat.name.lower().replace(" ", "-").replace("&", "").replace("/", "")
            link = f"[{cat.icon} {cat.name}](#{anchor})"
            lines.append(f"| {link} | {cat.description} |")

        return "\n".join(lines)

    def _build_footer(self) -> str:
        """Build the README footer with contributing, citation, and license."""
        lines = ["---", "", "## Contributing", ""]
        lines.append(
            "Contributions are welcome! If you have relevant papers, code, or insights, "
            "feel free to submit a pull request."
        )

        if self.arxiv_id:
            lines.extend([
                "", "## Citation", "",
                "If you find this resource useful, please consider citing the companion survey:",
                "",
                "```bibtex",
                "@misc{kumar2025llmposttrainingdeepdive,",
                "      title={LLM Post-Training: A Deep Dive into Reasoning Large Language Models},",
                "      author={Komal Kumar and Tajamul Ashraf and Omkar Thawakar and "
                "Rao Muhammad Anwer and Hisham Cholakkal and Mubarak Shah and "
                "Ming-Hsuan Yang and Phillip H. S. Torr and Fahad Shahbaz Khan and Salman Khan},",
                "      year={2025},",
                "      eprint={2502.21321},",
                "      archivePrefix={arXiv},",
                "      primaryClass={cs.CL},",
                f"      url={{https://arxiv.org/abs/{self.arxiv_id}}},",
                "}",
                "```",
            ])

        lines.extend([
            "", f"## License", "",
            f"This work is licensed under {self.license_type}.",
        ])

        return "\n".join(lines)

    def write(self, content: str, output_path: str) -> None:
        """Write the README content to a file.

        Args:
            content: The complete README Markdown.
            output_path: Path to write the file.
        """
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        logger.info("README written to %s", output_path)
