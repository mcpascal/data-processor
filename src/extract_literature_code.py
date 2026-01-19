"""Extract article literature codes from split article files.

Looks for literature code information in each `article_*.txt` file.
Literature codes appear after the `[文献标志码]` or `［文献标志码］` marker.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect literature code marker (support both full-width and half-width brackets)
# Allow leading whitespace (including full-width spaces)
LITERATURE_CODE_PATTERN = re.compile(r"^\s*[\[［]文献标志码[\]］]\s*([A-Za-z])", re.MULTILINE)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_literature_code_from_text(text: str) -> str | None:
    """Extract literature code from article text."""
    # Find the literature code marker and capture the code
    match = LITERATURE_CODE_PATTERN.search(text)
    if match:
        code = match.group(1).strip()
        return code.upper()  # Normalize to uppercase

    # Alternative: if the pattern above doesn't match, try a more flexible approach
    # Look for the marker and then extract the next non-whitespace character
    flexible_pattern = re.compile(r"[\[［]文献标志码[\]］]\s*([A-Za-z])", re.MULTILINE)
    flexible_match = flexible_pattern.search(text)
    if flexible_match:
        code = flexible_match.group(1).strip()
        return code.upper()

    return None


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, literature code or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    code = extract_literature_code_from_text(text)
    return path.name, code


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract literature codes from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{code if code is not None else ''}" for name, code in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article literature codes from split article files. "
            "Literature codes appear after the '[文献标志码]' or '［文献标志码］' marker."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted literature codes as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} literature code records to {output_path}")
    else:
        for name, code in results:
            print(f"{name}\t{code if code is not None else ''}")


if __name__ == "__main__":
    main()
