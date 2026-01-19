"""Extract article keywords from split article files.

Looks for keyword information in each `article_*.txt` file. Keywords appear
after the `[关键词]` or `［关键词］` marker and before the `[中图分类号]` or `［中图分类号］` marker.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect keywords marker (support both full-width and half-width brackets)
# Allow leading whitespace (including full-width spaces)
KEYWORDS_PATTERN = re.compile(r"^\s*[\[［]关键词[\]］]\s*", re.MULTILINE)
# Pattern to detect classification marker (stops collecting keywords)
CLASSIFICATION_PATTERN = re.compile(r"^\s*[\[［]中图分类号[\]］]", re.MULTILINE)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_keywords_from_text(text: str) -> str | None:
    """Extract keywords from article text."""
    # Find the keywords marker
    keywords_match = KEYWORDS_PATTERN.search(text)
    if not keywords_match:
        return None
    
    # Start from after the keywords marker
    start_pos = keywords_match.end()
    remaining = text[start_pos:]
    
    # Find the classification marker to determine where keywords end
    classification_match = CLASSIFICATION_PATTERN.search(remaining)
    end_pos = classification_match.start() if classification_match else len(remaining)
    
    # Extract keywords content
    keywords_text = remaining[:end_pos].strip()
    
    if not keywords_text:
        return None
    
    # Normalize spaces
    return normalize_spaces(keywords_text)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, keywords or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    keywords = extract_keywords_from_text(text)
    return path.name, keywords


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract keywords from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{keywords if keywords is not None else ''}" for name, keywords in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article keywords from split article files. "
            "Keywords appear after the '[关键词]' or '［关键词］' marker and before "
            "the '[中图分类号]' or '［中图分类号］' marker."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted keywords as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} keyword records to {output_path}")
    else:
        for name, keywords in results:
            print(f"{name}\t{keywords if keywords is not None else ''}")


if __name__ == "__main__":
    main()
