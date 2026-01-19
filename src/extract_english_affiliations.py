"""Extract article English author affiliations from split article files.

Looks for English author affiliation information in each `article_*.txt` file.
English affiliations appear after the English author names (after the period)
and before the `[Abstract]` or `［Abstract］` marker. The format is typically:
author names + period + affiliation information.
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
# Pattern to detect abstract marker (stops collecting affiliation information)
ABSTRACT_PATTERN = re.compile(r"^\s*[\[［]Abstract[\]］]", re.MULTILINE | re.IGNORECASE)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_english_affiliations_from_text(text: str) -> str | None:
    """Extract English author affiliations from article text."""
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

    # Find the abstract marker to determine where affiliation information ends
    abstract_match = ABSTRACT_PATTERN.search(remaining)
    if not abstract_match:
        return None

    # Extract up to (but not including) the abstract marker
    end_pos = abstract_match.start()

    # Find the start of the line containing the abstract marker
    line_start = remaining.rfind('\n', 0, end_pos)
    if line_start != -1:
        end_pos = line_start

    # Extract the line containing English title, authors, and affiliations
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

    # Extract affiliation information from the line
    # Format: English title + (full-width space or regular space) + author names + period + affiliation
    # Affiliation starts after the period following author names
    # Affiliation format can be:
    # 1. Simple: author names. affiliation
    # 2. Complex: author names (with numbers). 1. affiliation1; 2. affiliation2

    # Author name pattern: All-caps surname (2-4 letters) + optional numbers + space + Capitalized given name + optional numbers
    # Can have multiple numbers like "ZHANG Xiyan1,2"
    author_name_pattern = r'[A-Z]{2,4}(?:\d+(?:,\d+)*)?\s+[A-Z][a-z]+(?:\d+(?:,\d+)*)?'

    # Pattern 1: Look for full-width space (　) followed by author names, then period, then affiliation
    fullwidth_pattern = rf'　\s*({author_name_pattern}(?:\s*,\s*{author_name_pattern})*\.\s*(.+))'
    fullwidth_match = re.search(fullwidth_pattern, full_text)
    if fullwidth_match:
        affiliation_info = fullwidth_match.group(2).strip()
        if affiliation_info:
            return normalize_spaces(affiliation_info)

    # Pattern 2: Look for author names pattern followed by period, then affiliation
    # Look for pattern where title word (ending with lowercase or proper case) is followed by space and all-caps author name
    author_pattern = rf'([a-z]|[A-Z][a-z])\s+({author_name_pattern}(?:\s*,\s*{author_name_pattern})*\.\s*(.+))'
    author_match = re.search(author_pattern, full_text)

    if author_match:
        # Extract affiliation information (after the period)
        affiliation_info = author_match.group(3).strip()
        if affiliation_info:
            # Normalize spaces
            return normalize_spaces(affiliation_info)

    # Pattern 3: Direct match for author names pattern (if title doesn't end with lowercase)
    direct_pattern = rf'({author_name_pattern}(?:\s*,\s*{author_name_pattern})*\.\s*(.+))'
    direct_match = re.search(direct_pattern, full_text)
    if direct_match:
        affiliation_info = direct_match.group(2).strip()
        if affiliation_info:
            return normalize_spaces(affiliation_info)

    return None


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, English affiliations or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    affiliations = extract_english_affiliations_from_text(text)
    return path.name, affiliations


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract English author affiliations from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{affiliations if affiliations is not None else ''}" for name, affiliations in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article English author affiliations from split article files. "
            "English affiliations appear after the English author names (after the period) "
            "and before the '[Abstract]' or '［Abstract］' marker."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted English affiliations as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} English affiliation records to {output_path}")
    else:
        for name, affiliations in results:
            print(f"{name}\t{affiliations if affiliations is not None else ''}")


if __name__ == "__main__":
    main()
