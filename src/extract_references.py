"""Extract article references from split article files.

Looks for reference information in each `article_*.txt` file. References appear
after the `参考文献` section header and before the `[编辑]` or `［编辑］` marker
or end of file.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect references section header (e.g., "4　参考文献", "4 参考文献")
# Support various spacing and full-width spaces
REFERENCES_HEADER_PATTERN = re.compile(r"^\d+\s*[　\s]+参考文献\s*$", re.MULTILINE)
# Pattern to detect editor marker (stops collecting references)
EDITOR_PATTERN = re.compile(r"^[\[［]编辑[\]］]", re.MULTILINE)


def extract_references_from_text(text: str) -> str | None:
    """Extract references from article text."""
    # Find the references section header
    header_match = REFERENCES_HEADER_PATTERN.search(text)
    if not header_match:
        return None

    # Start from after the header line (including the newline)
    header_end = header_match.end()
    # Find the end of the line containing the header
    line_end = text.find('\n', header_end)
    if line_end == -1:
        line_end = len(text)

    # Start from the next line after the header
    start_pos = line_end + 1 if line_end < len(text) else len(text)
    remaining = text[start_pos:]

    # Find the editor marker to determine where references end
    editor_match = EDITOR_PATTERN.search(remaining)
    if editor_match:
        # Extract up to (but not including) the editor line
        end_pos = editor_match.start()
        # Find the start of the line containing the editor marker
        line_start = remaining.rfind('\n', 0, end_pos)
        if line_start != -1:
            end_pos = line_start
    else:
        # No editor marker, extract to end of file
        end_pos = len(remaining)

    # Extract references content
    references_text = remaining[:end_pos].strip()

    if not references_text:
        return None

    # Clean up: remove trailing empty lines but preserve internal formatting
    # Split into lines, remove trailing empty lines, then rejoin
    lines = references_text.split('\n')
    # Remove trailing empty lines
    while lines and not lines[-1].strip():
        lines.pop()

    if not lines:
        return None

    # Rejoin with newlines to preserve multi-line references
    return '\n'.join(lines)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, references or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    references = extract_references_from_text(text)
    return path.name, references


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract references from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file.

    For references, we use a special format: each article's references are
    separated by a line with just the filename, followed by the references
    content (which may span multiple lines), then a blank line separator.
    """
    lines = []
    for name, references in results:
        if references is not None:
            lines.append(f"=== {name} ===")
            lines.append(references)
            lines.append("")  # Blank line separator
        else:
            lines.append(f"=== {name} ===")
            lines.append("(No references found)")
            lines.append("")

    output.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article references from split article files. "
            "References appear after the '参考文献' section header and before "
            "the '[编辑]' or '［编辑］' marker or end of file."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted references. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} reference records to {output_path}")
    else:
        # Print to stdout with clear separators
        for name, references in results:
            print(f"=== {name} ===")
            if references:
                print(references)
            else:
                print("(No references found)")
            print()


if __name__ == "__main__":
    main()
