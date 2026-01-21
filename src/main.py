"""统一的数据处理命令行入口。

这个模块提供了统一的命令行接口，可以执行所有数据处理任务：
- 拆分文章
- 提取各种字段
- 拆分PDF
- 导出到Excel

使用面向对象的方式重构。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# 导入面向对象的接口
from extractors import ArticleProcessor, ExtractorRegistry, get_registry

# 导入各个功能模块（保持向后兼容）
from article_splitter import ArticleSplitter
from journal import Journal
# export_to_excel 在需要时才导入，因为它需要pandas


class CommandHandler:
    """命令处理器。
    
    负责处理各种命令行命令。
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        """初始化命令处理器。
        
        Args:
            config_path: 统一配置文件路径（可选）
        """
        # 使用Journal类来统一管理所有操作
        if config_path:
            self.journal = Journal(config_path=config_path)
        else:
            # 尝试加载统一配置文件
            unified_config_path = Path(__file__).parent / "config.json"
            if unified_config_path.exists():
                self.journal = Journal(config_path=unified_config_path)
            else:
                self.journal = Journal()
        
        # 保持向后兼容：提供processor和registry的访问
        self.processor = self.journal.processor
        self.registry = self.journal.registry
        
        # 字段名映射（命令行参数 -> 实际字段名）
        self.field_mapping = {
            "number": "文章编号",
            "title": "标题",
            "english-title": "英文标题",
            "author": "作者",
            "english-author": "英文作者",
            "affiliation": "作者单位",
            "english-affiliation": "英文作者单位",
            "doi": "DOI",
            "category": "分类",
            "start-page": "起始页",
            "end-page": "结束页",
            "abstract": "摘要",
            "english-abstract": "英文摘要",
            "keywords": "关键词",
            "english-keywords": "英文关键词",
            "classification": "中图分类号",
            "literature-code": "文献标志码",
            "funding": "基金项目",
            "author-bio": "作者简介",
            "corresponding-author": "通信作者",
            "received-date": "收稿日期",
            "references": "参考文献",
            "editor": "编辑",
        }
    
    def handle_split_articles(self, args) -> None:
        """处理拆分文章命令。
        
        Args:
            args: 命令行参数
        """
        input_path = Path(args.input)
        output_dir = Path(args.output)
        # 支持 --split-config 参数（覆盖统一配置中的拆分配置）
        config_path = Path(args.split_config) if hasattr(args, 'split_config') and args.split_config else None

        # 使用Journal类来拆分文章
        self.journal.split_articles(input_path, output_dir, config_path)
    
    def handle_extract(self, args) -> None:
        """处理提取字段命令。
        
        Args:
            args: 命令行参数
        """
        articles_dir = Path(args.articles)
        if not articles_dir.is_dir():
            raise FileNotFoundError(f"Articles directory not found: {articles_dir}")
        
        # 使用Journal类来提取字段（支持英文别名）
        try:
            results = self.journal.extract_field(args.field, articles_dir)
        except ValueError as e:
            print(f"错误: {e}", file=sys.stderr)
            sys.exit(1)
        
        if args.output:
            output_path = Path(args.output)
            self._write_tsv_output(results, output_path)
            print(f"Saved {len(results)} {args.field} records to {output_path}")
        else:
            for name, value in results:
                print(f"{name}\t{value if value is not None else ''}")
    
    def handle_export_excel(self, args) -> None:
        """处理导出Excel命令。
        
        Args:
            args: 命令行参数
        """
        articles_dir = Path(args.articles)
        if not articles_dir.is_dir():
            raise FileNotFoundError(f"Articles directory not found: {articles_dir}")
        
        output_path = Path(args.output)
        # 使用Journal类来导出Excel
        self.journal.export_to_excel(output_path, articles_dir)
    
    def handle_split_pdf(self, args) -> None:
        """处理拆分PDF命令。
        
        Args:
            args: 命令行参数
        """
        pdf_path = Path(args.pdf)
        articles_dir = Path(args.articles)
        output_dir = Path(args.output)
        
        skip_special = getattr(args, 'skip_special', True)
        # 使用Journal类来拆分PDF
        self.journal.split_pdf(pdf_path, output_dir, articles_dir, skip_special=skip_special)
    
    def _write_tsv_output(self, results: list[tuple[str, str | None]], output_path: Path) -> None:
        """写入TSV格式输出。
        
        Args:
            results: 结果列表，每个元素是(文件名, 值)的元组
            output_path: 输出文件路径
        """
        lines = [f"{name}\t{value if value is not None else ''}" for name, value in results]
        output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    """主函数，解析命令行参数并执行相应的操作。"""
    parser = argparse.ArgumentParser(
        description="期刊文章数据处理工具 - 统一命令行接口（面向对象版本）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    # 添加全局配置参数
    parser.add_argument(
        "--config",
        type=Path,
        help="统一配置文件路径（可选，默认使用 src/config.json）"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="可用命令")
    
    # 拆分文章命令
    split_parser = subparsers.add_parser("split-articles", help="拆分文章文件")
    split_parser.add_argument("--input", default="src/test.fbd", help="输入文件路径")
    split_parser.add_argument("--output", default="out/articles", help="输出目录")
    split_parser.add_argument("--split-config", help="拆分规则配置文件路径（可选，覆盖统一配置）")
    
    # 提取字段命令
    # 先创建一个临时handler以获取字段映射
    temp_handler = CommandHandler()
    extract_parser = subparsers.add_parser("extract", help="提取单个字段")
    extract_parser.add_argument(
        "field",
        choices=list(temp_handler.field_mapping.keys()),
        help="要提取的字段"
    )
    extract_parser.add_argument("--articles", default="out/articles", help="文章目录")
    extract_parser.add_argument("--output", help="输出文件路径（可选）")
    
    # 导出Excel命令
    excel_parser = subparsers.add_parser("export-excel", help="导出所有字段到Excel")
    excel_parser.add_argument("--articles", default="out/articles", help="文章目录")
    excel_parser.add_argument(
        "--output",
        default="out/articles_metadata.xlsx",
        help="输出Excel文件路径"
    )
    
    # 拆分PDF命令
    pdf_parser = subparsers.add_parser("split-pdf", help="拆分PDF文件")
    pdf_parser.add_argument("--pdf", default="src/test.pdf", help="PDF文件路径")
    pdf_parser.add_argument("--articles", default="out/articles", help="文章目录")
    pdf_parser.add_argument("--output", default="out/pdfs", help="输出目录")
    pdf_parser.add_argument(
        "--skip-special",
        action="store_true",
        default=True,
        help="跳过特殊页面标记"
    )
    
    # 解析参数
    args = parser.parse_args()
    
    # 创建命令处理器（使用统一配置）
    handler = CommandHandler(config_path=args.config)
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # 根据命令调用相应的处理函数
    if args.command == "split-articles":
        handler.handle_split_articles(args)
    elif args.command == "extract":
        handler.handle_extract(args)
    elif args.command == "export-excel":
        handler.handle_export_excel(args)
    elif args.command == "split-pdf":
        handler.handle_split_pdf(args)
    else:
        print(f"未知命令: {args.command}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
