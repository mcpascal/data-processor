"""Extract article English titles from split article files.

Looks for English titles in each `article_*.txt` file. English titles appear
after the `[关键词]` or `[中图分类号]` marker and before the `[Abstract]` or
`［Abstract］` marker. English titles are typically followed by author names
(in uppercase) and affiliation information.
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
# Pattern to detect abstract marker (stops collecting English title)
ABSTRACT_PATTERN = re.compile(r"^\s*[\[［]Abstract[\]］]", re.MULTILINE)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_english_title_from_text(text: str) -> str | None:
    """Extract English title from article text."""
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

    # Find the abstract marker to determine where English title ends
    abstract_match = ABSTRACT_PATTERN.search(remaining)
    if not abstract_match:
        return None

    # Extract up to (but not including) the abstract marker
    end_pos = abstract_match.start()

    # Find the start of the line containing the abstract marker
    line_start = remaining.rfind('\n', 0, end_pos)
    if line_start != -1:
        end_pos = line_start

    # Extract English title content
    english_title_text = remaining[:end_pos].strip()

    if not english_title_text:
        return None

    # Clean up: remove trailing empty lines
    lines = english_title_text.split('\n')
    # Remove trailing empty lines
    while lines and not lines[-1].strip():
        lines.pop()

    if not lines:
        return None

    # Join lines and extract the title part
    # English title is typically followed by author names (all caps) and affiliation
    # We want to extract just the title, not the author/affiliation part
    full_text = ' '.join(line.strip() for line in lines if line.strip())

    # Try to separate title from author/affiliation
    # Author names are typically all caps (like "YANG Jie, WANG Xin")
    # Title typically ends with a word, then space (possibly full-width space), then all-caps author name
    # Author names may have superscript numbers (like "GAO Qing1")

    # Pattern 1: Look for full-width space (　) followed by all-caps (author names)
    # This is a strong indicator of title/author boundary
    fullwidth_space_pattern = r'([^\s　]+)\s*　\s*([A-Z]{2,4}(?:\d+)?(?:\s+[A-Z][a-z]+(?:\d+)?)*(?:,\s+[A-Z]{2,4}(?:\d+)?(?:\s+[A-Z][a-z]+(?:\d+)?)*)*)'
    author_match = re.search(fullwidth_space_pattern, full_text)
    if author_match:
        title = full_text[:author_match.start() + len(author_match.group(1))].strip()
    else:
        # Pattern 2: Look for regular space followed by all-caps word (2-4 letters) which is likely author surname
        # This should be after title text (which typically has lowercase letters or proper nouns)
        # Author names may have numbers: "GAO Qing1"
        author_pattern1 = r'([a-z]|[A-Z][a-z])\s+([A-Z]{2,4}(?:\d+)?(?:\s+[A-Z][a-z]+(?:\d+)?)*(?:,\s+[A-Z]{2,4}(?:\d+)?(?:\s+[A-Z][a-z]+(?:\d+)?)*)*)'
        author_match = re.search(author_pattern1, full_text)
        if author_match:
            # Check if this looks like author names (not an acronym in title)
            # If followed by comma, period, space+allcaps, or dot+number (affiliation), it's likely authors
            match_end = author_match.end()
            after_match = full_text[match_end:match_end+10] if match_end < len(full_text) else ""

            # If followed by period, comma, space+allcaps, dot+number (affiliation), or full-width space, it's likely authors
            if re.match(r'[.,\s　]', after_match) or re.match(r'\d+\.', after_match):
                # Extract title up to author names (include the word before space)
                title = full_text[:author_match.start() + len(author_match.group(1))].strip()
            else:
                # Might be an acronym in title, try other patterns
                author_match = None

        # Pattern 3: Look for period followed by all-caps (author names start)
        if not author_match:
            author_pattern2 = r'\.\s+([A-Z]{2,4}(?:\d+)?(?:\s+[A-Z][a-z]+(?:\d+)?)*(?:,\s+[A-Z]{2,4}(?:\d+)?(?:\s+[A-Z][a-z]+(?:\d+)?)*)*)'
            author_match = re.search(author_pattern2, full_text)
            if author_match:
                title = full_text[:author_match.start()].strip()

        # Pattern 4: Look for all-caps pattern ending with period (author names with period)
        if not author_match:
            author_pattern3 = r'\s+([A-Z]{2,4}(?:\d+)?(?:\s+[A-Z][a-z]+(?:\d+)?)*(?:,\s+[A-Z]{2,4}(?:\d+)?(?:\s+[A-Z][a-z]+(?:\d+)?)*)*)\.'
            author_match = re.search(author_pattern3, full_text)
            if author_match:
                title = full_text[:author_match.start()].strip()

        # If no pattern matched, return the whole text
        if not author_match:
            title = full_text

    # Normalize spaces
    return normalize_spaces(title)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, English title or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    title = extract_english_title_from_text(text)
    return path.name, title


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract English titles from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{title if title is not None else ''}" for name, title in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article English titles from split article files. "
            "English titles appear after the '[关键词]' or '[中图分类号]' marker "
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
        help="Optional path to save the extracted English titles as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} English title records to {output_path}")
    else:
        for name, title in results:
            print(f"{name}\t{title if title is not None else ''}")


if __name__ == "__main__":
    main()
