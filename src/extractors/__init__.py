"""提取器模块。

提供面向对象的文章元数据提取功能。
"""

from extractors.base import BaseExtractor
from extractors.registry import ExtractorRegistry, get_registry
from extractors.processor import ArticleProcessor
from extractors.config_loader import load_extractors_from_config, load_extractors_from_dict

__all__ = [
    "BaseExtractor",
    "ExtractorRegistry",
    "get_registry",
    "ArticleProcessor",
    "load_extractors_from_config",
    "load_extractors_from_dict",
]
