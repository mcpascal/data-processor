"""Split PDF file into individual article PDFs based on start and end pages.

Reads article start and end page information and splits the source PDF file
into individual article PDFs.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import List, Tuple

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    try:
        from PyPDF2 import PdfReader, PdfWriter
    except ImportError:
        import sys
        print("错误：未找到 pypdf 或 PyPDF2 库。", file=sys.stderr)
        print("", file=sys.stderr)
        print("请使用以下命令安装：", file=sys.stderr)
        print("  python3 -m pip install pypdf", file=sys.stderr)
        print("", file=sys.stderr)
        print("如果使用虚拟环境，请先激活虚拟环境再安装。", file=sys.stderr)
        print("如果仍有问题，请尝试：", file=sys.stderr)
        print("  python3 -m pip install --user pypdf", file=sys.stderr)
        sys.exit(1)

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
    match = re.search(r"-\s*(\d+)\s*$", article_number, re.MULTILINE)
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


def get_article_pages(articles_dir: Path) -> List[Tuple[str, int | None, int | None]]:
    """Get start and end pages for all articles.

    Returns a list of tuples: (article_filename, start_page, end_page)
    Pages are 1-indexed. None means the page couldn't be determined.
    """
    results = []
    files = sorted(articles_dir.glob("article_*.txt"))

    for file_path in files:
        text = file_path.read_text(encoding="utf-8", errors="ignore")

        start_page = extract_start_page_from_text(text)
        page_count = extract_page_count_from_text(text)
        end_page = calculate_end_page(start_page, page_count)

        # Convert to integers if possible
        start_int = int(start_page) if start_page and start_page.isdigit() else None
        end_int = int(end_page) if end_page and end_page.isdigit() else None

        results.append((file_path.name, start_int, end_int))

    return results


def split_pdf(
    pdf_path: Path,
    articles_dir: Path,
    output_dir: Path,
    skip_special: bool = True
) -> None:
    """Split PDF file into individual article PDFs.

    Args:
        pdf_path: Path to the source PDF file
        articles_dir: Directory containing article text files
        output_dir: Directory to save split PDFs
        skip_special: If True, skip articles with special page markers (like "封二")
    """
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")

    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)

    # Get article page information
    article_pages = get_article_pages(articles_dir)

    # Read the source PDF
    print(f"Reading PDF file: {pdf_path}")
    reader = PdfReader(str(pdf_path))
    total_pages = len(reader.pages)
    print(f"Total pages in PDF: {total_pages}")

    # Split each article
    success_count = 0
    skip_count = 0

    for article_name, start_page, end_page in article_pages:
        # Skip if start or end page is None (special markers or couldn't calculate)
        if start_page is None or end_page is None:
            if skip_special:
                print(f"Skipping {article_name}: start_page={start_page}, end_page={end_page}")
                skip_count += 1
                continue
            else:
                print(f"Warning: {article_name} has invalid pages, skipping")
                skip_count += 1
                continue

        # Convert 1-indexed pages to 0-indexed for PDF
        # PDF pages are 0-indexed, so page 803 becomes index 802
        start_idx = start_page - 1
        # end_page is inclusive, so page 807 becomes index 806
        # range() is exclusive of end, so we use end_page directly
        end_idx = end_page

        # Validate page indices
        if start_idx < 0 or end_idx > total_pages:
            print(f"Warning: {article_name} has invalid page range ({start_page}-{end_page}), skipping")
            skip_count += 1
            continue

        if start_idx >= end_idx:
            print(f"Warning: {article_name} has invalid page range (start >= end), skipping")
            skip_count += 1
            continue

        # Create output PDF
        # range(start_idx, end_idx) is exclusive of end_idx, so we use end_idx + 1
        # to include the end page (since end_page is inclusive)
        writer = PdfWriter()
        for page_num in range(start_idx, end_idx + 1):
            if page_num < total_pages:
                writer.add_page(reader.pages[page_num])

        # Generate output filename
        article_num = article_name.replace("article_", "").replace(".txt", "")
        output_filename = f"article_{article_num}.pdf"
        output_path = output_dir / output_filename

        # Write PDF
        with open(output_path, "wb") as output_file:
            writer.write(output_file)

        print(f"Extracted {article_name}: pages {start_page}-{end_page} -> {output_filename}")
        success_count += 1

    print(f"\nSummary: {success_count} articles extracted, {skip_count} articles skipped")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Split PDF file into individual article PDFs based on start and end pages. "
            "Page information is extracted from article text files."
        )
    )
    parser.add_argument(
        "--pdf",
        default="src/test.pdf",
        help="Path to the source PDF file (default: src/test.pdf).",
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        default="out/pdfs",
        help="Directory to save split PDFs (default: out/pdfs).",
    )
    parser.add_argument(
        "--skip-special",
        action="store_true",
        default=True,
        help="Skip articles with special page markers like '封二' (default: True).",
    )
    args = parser.parse_args()

    pdf_path = Path(args.pdf)
    articles_dir = Path(args.articles)
    output_dir = Path(args.output)

    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    split_pdf(pdf_path, articles_dir, output_dir, skip_special=args.skip_special)


if __name__ == "__main__":
    main()
