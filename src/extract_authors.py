"""Extract article authors from split article files.

Looks for author information in each `article_*.txt` file. Authors appear after
the title and before the institution line (starting with numbers) or `[摘要]` marker.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Match content between "文章编号：...DOI：" and author/abstract
NUMBER_PATTERN = re.compile(r"文章编号：.+?DOI：", re.DOTALL)
# Pattern to detect author line (Chinese names, possibly with numbers and commas)
# Examples: "杨婕，王欣", "朱文迪1，王欣2", "高青1，叶茜雯1，刘家起1"
AUTHOR_PATTERN = re.compile(
    r"^[\u4e00-\u9fa5]{2,4}(?:\d+)?(?:\s*[，、,]\s*[\u4e00-\u9fa5]{2,4}(?:\d+)?)+|^[\u4e00-\u9fa5]{2,4}(?:\d+)?(?:\s*[，、,]\s*[\u4e00-\u9fa5]{2,4}(?:\d+)?)*[\u4e00-\u9fa5]{2,4}(?:\d+)?",
    re.MULTILINE
)
# Pattern to detect abstract marker (support both full-width and half-width brackets)
ABSTRACT_PATTERN = re.compile(r"^[\[［]摘要[\]］]", re.MULTILINE)
# Pattern to detect institution line (starts with number and dot, like "1.南京医科大学...")
INSTITUTION_PATTERN = re.compile(r"^\d+\.", re.MULTILINE)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def is_author_line(line: str) -> bool:
    """Check if a line looks like an author line."""
    stripped = line.strip()
    if not stripped:
        return False
    
    # Check for author pattern (Chinese names with commas)
    if AUTHOR_PATTERN.match(stripped):
        # Make sure it's not an institution line
        if INSTITUTION_PATTERN.match(stripped):
            return False
        # Make sure it contains Chinese characters (names)
        if re.search(r"[\u4e00-\u9fa5]{2,}", stripped):
            return True
    
    return False


def extract_author_from_text(text: str) -> str | None:
    """Extract author information from article text."""
    # Find the position after "文章编号：...DOI：" line
    number_match = NUMBER_PATTERN.search(text)
    if not number_match:
        return None
    
    # Find the end of the line containing the number
    match_end = number_match.end()
    line_end = text.find('\n', match_end)
    if line_end == -1:
        line_end = len(text)
    
    # Start from the next line after the number line
    start_pos = line_end + 1 if line_end < len(text) else len(text)
    remaining = text[start_pos:]
    
    # Split into lines and process
    lines = remaining.splitlines()
    
    # Track if we've seen title content (to skip title lines)
    seen_title_content = False
    
    # Find the author line (after skipping title lines)
    for line in lines:
        stripped = line.strip()
        
        # Skip empty lines
        if not stripped:
            continue
        
        # Skip lines that look like DOI continuation
        if re.match(r'^\d+\.', stripped) and 'cnki' in stripped.lower():
            continue
        
        # Skip if it's an abstract marker
        if ABSTRACT_PATTERN.match(stripped):
            break
        
        # If we hit an institution line (starts with number and dot), check if previous line was author
        if INSTITUTION_PATTERN.match(stripped):
            # We've passed the author section, return None if we didn't find author
            break
        
        # Check if this is an author line
        # Author line should have Chinese names with commas, and not be too long (title can be long)
        if is_author_line(stripped):
            # Additional check: author lines are typically shorter and contain comma-separated names
            # Title lines might also match pattern but are usually longer
            if '，' in stripped or '、' in stripped or ',' in stripped:
                # This looks like an author line (has separators)
                return normalize_spaces(stripped)
            # If it's a single name without separators, it might still be author if it's short
            elif len(stripped) <= 10 and re.match(r'^[\u4e00-\u9fa5]{2,4}(?:\d+)?$', stripped):
                return normalize_spaces(stripped)
        
        # If we see content that's not author/institution/abstract, it's likely title
        if stripped and not is_author_line(stripped):
            seen_title_content = True
    
    return None


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, author or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    author = extract_author_from_text(text)
    return path.name, author


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract authors from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{author if author is not None else ''}" for name, author in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article authors from split article files. "
            "Authors appear after the title and before the institution line "
            "or '[摘要]' marker."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted authors as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} author records to {output_path}")
    else:
        for name, author in results:
            print(f"{name}\t{author if author is not None else ''}")


if __name__ == "__main__":
    main()
