"""Extract article titles from split article files.

Looks for titles in each `article_*.txt` file. The title appears after the
`文章编号：...DOI：` line and before the author line or `[摘要]` marker.
Titles may span multiple lines.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Match content between "文章编号：...DOI：" and author/abstract
NUMBER_PATTERN = re.compile(r"文章编号：.+?DOI：", re.DOTALL)
# Pattern to detect author line (Chinese names, possibly with numbers and commas)
# Examples: "杨婕，王欣", "朱文迪1，王欣2", "高青1，叶茜雯1"
AUTHOR_PATTERN = re.compile(
    r"^[\u4e00-\u9fa5]{2,4}(?:\d+)?(?:[，、,][\u4e00-\u9fa5]{2,4}(?:\d+)?)+",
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
        return True
    
    # Check if line contains institution pattern (means we've passed authors)
    if INSTITUTION_PATTERN.match(stripped):
        return True
    
    return False


def extract_title_from_text(text: str) -> str | None:
    """Extract title from article text."""
    # Find the position after "文章编号：...DOI：" line
    number_match = NUMBER_PATTERN.search(text)
    if not number_match:
        return None
    
    # Start searching after the number line (including the rest of that line)
    # Find the end of the line containing the number
    match_end = number_match.end()
    # Find the next newline after the match
    line_end = text.find('\n', match_end)
    if line_end == -1:
        line_end = len(text)
    
    # Start from the next line after the number line
    start_pos = line_end + 1 if line_end < len(text) else len(text)
    remaining = text[start_pos:]
    
    # Split into lines and process
    lines = remaining.splitlines()
    title_lines = []
    
    for line in lines:
        stripped = line.strip()
        
        # Skip empty lines at the beginning
        if not stripped and not title_lines:
            continue
        
        # Skip lines that look like DOI continuation (starts with numbers/dots)
        if re.match(r'^\d+\.', stripped) and 'cnki' in stripped.lower():
            continue
        
        # Stop if we hit an author line or abstract marker
        if is_author_line(stripped) or ABSTRACT_PATTERN.match(stripped):
            break
        
        # Stop if we hit an institution line (means we passed authors)
        if INSTITUTION_PATTERN.match(stripped):
            break
        
        # Collect title lines
        if stripped:
            title_lines.append(stripped)
    
    if not title_lines:
        return None
    
    # Join title lines and normalize spaces
    title = " ".join(title_lines)
    return normalize_spaces(title)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, title or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    title = extract_title_from_text(text)
    return path.name, title


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract titles from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{title if title is not None else ''}" for name, title in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article titles from split article files. "
            "Titles appear after the '文章编号：...DOI：' line and before "
            "the author line or '[摘要]' marker."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted titles as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} titles to {output_path}")
    else:
        for name, title in results:
            print(f"{name}\t{title if title is not None else ''}")


if __name__ == "__main__":
    main()
