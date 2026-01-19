"""Export all extracted article metadata to an Excel file.

This script extracts all metadata fields from article text files and
combines them into a single Excel file with one row per article.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Dict, List

try:
    import pandas as pd
except ImportError:
    raise ImportError(
        "Please install pandas and openpyxl: pip install pandas openpyxl"
    )

# Import extraction functions from other modules
from extract_titles import extract_title_from_text
from extract_english_title import extract_english_title_from_text
from extract_authors import extract_author_from_text
from extract_english_authors import extract_english_authors_from_text
from extract_english_affiliations import extract_english_affiliations_from_text
from extract_doi import extract_doi_from_text
from extract_affiliations import extract_affiliation_from_text
from extract_categories import extract_category_from_text
from extract_start_page import extract_start_page_from_text
from extract_end_page import extract_page_count_from_text, calculate_end_page
from extract_abstract import extract_abstract_from_text
from extract_english_abstract import extract_english_abstract_from_text
from extract_keywords import extract_keywords_from_text
from extract_english_keywords import extract_english_keywords_from_text
from extract_classification import extract_classification_from_text
from extract_literature_code import extract_literature_code_from_text
from extract_references import extract_references_from_text
from extract_editor import extract_editor_from_text
from extract_funding import extract_funding_from_text
from extract_author_bio import extract_author_bio_from_text
from extract_corresponding_author import extract_corresponding_author_from_text
from extract_received_date import extract_received_date_from_text


def extract_number_from_text(text: str) -> str | None:
    """Extract article number from text."""
    pattern = re.compile(r"文章编号：(.+?)DOI：", re.DOTALL)
    match = pattern.search(text)
    if match:
        number = re.sub(r"\s+", " ", match.group(1).strip())
        return number
    return None


def extract_all_fields(articles_dir: Path) -> List[Dict[str, str | None]]:
    """Extract all fields from all article files.

    Returns a list of dictionaries, one per article, with all extracted fields.
    """
    files = sorted(articles_dir.glob("article_*.txt"))
    results = []

    for file_path in files:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        article_name = file_path.name

        # Extract all fields
        article_number = extract_number_from_text(text)
        title = extract_title_from_text(text)
        english_title = extract_english_title_from_text(text)
        authors = extract_author_from_text(text)
        english_authors = extract_english_authors_from_text(text)
        english_affiliations = extract_english_affiliations_from_text(text)
        doi = extract_doi_from_text(text)
        affiliations = extract_affiliation_from_text(text)
        categories = extract_category_from_text(text)
        start_page = extract_start_page_from_text(text)
        page_count = extract_page_count_from_text(text)
        end_page = calculate_end_page(start_page, page_count)
        abstract = extract_abstract_from_text(text)
        english_abstract = extract_english_abstract_from_text(text)
        keywords = extract_keywords_from_text(text)
        english_keywords = extract_english_keywords_from_text(text)
        classification = extract_classification_from_text(text)
        literature_code = extract_literature_code_from_text(text)
        references = extract_references_from_text(text)
        editor = extract_editor_from_text(text)
        funding = extract_funding_from_text(text)
        author_bio = extract_author_bio_from_text(text)
        corresponding_author = extract_corresponding_author_from_text(text)
        received_date = extract_received_date_from_text(text)

        # Create row dictionary
        row = {
            "文章编号": article_number if article_number else "",
            "标题": title if title else "",
            "英文标题": english_title if english_title else "",
            "作者": authors if authors else "",
            "英文作者": english_authors if english_authors else "",
            "英文作者单位": english_affiliations if english_affiliations else "",
            "DOI": doi if doi else "",
            "作者单位": affiliations if affiliations else "",
            "分类": categories if categories else "",
            "起始页": start_page if start_page else "",
            "结束页": end_page if end_page else "",
            "摘要": abstract if abstract else "",
            "英文摘要": english_abstract if english_abstract else "",
            "关键词": keywords if keywords else "",
            "英文关键词": english_keywords if english_keywords else "",
            "中图分类号": classification if classification else "",
            "文献标志码": literature_code if literature_code else "",
            "参考文献": references if references else "",
            "编辑": editor if editor else "",
            "基金项目": funding if funding else "",
            "作者简介": author_bio if author_bio else "",
            "通信作者": corresponding_author if corresponding_author else "",
            "收稿日期": received_date if received_date else "",
        }

        results.append(row)

    return results


def export_to_excel(
    articles_dir: Path,
    output_path: Path
) -> None:
    """Extract all fields and export to Excel file."""
    print(f"Extracting metadata from articles in: {articles_dir}")

    # Extract all fields
    data = extract_all_fields(articles_dir)

    if not data:
        print("No articles found!")
        return

    # Create DataFrame
    df = pd.DataFrame(data)

    # Reorder columns for better readability
    column_order = [
        "文章编号",
        "标题",
        "英文标题",
        "作者",
        "英文作者",
        "作者单位",
        "英文作者单位",
        "DOI",
        "分类",
        "起始页",
        "结束页",
        "摘要",
        "英文摘要",
        "关键词",
        "英文关键词",
        "中图分类号",
        "文献标志码",
        "基金项目",
        "作者简介",
        "通信作者",
        "收稿日期",
        "参考文献",
        "编辑",
    ]

    # Ensure all columns exist (in case some are missing)
    for col in column_order:
        if col not in df.columns:
            df[col] = ""

    # Reorder columns
    df = df[column_order]

    # Write to Excel
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(output_path, index=False, engine="openpyxl")

    print(f"Exported {len(data)} articles to {output_path}")
    print(f"Columns: {', '.join(df.columns)}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Extract all article metadata fields and export to an Excel file. "
            "One row per article with all extracted fields as columns."
        )
    )
    parser.add_argument(
        "--articles",
        default="out/articles",
        help="Directory containing split article files (default: out/articles).",
    )
    parser.add_argument(
        "--output",
        default="out/articles_metadata.xlsx",
        help="Output Excel file path (default: out/articles_metadata.xlsx).",
    )
    args = parser.parse_args()

    articles_dir = Path(args.articles)
    if not articles_dir.is_dir():
        raise FileNotFoundError(f"Articles directory not found: {articles_dir}")

    output_path = Path(args.output)
    export_to_excel(articles_dir, output_path)


if __name__ == "__main__":
    main()
