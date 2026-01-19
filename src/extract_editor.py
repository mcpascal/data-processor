"""Extract article editor information from split article files.

Looks for editor information in each `article_*.txt` file. Editor appears
after the `[编辑]` or `［编辑］` marker, typically at the end of the article
after the references section.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect editor marker (support both full-width and half-width brackets)
# Allow leading whitespace (including full-width spaces)
EDITOR_PATTERN = re.compile(r"^\s*[\[［]编辑[\]］]\s*([^\n]+)", re.MULTILINE)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_editor_from_text(text: str) -> str | None:
    """Extract editor information from article text."""
    # Find the editor marker
    editor_match = EDITOR_PATTERN.search(text)
    if not editor_match:
        return None

    # Extract editor name (content after the marker on the same line)
    editor_name = editor_match.group(1).strip()

    if not editor_name:
        return None

    # Normalize spaces
    return normalize_spaces(editor_name)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, editor or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    editor = extract_editor_from_text(text)
    return path.name, editor


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract editor information from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{editor if editor is not None else ''}" for name, editor in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article editor information from split article files. "
            "Editor appears after the '[编辑]' or '［编辑］' marker, typically "
            "at the end of the article after the references section."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted editor information as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} editor records to {output_path}")
    else:
        for name, editor in results:
            print(f"{name}\t{editor if editor is not None else ''}")


if __name__ == "__main__":
    main()
