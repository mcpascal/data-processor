"""Extract article English keywords from split article files.

Looks for English keyword information in each `article_*.txt` file. English
keywords appear after the `[Keywords]` or `［Keywords］` marker and before
the next section marker such as `[基金项目]`, `[作者简介]`, or empty line.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect English keywords marker (support both full-width and half-width brackets)
# Allow leading whitespace (including full-width spaces)
ENGLISH_KEYWORDS_PATTERN = re.compile(r"^\s*[\[［]Keywords[\]］]\s*", re.MULTILINE | re.IGNORECASE)
# Pattern to detect next section markers (stops collecting keywords)
# Common markers: 基金项目, 作者简介
NEXT_SECTION_PATTERN = re.compile(
    r"^\s*[\[［](?:基金项目|作者简介)[\]］]",
    re.MULTILINE
)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_english_keywords_from_text(text: str) -> str | None:
    """Extract English keywords from article text."""
    # Find the English keywords marker
    keywords_match = ENGLISH_KEYWORDS_PATTERN.search(text)
    if not keywords_match:
        return None

    # Start from after the keywords marker
    start_pos = keywords_match.end()
    remaining = text[start_pos:]

    # Find the next section marker to determine where keywords end
    next_section_match = NEXT_SECTION_PATTERN.search(remaining)
    if next_section_match:
        # Extract up to (but not including) the next section marker
        end_pos = next_section_match.start()
        # Find the start of the line containing the next section marker
        line_start = remaining.rfind('\n', 0, end_pos)
        if line_start != -1:
            end_pos = line_start
    else:
        # No next section marker found, look for other indicators
        # Pattern 1: Look for empty line(s) followed by Chinese text (indicating start of main text)
        # Chinese characters: \u4e00-\u9fa5
        chinese_text_pattern = re.compile(r'\n\s*\n\s*[\u4e00-\u9fa5]', re.MULTILINE)
        chinese_match = chinese_text_pattern.search(remaining)
        if chinese_match:
            # Extract up to the empty line(s) before Chinese text
            end_pos = chinese_match.start()
            # Find the start of the last empty line
            line_start = remaining.rfind('\n', 0, end_pos)
            if line_start != -1:
                end_pos = line_start
        else:
            # Pattern 2: Look for line starting with number and Chinese (like "1　对象与方法")
            numbered_section_pattern = re.compile(r'\n\s*\d+\s*[　\s]+[\u4e00-\u9fa5]', re.MULTILINE)
            numbered_match = numbered_section_pattern.search(remaining)
            if numbered_match:
                end_pos = numbered_match.start()
                line_start = remaining.rfind('\n', 0, end_pos)
                if line_start != -1:
                    end_pos = line_start
            else:
                # No clear indicator found, extract to end of text
                # But limit to reasonable length (e.g., 500 characters)
                # to avoid capturing too much if marker is missing
                end_pos = min(len(remaining), 500)

    # Extract keywords content
    keywords_text = remaining[:end_pos].strip()

    if not keywords_text:
        return None

    # Clean up: remove trailing empty lines but preserve internal formatting
    # Split into lines, remove trailing empty lines, then rejoin
    lines = keywords_text.split('\n')
    # Remove trailing empty lines
    while lines and not lines[-1].strip():
        lines.pop()

    if not lines:
        return None

    # Rejoin with spaces to normalize multi-line keywords
    keywords = ' '.join(line.strip() for line in lines if line.strip())

    # Normalize spaces
    return normalize_spaces(keywords)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, English keywords or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    keywords = extract_english_keywords_from_text(text)
    return path.name, keywords


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract English keywords from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{keywords if keywords is not None else ''}" for name, keywords in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article English keywords from split article files. "
            "English keywords appear after the '[Keywords]' or '［Keywords］' marker and before "
            "the next section marker such as '[基金项目]' or '[作者简介]'."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted English keywords as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} English keyword records to {output_path}")
    else:
        for name, keywords in results:
            print(f"{name}\t{keywords if keywords is not None else ''}")


if __name__ == "__main__":
    main()
