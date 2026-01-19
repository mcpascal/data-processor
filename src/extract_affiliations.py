"""Extract article author affiliations from split article files.

Looks for affiliation information in each `article_*.txt` file. Affiliations appear
after the author line and before the `[摘要]` marker.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Match content between "文章编号：...DOI：" and author/abstract
NUMBER_PATTERN = re.compile(r"文章编号：.+?DOI：", re.DOTALL)
# Pattern to detect author line (Chinese names, possibly with numbers and commas)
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
    
    # Make sure it's not an institution line
    if INSTITUTION_PATTERN.match(stripped):
        return False
    
    # Exclude lines that look like institution names (contain common institution keywords)
    institution_keywords = ['中心', '学院', '大学', '医院', '研究所', '研究院', '机构', '部门']
    if any(keyword in stripped for keyword in institution_keywords):
        return False
    
    # Author line should contain comma-separated Chinese names
    # Check for separators (comma, Chinese comma, or Chinese pause mark)
    has_separator = bool(re.search(r'[，、,]', stripped))
    
    # Check for author pattern (Chinese names with commas)
    if AUTHOR_PATTERN.match(stripped) and has_separator:
        # Make sure it contains Chinese characters (names)
        if re.search(r"[\u4e00-\u9fa5]{2,}", stripped):
            # Additional check: should be relatively short (author names, not long titles)
            # and should have multiple names separated by commas
            if len(stripped) < 50:  # Author lines are typically shorter
                # Check that it looks like names (2-4 characters per name, possibly with numbers)
                # rather than long institution names
                name_segments = re.split(r'[，、,]', stripped)
                # Filter out empty segments and check valid segments
                valid_segments = [seg.strip() for seg in name_segments if seg.strip()]
                # Allow name segments with 1-8 characters (name + optional numbers like "1,2")
                # Some segments might be just numbers (like "2" in "张锡彦1，2")
                if all(1 <= len(seg) <= 8 for seg in valid_segments):
                    # At least some segments should contain Chinese characters (names)
                    # Allow pure numeric segments (like "2" which is continuation of author number)
                    if any(re.search(r'[\u4e00-\u9fa5]{2,}', seg) for seg in valid_segments):
                        return True
    
    return False


def extract_affiliation_from_text(text: str) -> str | None:
    """Extract affiliation information from article text."""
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
    
    # Track if we've seen the author line
    seen_author = False
    affiliation_lines = []
    
    for line in lines:
        stripped = line.strip()
        
        # Skip empty lines before author
        if not stripped and not seen_author:
            continue
        
        # Skip lines that look like DOI continuation
        if re.match(r'^\d+\.', stripped) and 'cnki' in stripped.lower():
            continue
        
        # Check if this is an author line
        if is_author_line(stripped):
            seen_author = True
            continue
        
        # If we've seen author, collect affiliation lines until we hit abstract
        if seen_author:
            # Stop if we hit abstract marker
            if ABSTRACT_PATTERN.match(stripped):
                break
            
            # Collect affiliation lines (any non-empty line after author is likely affiliation)
            if stripped:
                # Check if it looks like affiliation (contains Chinese characters, or starts with number)
                # Exclude lines that look like other metadata (keywords, classification, etc.)
                if (INSTITUTION_PATTERN.match(stripped) or 
                    re.search(r"[\u4e00-\u9fa5]{2,}", stripped)):
                    # Make sure it's not a metadata marker
                    if not re.match(r'^\[', stripped):
                        affiliation_lines.append(stripped)
            # If we have affiliation lines and hit an empty line, continue collecting
            # in case there are more affiliation lines after
    
    if not affiliation_lines:
        return None
    
    # Join affiliation lines and normalize spaces
    affiliation = " ".join(affiliation_lines)
    return normalize_spaces(affiliation)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, affiliation or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    affiliation = extract_affiliation_from_text(text)
    return path.name, affiliation


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract affiliations from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{affiliation if affiliation is not None else ''}" for name, affiliation in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article author affiliations from split article files. "
            "Affiliations appear after the author line and before the '[摘要]' marker."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted affiliations as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} affiliation records to {output_path}")
    else:
        for name, affiliation in results:
            print(f"{name}\t{affiliation if affiliation is not None else ''}")


if __name__ == "__main__":
    main()
