"""文章处理器。"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from extractors.registry import ExtractorRegistry


class ArticleProcessor:
    """文章处理器。
    
    提供高级的文章处理功能，支持单个文章处理和批量处理。
    """
    
    def __init__(self, registry: ExtractorRegistry):
        """初始化处理器。
        
        Args:
            registry: 提取器注册表
        """
        self.registry = registry
    
    def process_article(self, text: str) -> Dict[str, Optional[str]]:
        """处理单篇文章，提取所有字段。
        
        Args:
            text: 文章文本
            
        Returns:
            包含所有提取字段的字典
        """
        result = {}
        for field_name in self.registry.list_fields():
            result[field_name] = self.registry.extract_field(field_name, text)
        return result
    
    def process_file(self, file_path: Path) -> Dict[str, Optional[str]]:
        """处理单个文章文件。
        
        Args:
            file_path: 文章文件路径
            
        Returns:
            包含所有提取字段的字典
        """
        text = file_path.read_text(encoding="utf-8", errors="ignore")
        return self.process_article(text)
    
    def process_directory(self, articles_dir: Path) -> List[Dict[str, Optional[str]]]:
        """处理目录中的所有文章文件。
        
        Args:
            articles_dir: 文章目录路径
            
        Returns:
            包含所有文章提取结果的列表
        """
        results = []
        files = sorted(articles_dir.glob("article_*.txt"))
        for file_path in files:
            result = self.process_file(file_path)
            results.append(result)
        return results
    
    def extract_field(self, field_name: str, text: str) -> Optional[str]:
        """提取单个字段。
        
        Args:
            field_name: 字段名称
            text: 文章文本
            
        Returns:
            提取的字段值
        """
        return self.registry.extract_field(field_name, text)
    
    def extract_field_from_directory(
        self, 
        field_name: str, 
        articles_dir: Path
    ) -> List[tuple[str, Optional[str]]]:
        """从目录中的所有文章提取单个字段。
        
        Args:
            field_name: 字段名称
            articles_dir: 文章目录路径
            
        Returns:
            (文件名, 字段值) 的列表
        """
        results = []
        files = sorted(articles_dir.glob("article_*.txt"))
        for file_path in files:
            text = file_path.read_text(encoding="utf-8", errors="ignore")
            value = self.extract_field(field_name, text)
            results.append((file_path.name, value))
        return results
