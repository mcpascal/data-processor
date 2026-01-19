"""Extract article end page numbers from split article files.

Calculates end pages from start pages and page counts found in article numbers.
End page = start page + page count - 1
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to match page count in article number: " - 05" or " - 5" at the end
PAGE_COUNT_PATTERN = re.compile(r"-\s*(\d+)\s*$", re.MULTILINE)
# Pattern to match start page: "P" followed by digits
START_PAGE_PATTERN = re.compile(r"^P(\d+)", re.MULTILINE)
# Pattern to match special page markers like "封二", "封三", etc.
SPECIAL_PAGE_PATTERN = re.compile(r"^(封[一二三四五六七八九十\d]+)", re.MULTILINE)


def extract_start_page_from_text(text: str) -> str | None:
    """Extract start page from article text."""
    beginning = text[:200]
    
    # Try to match special format like "封二" at the beginning
    match = SPECIAL_PAGE_PATTERN.search(beginning)
    if match:
        return match.group(1)
    
    # Try to match standard format: "P" followed by digits at the beginning
    match = START_PAGE_PATTERN.search(beginning)
    if match:
        return match.group(1)
    
    # Fallback: search the entire text for standard format
    match = START_PAGE_PATTERN.search(text)
    if match:
        return match.group(1)
    
    return None


def extract_page_count_from_text(text: str) -> int | None:
    """Extract page count from article number in text."""
    # Find article number line
    number_match = re.search(r"文章编号：(.+?)DOI：", text, re.DOTALL)
    if not number_match:
        return None
    
    article_number = number_match.group(1).strip()
    
    # Extract page count from the end of article number (format: " - 05" or " - 5")
    match = PAGE_COUNT_PATTERN.search(article_number)
    if match:
        try:
            return int(match.group(1))
        except ValueError:
            return None
    
    return None


def calculate_end_page(start_page: str | None, page_count: int | None) -> str | None:
    """Calculate end page from start page and page count."""
    if start_page is None or page_count is None:
        return None
    
    # If start page is a special marker like "封二", return None (can't calculate)
    if not start_page.isdigit():
        return None
    
    try:
        start = int(start_page)
        end = start + page_count - 1
        return str(end)
    except ValueError:
        return None


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, end_page or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    
    start_page = extract_start_page_from_text(text)
    page_count = extract_page_count_from_text(text)
    end_page = calculate_end_page(start_page, page_count)
    
    return path.name, end_page


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract end pages from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{page if page is not None else ''}" for name, page in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article end page numbers from split article files. "
            "End pages are calculated from start pages and page counts found in article numbers. "
            "End page = start page + page count - 1"
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted end pages as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} end page records to {output_path}")
    else:
        for name, page in results:
            print(f"{name}\t{page if page is not None else ''}")


if __name__ == "__main__":
    main()
