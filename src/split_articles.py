"""Split the combined FBD journal file into individual article files.

Each article is separated by a line that contains only hyphens. This script
parses the source file, splits it on those separator lines, trims blank lines
around each article, and writes the results to an output directory.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List


def is_separator(line: str) -> bool:
    """Return True if the line is a separator (only hyphens, ignoring spaces)."""
    stripped = line.strip()
    return bool(stripped) and all(char == "-" for char in stripped)


def trim_blank_edges(lines: List[str]) -> List[str]:
    """Remove leading and trailing blank lines from a list of lines."""
    start = 0
    end = len(lines)

    while start < end and not lines[start].strip():
        start += 1
    while end > start and not lines[end - 1].strip():
        end -= 1

    return lines[start:end]


def split_articles(text: str) -> List[str]:
    """Split the full text into articles using separator lines."""
    articles: List[str] = []
    current: List[str] = []

    for line in text.splitlines():
        if is_separator(line):
            if current:
                trimmed = trim_blank_edges(current)
                if trimmed:
                    articles.append("\n".join(trimmed))
                current = []
            # Skip adding separator to articles.
            continue

        current.append(line)

    if current:
        trimmed = trim_blank_edges(current)
        if trimmed:
            articles.append("\n".join(trimmed))

    return articles


def save_articles(articles: List[str], output_dir: Path) -> None:
    """Write each article into a numbered text file in the output directory."""
    output_dir.mkdir(parents=True, exist_ok=True)

    for idx, article in enumerate(articles, start=1):
        filename = output_dir / f"article_{idx:03d}.txt"
        filename.write_text(article + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Split a combined FBD journal file into individual article files "
            "using hyphen-only lines as separators."
        )
    )
    parser.add_argument(
        "--input",
        default="src/test.fbd",
        help="Path to the combined FBD file (default: src/test.fbd).",
    )
    parser.add_argument(
        "--output",
        default="out/articles",
        help="Directory to save split articles (default: out/articles).",
    )

    args = parser.parse_args()

    source_path = Path(args.input)
    if not source_path.is_file():
        raise FileNotFoundError(f"Input file not found: {source_path}")

    text = source_path.read_text(encoding="utf-8")
    articles = split_articles(text)

    save_articles(articles, Path(args.output))

    print(f"Saved {len(articles)} articles to {args.output}")


if __name__ == "__main__":
    main()
