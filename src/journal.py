"""期刊处理类。

提供统一的接口来处理期刊文章：拆分、提取、导出、PDF拆分等。
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

# 使用绝对导入，与main.py保持一致
from article_splitter import ArticleSplitter
from extractors import ArticleProcessor, ExtractorRegistry, get_registry


class Journal:
    """期刊处理类。
    
    提供统一的接口来处理期刊文章，包括：
    - 拆分文章
    - 提取元数据
    - 导出到Excel
    - 拆分PDF
    """
    
    def __init__(
        self,
        config_path: Optional[Path] = None,
        extractors_config_path: Optional[Path] = None,
        split_config_path: Optional[Path] = None
    ):
        """初始化期刊处理器。
        
        Args:
            config_path: 统一配置文件路径，如果提供则优先使用（包含所有配置）
            extractors_config_path: 提取器配置文件路径（向后兼容，如果config_path未提供则使用）
            split_config_path: 文章拆分配置文件路径（向后兼容，如果config_path未提供则使用）
        """
        # 加载统一配置或分别加载配置
        unified_config = None
        if config_path and config_path.exists():
            import json
            with open(config_path, 'r', encoding='utf-8') as f:
                unified_config = json.load(f)
        
        # 初始化提取器注册表
        self.registry = ExtractorRegistry()
        if unified_config and "extractors" in unified_config:
            # 从统一配置加载提取器
            self.registry.load_from_dict(unified_config["extractors"])
        else:
            # 向后兼容：从单独配置文件加载
            if extractors_config_path is None:
                extractors_config_path = Path(__file__).parent / "extractors" / "extractors_config.json"
            
            if extractors_config_path.exists():
                self.registry.load_from_config(extractors_config_path)
            else:
                # 如果没有配置文件，使用默认注册表
                self.registry = get_registry()
        
        # 初始化文章处理器
        self.processor = ArticleProcessor(self.registry)
        
        # 初始化文章拆分器
        if unified_config and "split" in unified_config:
            # 从统一配置创建临时配置文件或直接传递配置字典
            # 由于ArticleSplitter需要文件路径，我们创建一个临时配置
            import json
            import tempfile
            temp_config = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8')
            json.dump(unified_config["split"], temp_config, ensure_ascii=False, indent=2)
            temp_config.close()
            self.splitter = ArticleSplitter(Path(temp_config.name))
            self._temp_split_config = Path(temp_config.name)  # 保存临时文件路径以便后续清理
        else:
            # 向后兼容：使用单独配置文件
            self.splitter = ArticleSplitter(split_config_path)
            self._temp_split_config = None
        
        # 存储状态
        self.articles_dir: Optional[Path] = None
        self.pdf_path: Optional[Path] = None
        self.unified_config = unified_config  # 保存统一配置以便后续使用
    
    def split_articles(
        self,
        input_path: Path,
        output_dir: Path,
        config_path: Optional[Path] = None
    ) -> List[str]:
        """拆分文章文件。
        
        Args:
            input_path: 输入的FBD文件路径
            output_dir: 输出目录
            config_path: 拆分规则配置文件路径（可选，如果提供则使用新的拆分器）
            
        Returns:
            拆分后的文章文本列表
            
        Raises:
            FileNotFoundError: 如果输入文件不存在
        """
        if not input_path.is_file():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        # 如果提供了新的配置文件，创建新的拆分器
        splitter = self.splitter
        if config_path:
            splitter = ArticleSplitter(config_path)
        
        # 读取并拆分文章
        text = input_path.read_text(encoding="utf-8")
        articles = splitter.split(text)
        
        # 保存文章
        output_dir.mkdir(parents=True, exist_ok=True)
        splitter.save_articles(articles, output_dir)
        
        # 保存文章目录路径
        self.articles_dir = output_dir
        
        print(f"Saved {len(articles)} articles to {output_dir}")
        return articles
    
    def extract_field(
        self,
        field_name: str,
        articles_dir: Optional[Path] = None
    ) -> List[tuple[str, Optional[str]]]:
        """提取单个字段。
        
        Args:
            field_name: 字段名称（中文或英文别名）
            articles_dir: 文章目录，如果为None则使用上次设置的目录
            
        Returns:
            (文件名, 字段值) 的列表
            
        Raises:
            FileNotFoundError: 如果文章目录不存在
            ValueError: 如果字段名无效
        """
        if articles_dir is None:
            articles_dir = self.articles_dir
        
        if articles_dir is None:
            raise ValueError("Articles directory not specified. Please provide articles_dir or call split_articles first.")
        
        if not articles_dir.is_dir():
            raise FileNotFoundError(f"Articles directory not found: {articles_dir}")
        
        # 字段名映射（支持英文别名）
        field_mapping = {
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
        
        # 如果提供的是英文别名，转换为中文字段名
        actual_field_name = field_mapping.get(field_name, field_name)
        
        # 检查字段是否存在
        if actual_field_name not in self.registry.list_fields():
            raise ValueError(f"Unknown field: {field_name}")
        
        return self.processor.extract_field_from_directory(actual_field_name, articles_dir)
    
    def extract_all_fields(
        self,
        articles_dir: Optional[Path] = None
    ) -> List[Dict[str, Optional[str]]]:
        """提取所有字段。
        
        Args:
            articles_dir: 文章目录，如果为None则使用上次设置的目录
            
        Returns:
            包含所有字段的字典列表，每个字典对应一篇文章
            
        Raises:
            FileNotFoundError: 如果文章目录不存在
        """
        if articles_dir is None:
            articles_dir = self.articles_dir
        
        if articles_dir is None:
            raise ValueError("Articles directory not specified. Please provide articles_dir or call split_articles first.")
        
        if not articles_dir.is_dir():
            raise FileNotFoundError(f"Articles directory not found: {articles_dir}")
        
        return self.processor.process_directory(articles_dir)
    
    def export_to_excel(
        self,
        output_path: Path,
        articles_dir: Optional[Path] = None
    ) -> None:
        """导出所有字段到Excel文件。
        
        Args:
            output_path: 输出Excel文件路径
            articles_dir: 文章目录，如果为None则使用上次设置的目录
            
        Raises:
            FileNotFoundError: 如果文章目录不存在
            ImportError: 如果缺少pandas或openpyxl库
        """
        # 延迟导入ExcelExporter，因为它需要pandas
        try:
            from export_to_excel import ExcelExporter
        except ImportError as e:
            raise ImportError(
                "Excel export requires pandas and openpyxl. "
                "Please install them with: python3 -m pip install pandas openpyxl"
            ) from e
        
        if articles_dir is None:
            articles_dir = self.articles_dir
        
        if articles_dir is None:
            raise ValueError("Articles directory not specified. Please provide articles_dir or call split_articles first.")
        
        if not articles_dir.is_dir():
            raise FileNotFoundError(f"Articles directory not found: {articles_dir}")
        
        exporter = ExcelExporter(self.processor)
        exporter.export(articles_dir, output_path)
        print(f"Exported metadata to {output_path}")
    
    def split_pdf(
        self,
        pdf_path: Path,
        output_dir: Path,
        articles_dir: Optional[Path] = None,
        skip_special: Optional[bool] = None,
        page_offset: Optional[int] = None,
        excel_path: Optional[Path] = None
    ) -> None:
        """拆分PDF文件。
        
        Args:
            pdf_path: PDF文件路径
            output_dir: 输出目录
            articles_dir: 文章目录，如果为None则使用上次设置的目录
            skip_special: 是否跳过特殊页面标记（如"封二"），如果为None则从配置文件读取
            page_offset: 页码偏移量（可选，如果提供则覆盖配置文件中的设置）
            excel_path: Excel文件路径（可选，用于读取页码信息）
            
        Raises:
            FileNotFoundError: 如果PDF文件或文章目录不存在
            ImportError: 如果缺少pypdf库
        """
        # 延迟导入split_pdf，因为它需要pypdf
        try:
            from split_pdf import split_pdf as _split_pdf
        except ImportError as e:
            raise ImportError(
                "PDF splitting requires pypdf. "
                "Please install it with: python3 -m pip install pypdf"
            ) from e
        
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        if articles_dir is None:
            articles_dir = self.articles_dir
        
        if articles_dir is None:
            raise ValueError("Articles directory not specified. Please provide articles_dir or call split_articles first.")
        
        if not articles_dir.is_dir():
            raise FileNotFoundError(f"Articles directory not found: {articles_dir}")
        
        # 从统一配置或单独配置文件读取PDF拆分配置
        if skip_special is None:
            if self.unified_config and "pdf_split" in self.unified_config:
                skip_special = self.unified_config["pdf_split"].get("skip_special", True)
            else:
                # 尝试从单独配置文件读取
                pdf_config_path = Path(__file__).parent / "pdf_split_config.json"
                if pdf_config_path.exists():
                    import json
                    with open(pdf_config_path, 'r', encoding='utf-8') as f:
                        pdf_config = json.load(f)
                        skip_special = pdf_config.get("skip_special", True)
                else:
                    skip_special = True
        
        if page_offset is None:
            if self.unified_config and "pdf_split" in self.unified_config:
                page_offset = self.unified_config["pdf_split"].get("page_offset", 0)
            else:
                # 尝试从单独配置文件读取
                pdf_config_path = Path(__file__).parent / "pdf_split_config.json"
                if pdf_config_path.exists():
                    import json
                    with open(pdf_config_path, 'r', encoding='utf-8') as f:
                        pdf_config = json.load(f)
                        page_offset = pdf_config.get("page_offset", 0)
                else:
                    page_offset = 0
        
        # 保存PDF路径和文章目录
        self.pdf_path = pdf_path
        self.articles_dir = articles_dir
        
        # 调用split_pdf函数
        # 注意：当前版本的split_pdf只支持skip_special参数
        # page_offset和excel_path功能可能在其他版本中实现
        _split_pdf(pdf_path, articles_dir, output_dir, skip_special=skip_special)
        print(f"Split PDF saved to {output_dir}")
    
    def process_complete_workflow(
        self,
        input_fbd: Path,
        articles_output_dir: Path,
        excel_output_path: Optional[Path] = None,
        pdf_path: Optional[Path] = None,
        pdf_output_dir: Optional[Path] = None,
        split_config_path: Optional[Path] = None
    ) -> None:
        """执行完整的工作流程：拆分文章 -> 导出Excel -> 拆分PDF（如果提供）。
        
        Args:
            input_fbd: 输入的FBD文件路径
            articles_output_dir: 文章输出目录
            excel_output_path: Excel输出路径（可选）
            pdf_path: PDF文件路径（可选）
            pdf_output_dir: PDF输出目录（可选）
            split_config_path: 文章拆分配置文件路径（可选）
        """
        # 1. 拆分文章
        print("Step 1: Splitting articles...")
        self.split_articles(input_fbd, articles_output_dir, split_config_path)
        
        # 2. 导出Excel（如果指定了输出路径）
        if excel_output_path:
            print("\nStep 2: Exporting to Excel...")
            self.export_to_excel(excel_output_path)
        
        # 3. 拆分PDF（如果提供了PDF路径）
        if pdf_path and pdf_output_dir:
            print("\nStep 3: Splitting PDF...")
            self.split_pdf(pdf_path, pdf_output_dir)
        
        print("\n✅ Complete workflow finished!")
