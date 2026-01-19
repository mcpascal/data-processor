"""Extract article abstracts from split article files.

Looks for abstract information in each `article_*.txt` file. Abstracts appear
after the `[摘要]` or `［摘要］` marker and before the `[关键词]` or `［关键词］` marker.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect abstract marker (support both full-width and half-width brackets)
# Allow leading whitespace (including full-width spaces)
ABSTRACT_PATTERN = re.compile(r"^\s*[\[［]摘要[\]］]\s*", re.MULTILINE)
# Pattern to detect keywords marker (stops collecting abstract)
# Allow leading whitespace (including full-width spaces)
KEYWORDS_PATTERN = re.compile(r"^\s*[\[［]关键词[\]］]", re.MULTILINE)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_abstract_from_text(text: str) -> str | None:
    """Extract abstract from article text."""
    # Find the abstract marker
    abstract_match = ABSTRACT_PATTERN.search(text)
    if not abstract_match:
        return None
    
    # Start from after the abstract marker
    start_pos = abstract_match.end()
    remaining = text[start_pos:]
    
    # Find the keywords marker to determine where abstract ends
    keywords_match = KEYWORDS_PATTERN.search(remaining)
    end_pos = keywords_match.start() if keywords_match else len(remaining)
    
    # Extract abstract content
    abstract_text = remaining[:end_pos].strip()
    
    if not abstract_text:
        return None
    
    # Normalize spaces
    return normalize_spaces(abstract_text)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, abstract or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    abstract = extract_abstract_from_text(text)
    return path.name, abstract


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract abstracts from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{abstract if abstract is not None else ''}" for name, abstract in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article abstracts from split article files. "
            "Abstracts appear after the '[摘要]' or '［摘要］' marker and before "
            "the '[关键词]' or '［关键词］' marker."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted abstracts as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} abstract records to {output_path}")
    else:
        for name, abstract in results:
            # Print abstract on separate line if it's long
            if abstract and len(abstract) > 100:
                print(f"{name}")
                print(f"{abstract}")
                print()
            else:
                print(f"{name}\t{abstract if abstract is not None else ''}")


if __name__ == "__main__":
    main()
