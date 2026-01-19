"""Extract article received dates from split article files.

Looks for received date information in each `article_*.txt` file. Received dates
appear after the `[收稿日期]` or `［收稿日期］` marker. The date format is
typically YYYY-MM-DD.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect received date marker (support both full-width and half-width brackets)
# Allow leading whitespace (including full-width spaces)
# Capture the date after the marker
RECEIVED_DATE_PATTERN = re.compile(
    r"^\s*[\[［]收稿日期[\]］]\s*(\d{4}[-/]\d{1,2}[-/]\d{1,2})",
    re.MULTILINE
)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_received_date_from_text(text: str) -> str | None:
    """Extract received date from article text."""
    # Find the received date marker and capture the date
    match = RECEIVED_DATE_PATTERN.search(text)
    if match:
        date = match.group(1).strip()
        # Normalize date format: convert / to - if needed
        date = date.replace('/', '-')
        # Ensure consistent format YYYY-MM-DD (pad single digits)
        parts = date.split('-')
        if len(parts) == 3:
            year, month, day = parts
            # Pad month and day to 2 digits if needed
            month = month.zfill(2)
            day = day.zfill(2)
            return f"{year}-{month}-{day}"
        return date

    return None


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, received date or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    date = extract_received_date_from_text(text)
    return path.name, date


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract received dates from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{date if date is not None else ''}" for name, date in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article received dates from split article files. "
            "Received dates appear after the '[收稿日期]' or '［收稿日期］' marker. "
            "The date format is typically YYYY-MM-DD."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted received dates as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} received date records to {output_path}")
    else:
        for name, date in results:
            print(f"{name}\t{date if date is not None else ''}")


if __name__ == "__main__":
    main()
