"""Extract article funding information from split article files.

Looks for funding information in each `article_*.txt` file. Funding appears
after the `[基金项目]` or `［基金项目］` marker and before the next marker
such as `[作者简介]`, `[通信作者]`, `[通讯作者]`, or `[收稿日期]`.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Iterable, List, Tuple

# Pattern to detect funding marker (support both full-width and half-width brackets)
# Allow leading whitespace (including full-width spaces)
FUNDING_PATTERN = re.compile(r"^\s*[\[［]基金项目[\]］]\s*", re.MULTILINE)
# Pattern to detect next section markers (stops collecting funding)
# Common markers: 作者简介, 通信作者, 通讯作者, 收稿日期
NEXT_SECTION_PATTERN = re.compile(
    r"^\s*[\[［](?:作者简介|通信作者|通讯作者|收稿日期)[\]］]",
    re.MULTILINE
)


def normalize_spaces(text: str) -> str:
    """Remove extra spaces, keeping single spaces between words."""
    return re.sub(r"\s+", " ", text.strip())


def extract_funding_from_text(text: str) -> str | None:
    """Extract funding information from article text."""
    # Find the funding marker
    funding_match = FUNDING_PATTERN.search(text)
    if not funding_match:
        return None

    # Start from after the funding marker
    start_pos = funding_match.end()
    remaining = text[start_pos:]

    # Find the next section marker to determine where funding ends
    next_section_match = NEXT_SECTION_PATTERN.search(remaining)
    if next_section_match:
        # Extract up to (but not including) the next section marker
        end_pos = next_section_match.start()
        # Find the start of the line containing the next section marker
        line_start = remaining.rfind('\n', 0, end_pos)
        if line_start != -1:
            end_pos = line_start
    else:
        # No next section marker found, extract to end of text
        # But limit to reasonable length (e.g., 500 characters)
        # to avoid capturing too much if marker is missing
        end_pos = min(len(remaining), 500)

    # Extract funding content
    funding_text = remaining[:end_pos].strip()

    if not funding_text:
        return None

    # Clean up: remove trailing empty lines but preserve internal formatting
    # Split into lines, remove trailing empty lines, then rejoin
    lines = funding_text.split('\n')
    # Remove trailing empty lines
    while lines and not lines[-1].strip():
        lines.pop()

    if not lines:
        return None

    # Rejoin with spaces to normalize multi-line funding
    # But preserve structure if it contains line breaks that are meaningful
    funding = ' '.join(line.strip() for line in lines if line.strip())

    # Normalize spaces
    return normalize_spaces(funding)


def extract_from_file(path: Path) -> Tuple[str, str | None]:
    """Return (filename, funding or None) for a single article file."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    funding = extract_funding_from_text(text)
    return path.name, funding


def extract_all(directory: Path) -> List[Tuple[str, str | None]]:
    """Extract funding information from all article files in the directory."""
    files: Iterable[Path] = sorted(directory.glob("article_*.txt"))
    return [extract_from_file(path) for path in files]


def write_output(results: List[Tuple[str, str | None]], output: Path) -> None:
    """Write results to a file as tab-separated values."""
    lines = [f"{name}\t{funding if funding is not None else ''}" for name, funding in results]
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract article funding information from split article files. "
            "Funding appears after the '[基金项目]' or '［基金项目］' marker and before "
            "the next section marker such as '[作者简介]', '[通信作者]', or '[收稿日期]'."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        help="Optional path to save the extracted funding as TSV. If omitted, print to stdout.",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    results = extract_all(articles_dir)

    if args.output:
        output_path = Path(args.output)
        write_output(results, output_path)
        print(f"Saved {len(results)} funding records to {output_path}")
    else:
        for name, funding in results:
            print(f"{name}\t{funding if funding is not None else ''}")


if __name__ == "__main__":
    main()
