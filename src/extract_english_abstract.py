"""Extract article English abstracts from split article files.

Looks for English abstract information in each `article_*.txt` file. English
abstracts appear after the `[Abstract]` or `［Abstract］` marker and before
the `[Keywords]` or `［Keywords］` marker.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect English abstract marker (support both full-width and half-width brackets)
# Allow leading whitespace (including full-width spaces)
ENGLISH_ABSTRACT_PATTERN = re.compile(r"^\s*[\[［]Abstract[\]］]\s*", re.MULTILINE | re.IGNORECASE)
# Pattern to detect English keywords marker (stops collecting abstract)
# Allow leading whitespace (including full-width spaces)
ENGLISH_KEYWORDS_PATTERN = re.compile(r"^\s*[\[［]Keywords[\]］]", re.MULTILINE | re.IGNORECASE)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_english_abstract_from_text(text: str) -> str | None:
    """Extract English abstract from article text."""
    # Find the English abstract marker
    abstract_match = ENGLISH_ABSTRACT_PATTERN.search(text)
    if not abstract_match:
        return None

    # Start from after the abstract marker
    start_pos = abstract_match.end()
    remaining = text[start_pos:]

    # Find the English keywords marker to determine where abstract ends
    keywords_match = ENGLISH_KEYWORDS_PATTERN.search(remaining)
    end_pos = keywords_match.start() if keywords_match else len(remaining)

    # Extract abstract content
    abstract_text = remaining[:end_pos].strip()

    if not abstract_text:
        return None

    # Clean up: remove trailing empty lines but preserve internal formatting
    # Split into lines, remove trailing empty lines, then rejoin
    lines = abstract_text.split('\n')
    # Remove trailing empty lines
    while lines and not lines[-1].strip():
        lines.pop()

    if not lines:
        return None

    # Rejoin with spaces to normalize multi-line abstract
    abstract = ' '.join(line.strip() for line in lines if line.strip())

    # Normalize spaces
    return normalize_spaces(abstract)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, English abstract or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    abstract = extract_english_abstract_from_text(text)
    return path.name, abstract


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract English abstracts from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{abstract if abstract is not None else ''}" for name, abstract in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article English abstracts from split article files. "
            "English abstracts appear after the '[Abstract]' or '［Abstract］' marker and before "
            "the '[Keywords]' or '［Keywords］' marker."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted English abstracts as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} English abstract records to {output_path}")
    else:
        for name, abstract in results:
            # Print abstract on separate line if it's long
            if abstract and len(abstract) > 100:
                print(f"{name}")
                print(f"{abstract}")
                print()
            else:
                print(f"{name}\t{abstract if abstract is not None else ''}")


if __name__ == "__main__":
    main()
