"""Export all extracted article metadata to an Excel file.

This script extracts all metadata fields from article text files and
combines them into a single Excel file with one row per article.
使用面向对象的方式重构。
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Dict, List

try:
    import pandas as pd
except ImportError:
    raise ImportError(
        "Please install pandas and openpyxl: pip install pandas openpyxl"
    )

# 使用面向对象的接口
from extractors import ArticleProcessor, ExtractorRegistry, get_registry


class ExcelExporter:
    """Excel导出器。
    
    负责将文章元数据导出到Excel文件。
    """
    
    def __init__(self, processor: ArticleProcessor = None):
        """初始化导出器。
        
        Args:
            processor: 文章处理器，如果为None则创建新实例（会从JSON配置加载）
        """
        if processor is None:
            # 从JSON配置加载提取器
            registry = ExtractorRegistry()
            config_path = Path(__file__).parent / "extractors" / "extractors_config.json"
            if config_path.exists():
                registry.load_from_config(config_path)
            else:
                # 如果没有配置文件，使用默认注册表
                registry = get_registry()
            processor = ArticleProcessor(registry)
        self.processor = processor
        self.column_order = [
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
    
    def extract_all_fields_from_articles(
        self,
        articles_dir: Path
    ) -> List[Dict[str, str | None]]:
        """从所有文章文件中提取所有字段。

        Args:
            articles_dir: 文章目录路径

        Returns:
            包含所有文章提取结果的列表，每个元素是一个字典
        """
        results = self.processor.process_directory(articles_dir)
        
        # 将None值转换为空字符串，以便Excel导出
        return [
            {key: (value if value is not None else "") for key, value in result.items()}
            for result in results
        ]
    
    def export(
        self,
        articles_dir: Path,
        output_path: Path
    ) -> None:
        """提取所有字段并导出到Excel文件。
        
        Args:
            articles_dir: 文章目录路径
            output_path: 输出Excel文件路径
        """
        print(f"Extracting metadata from articles in: {articles_dir}")

        # 提取所有字段
        data = self.extract_all_fields_from_articles(articles_dir)

        if not data:
            print("No articles found!")
            return

        # 创建DataFrame
        df = pd.DataFrame(data)

        # 确保所有列都存在（以防某些列缺失）
        for col in self.column_order:
            if col not in df.columns:
                df[col] = ""

        # 重新排序列
        df = df[self.column_order]

        # 写入Excel
        output_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_excel(output_path, index=False, engine="openpyxl")

        print(f"Exported {len(data)} articles to {output_path}")
        print(f"Columns: {', '.join(df.columns)}")


def export_to_excel(
    articles_dir: Path,
    output_path: Path
) -> None:
    """导出到Excel的便捷函数（向后兼容）。
    
    Args:
        articles_dir: 文章目录路径
        output_path: 输出Excel文件路径
    """
    exporter = ExcelExporter()
    exporter.export(articles_dir, output_path)


def main() -> None:
    """主函数。"""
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
