"""Extract article English authors from split article files.

Looks for English author information in each `article_*.txt` file. English
authors appear after the English title and before the `[Abstract]` or
`［Abstract］` marker. The format is typically: English title + full-width
space + author names (all caps) + period + affiliation information.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect keywords or classification marker (start searching after this)
# Support both full-width and half-width brackets
KEYWORDS_PATTERN = re.compile(r"^\s*[\[［]关键词[\]］]", re.MULTILINE)
CLASSIFICATION_PATTERN = re.compile(r"^\s*[\[［]中图分类号[\]］]", re.MULTILINE)
# Pattern to detect abstract marker (stops collecting author information)
ABSTRACT_PATTERN = re.compile(r"^\s*[\[［]Abstract[\]］]", re.MULTILINE | re.IGNORECASE)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_english_authors_from_text(text: str) -> str | None:
    """Extract English authors from article text."""
    # Find the position after keywords or classification marker
    # Try keywords first, then classification
    keywords_match = KEYWORDS_PATTERN.search(text)
    classification_match = CLASSIFICATION_PATTERN.search(text)

    # Use the later match (more likely to be closer to English title)
    start_match = None
    if keywords_match and classification_match:
        start_match = keywords_match if keywords_match.end() > classification_match.end() else classification_match
    elif keywords_match:
        start_match = keywords_match
    elif classification_match:
        start_match = classification_match

    if not start_match:
        return None

    # Find the end of the line containing the marker
    match_end = start_match.end()
    line_end = text.find('\n', match_end)
    if line_end == -1:
        line_end = len(text)

    # Start from the next line after the marker
    start_pos = line_end + 1 if line_end < len(text) else len(text)
    remaining = text[start_pos:]

    # Find the abstract marker to determine where author information ends
    abstract_match = ABSTRACT_PATTERN.search(remaining)
    if not abstract_match:
        return None

    # Extract up to (but not including) the abstract marker
    end_pos = abstract_match.start()

    # Find the start of the line containing the abstract marker
    line_start = remaining.rfind('\n', 0, end_pos)
    if line_start != -1:
        end_pos = line_start

    # Extract the line containing English title and authors
    author_line = remaining[:end_pos].strip()

    if not author_line:
        return None

    # Clean up: remove trailing empty lines
    lines = author_line.split('\n')
    # Remove trailing empty lines
    while lines and not lines[-1].strip():
        lines.pop()

    if not lines:
        return None

    # Join lines
    full_text = ' '.join(line.strip() for line in lines if line.strip())

    # Extract author names from the line (excluding affiliation)
    # Format: English title + full-width space (　) + author names + period + affiliation
    # Or: English title + space + author names + period + affiliation
    # We want to extract only the author names part (before the period)

    # Pattern 1: Look for full-width space (　) followed by content until period
    # This is a strong indicator of title/author boundary
    fullwidth_match = re.search(r'　\s*([^\.]+)\.', full_text)
    if fullwidth_match:
        potential_authors = fullwidth_match.group(1).strip()
        # Verify this looks like author names (contains all-caps pattern)
        if re.search(r'[A-Z]{2,4}\s+[A-Z][a-z]', potential_authors):
            return normalize_spaces(potential_authors)

    # Pattern 2: Look for author names pattern followed by period
    # Author names: All-caps surname (2-4 letters) + space + Capitalized given name
    # Find the first occurrence of this pattern and extract until the period
    author_start_pattern = r'([a-z]|[A-Z][a-z])\s+([A-Z]{2,4}(?:\d+(?:,\d+)*)?\s+[A-Z][a-z]+(?:\d+(?:,\d+)*)?)'
    author_start_match = re.search(author_start_pattern, full_text)

    if author_start_match:
        # Find the period after the author names
        start_pos = author_start_match.start() + len(author_start_match.group(1))
        remaining = full_text[start_pos:]
        period_pos = remaining.find('.')
        if period_pos != -1:
            author_names = remaining[:period_pos].strip()
            # Verify this looks like author names
            if re.search(r'[A-Z]{2,4}\s+[A-Z][a-z]', author_names):
                return normalize_spaces(author_names)

    # Pattern 3: Direct match for author names ending with period
    # Look for pattern: all-caps word + space + capitalized word, followed by period
    direct_pattern = r'([A-Z]{2,4}(?:\d+(?:,\d+)*)?\s+[A-Z][a-z]+(?:\d+(?:,\d+)*)?(?:\s*,\s*[A-Z]{2,4}(?:\d+(?:,\d+)*)?\s+[A-Z][a-z]+(?:\d+(?:,\d+)*)?)*)\.'
    direct_match = re.search(direct_pattern, full_text)
    if direct_match:
        author_names = direct_match.group(1).strip()
        if author_names:
            return normalize_spaces(author_names)

    return None


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, English authors or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    authors = extract_english_authors_from_text(text)
    return path.name, authors


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract English authors from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{authors if authors is not None else ''}" for name, authors in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article English authors from split article files. "
            "English authors appear after the English title and before the "
            "'[Abstract]' or '［Abstract］' marker."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted English authors as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} English author records to {output_path}")
    else:
        for name, authors in results:
            print(f"{name}\t{authors if authors is not None else ''}")


if __name__ == "__main__":
    main()
