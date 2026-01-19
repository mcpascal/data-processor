"""Extract article numbers from split article files.

Looks for lines containing `文章编号：` and `DOI：` in each `article_*.txt` file,
extracts the content between them, and prints (or saves) the filename and
extracted number (with extra spaces removed).
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Match content between "文章编号：" and "DOI："
NUMBER_PATTERN = re.compile(r"文章编号：(.+?)DOI：", re.DOTALL)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, number or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    match = NUMBER_PATTERN.search(text)
    if match:
        number = normalize_spaces(match.group(1))
        return path.name, number
    return path.name, None


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract numbers from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{num if num is not None else ''}" for name, num in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article numbers (content between '文章编号：' and 'DOI：') "
            "from split article files, with extra spaces removed."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted numbers as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
    else:
        for name, num in results:
            print(f"{name}\t{num}")


if __name__ == "__main__":
    main()
