"""Extract article categories from split article files.

Looks for category information in each `article_*.txt` file. Categories appear
at the beginning of articles, typically between the page number and the article
number line, formatted as "· 栏目名称 ·".
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to match category line with dots: "· 栏目名称 ·"
CATEGORY_WITH_DOTS_PATTERN = re.compile(r"^·\s*([^·]+?)\s*·", re.MULTILINE)
# Pattern to match category line without dots (standalone line with Chinese text)
CATEGORY_WITHOUT_DOTS_PATTERN = re.compile(r"^([\u4e00-\u9fa5][\u4e00-\u9fa5\s]+)$", re.MULTILINE)
# Pattern to detect article number line (stops searching after this)
NUMBER_PATTERN = re.compile(r"文章编号：", re.MULTILINE)
# Pattern to detect page number (starts with P followed by digits)
PAGE_PATTERN = re.compile(r"^P\d+", re.MULTILINE)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_category_from_text(text: str) -> str | None:
    """Extract category from article text."""
    # Find the article number line to limit search range
    number_match = NUMBER_PATTERN.search(text)
    search_end = number_match.start() if number_match else len(text)
    
    # Search for category pattern before the article number line
    search_text = text[:search_end]
    
    # First try to match category with dots: "· 栏目名称 ·"
    match = CATEGORY_WITH_DOTS_PATTERN.search(search_text)
    if match:
        category = match.group(1).strip()
        return normalize_spaces(category)
    
    # If not found, try to match category without dots (standalone line)
    # Look for lines between page number and article number
    lines = search_text.splitlines()
    found_page = False
    
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        
        # Check if we've seen the page number
        if PAGE_PATTERN.match(stripped):
            found_page = True
            continue
        
        # After page number, look for a standalone line with Chinese text
        if found_page:
            # Check if it's a category line (contains Chinese, not too long, not article number)
            if CATEGORY_WITHOUT_DOTS_PATTERN.match(stripped):
                # Make sure it's not too long (categories are usually short)
                if len(stripped) <= 30 and not NUMBER_PATTERN.search(stripped):
                    return normalize_spaces(stripped)
    
    return None


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, category or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    category = extract_category_from_text(text)
    return path.name, category


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract categories from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{category if category is not None else ''}" for name, category in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article categories from split article files. "
            "Categories appear at the beginning of articles, formatted as "
            "'· 栏目名称 ·'."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted categories as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} category records to {output_path}")
    else:
        for name, category in results:
            print(f"{name}\t{category if category is not None else ''}")


if __name__ == "__main__":
    main()
