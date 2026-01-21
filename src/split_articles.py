"""Split the combined FBD journal file into individual article files.

使用可配置的拆分规则。默认使用 split_config.json 配置文件。
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Optional

from article_splitter import ArticleSplitter, split_articles, save_articles


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Split a combined FBD journal file into individual article files "
            "using configurable separator rules (default: split_config.json)."
        )
    )
    parser.add_argument(
        "--input",
        default="src/test.fbd",
        help="Path to the combined FBD file (default: src/test.fbd).",
    )
    parser.add_argument(
        "--output",
        default="out/articles",
        help="Directory to save split articles (default: out/articles).",
    )
    parser.add_argument(
        "--config",
        default=None,
        help="Path to split configuration file (default: src/split_config.json).",
    )

    args = parser.parse_args()

    source_path = Path(args.input)
    if not source_path.is_file():
        raise FileNotFoundError(f"Input file not found: {source_path}")

    config_path = Path(args.config) if args.config else None
    text = source_path.read_text(encoding="utf-8")
    articles = split_articles(text, config_path)

    save_articles(articles, Path(args.output), config_path)

    print(f"Saved {len(articles)} articles to {args.output}")


if __name__ == "__main__":
    main()
