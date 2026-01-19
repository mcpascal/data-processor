"""Extract article classification numbers from split article files.

Looks for classification number information in each `article_*.txt` file. 
Classification numbers appear after the `[中图分类号]` or `［中图分类号］` marker 
and before the `[文献标志码]` or `［文献标志码］` marker.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect classification marker (support both full-width and half-width brackets)
# Allow leading whitespace (including full-width spaces)
CLASSIFICATION_PATTERN = re.compile(r"^\s*[\[［]中图分类号[\]］]\s*", re.MULTILINE)
# Pattern to detect document code marker (stops collecting classification)
DOCUMENT_CODE_PATTERN = re.compile(r"[\[［]文献标志码[\]］]", re.MULTILINE)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_classification_from_text(text: str) -> str | None:
    """Extract classification number from article text."""
    # Find the classification marker
    classification_match = CLASSIFICATION_PATTERN.search(text)
    if not classification_match:
        return None
    
    # Start from after the classification marker
    start_pos = classification_match.end()
    remaining = text[start_pos:]
    
    # Find the document code marker to determine where classification ends
    document_code_match = DOCUMENT_CODE_PATTERN.search(remaining)
    end_pos = document_code_match.start() if document_code_match else len(remaining)
    
    # Extract classification content
    classification_text = remaining[:end_pos].strip()
    
    if not classification_text:
        return None
    
    # Normalize spaces
    return normalize_spaces(classification_text)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, classification or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    classification = extract_classification_from_text(text)
    return path.name, classification


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract classification numbers from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{classification if classification is not None else ''}" for name, classification in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article classification numbers from split article files. "
            "Classification numbers appear after the '[中图分类号]' or '［中图分类号］' marker "
            "and before the '[文献标志码]' or '［文献标志码］' marker."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted classification numbers as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} classification records to {output_path}")
    else:
        for name, classification in results:
            print(f"{name}\t{classification if classification is not None else ''}")


if __name__ == "__main__":
    main()
