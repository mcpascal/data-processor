"""Extract article corresponding author information from split article files.

Looks for corresponding author information in each `article_*.txt` file.
Corresponding author appears after the `[通信作者]`, `［通信作者］`, `[通讯作者]`,
or `［通讯作者］` marker and before the next marker such as `[收稿日期]`.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect corresponding author marker (support both full-width and half-width brackets)
# Support both 通信作者 and 通讯作者
# Allow leading whitespace (including full-width spaces)
CORRESPONDING_AUTHOR_PATTERN = re.compile(
    r"^\s*[\[［](?:通信作者|通讯作者)[\]］]\s*",
    re.MULTILINE
)
# Pattern to detect next section markers (stops collecting corresponding author)
# Common markers: 收稿日期
NEXT_SECTION_PATTERN = re.compile(
    r"^\s*[\[［]收稿日期[\]］]",
    re.MULTILINE
)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_corresponding_author_from_text(text: str) -> str | None:
    """Extract corresponding author information from article text."""
    # Find the corresponding author marker
    author_match = CORRESPONDING_AUTHOR_PATTERN.search(text)
    if not author_match:
        return None

    # Start from after the corresponding author marker
    start_pos = author_match.end()
    remaining = text[start_pos:]

    # Find the next section marker to determine where corresponding author ends
    next_section_match = NEXT_SECTION_PATTERN.search(remaining)
    if next_section_match:
        # Extract up to (but not including) the next section marker
        end_pos = next_section_match.start()
        # Find the start of the line containing the next section marker
        line_start = remaining.rfind('\n', 0, end_pos)
        if line_start != -1:
            end_pos = line_start
    else:
        # No next section marker found, extract to end of text
        # But limit to reasonable length (e.g., 500 characters)
        # to avoid capturing too much if marker is missing
        end_pos = min(len(remaining), 500)

    # Extract corresponding author content
    author_text = remaining[:end_pos].strip()

    if not author_text:
        return None

    # Clean up: remove trailing empty lines but preserve internal formatting
    # Split into lines, remove trailing empty lines, then rejoin
    lines = author_text.split('\n')
    # Remove trailing empty lines
    while lines and not lines[-1].strip():
        lines.pop()

    if not lines:
        return None

    # Rejoin with spaces to normalize multi-line corresponding author
    # But preserve structure if it contains line breaks that are meaningful
    author = ' '.join(line.strip() for line in lines if line.strip())

    # Normalize spaces
    return normalize_spaces(author)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, corresponding author or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    author = extract_corresponding_author_from_text(text)
    return path.name, author


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract corresponding author information from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{author if author is not None else ''}" for name, author in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article corresponding author information from split article files. "
            "Corresponding author appears after the '[通信作者]', '［通信作者］', '[通讯作者]', "
            "or '［通讯作者］' marker and before the next section marker such as '[收稿日期]'."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted corresponding author as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} corresponding author records to {output_path}")
    else:
        for name, author in results:
            print(f"{name}\t{author if author is not None else ''}")


if __name__ == "__main__":
    main()
