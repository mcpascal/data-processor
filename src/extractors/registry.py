"""提取器注册表。"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

from extractors.base import BaseExtractor
from extractors.config_loader import load_extractors_from_config


class ExtractorRegistry:
    """提取器注册表。
    
    管理所有可用的提取器，提供注册、查找和使用功能。
    """
    
    def __init__(self):
        """初始化注册表。"""
        self._extractors: Dict[str, BaseExtractor] = {}
        # 优先尝试从统一配置文件加载
        unified_config_path = Path(__file__).parent.parent / "config.json"
        if unified_config_path.exists():
            import json
            with open(unified_config_path, 'r', encoding='utf-8') as f:
                unified_config = json.load(f)
                if "extractors" in unified_config:
                    self.load_from_dict(unified_config["extractors"])
                    return
        
        # 向后兼容：从单独配置文件加载
        config_path = Path(__file__).parent / "extractors_config.json"
        if config_path.exists():
            self.load_from_config(config_path)
    
    def register(self, field_name: str, extractor: BaseExtractor):
        """注册一个提取器。
        
        Args:
            field_name: 字段名称
            extractor: 提取器实例
        """
        self._extractors[field_name] = extractor
    
    def load_from_config(self, config_path: Path):
        """从JSON配置文件加载提取器。
        
        Args:
            config_path: JSON配置文件路径
        """
        extractors = load_extractors_from_config(config_path)
        for field_name, extractor in extractors.items():
            self.register(field_name, extractor)
    
    def load_from_dict(self, config: dict):
        """从配置字典加载提取器。
        
        Args:
            config: 配置字典
        """
        from extractors.config_loader import load_extractors_from_dict
        extractors = load_extractors_from_dict(config)
        for field_name, extractor in extractors.items():
            self.register(field_name, extractor)
    
    def get(self, field_name: str) -> Optional[BaseExtractor]:
        """获取提取器。
        
        Args:
            field_name: 字段名称
            
        Returns:
            提取器实例，如果不存在则返回 None
        """
        return self._extractors.get(field_name)
    
    def extract_field(self, field_name: str, text: str) -> Optional[str]:
        """提取字段值。
        
        Args:
            field_name: 字段名称
            text: 输入文本
            
        Returns:
            提取的字段值，如果提取器不存在或提取失败则返回 None
        """
        extractor = self.get(field_name)
        if extractor is None:
            return None
        return extractor.extract(text)
    
    def list_fields(self) -> list[str]:
        """列出所有已注册的字段名称。
        
        Returns:
            字段名称列表
        """
        return list(self._extractors.keys())


def get_registry() -> ExtractorRegistry:
    """获取默认的提取器注册表。
    
    Returns:
        提取器注册表实例
    """
    return ExtractorRegistry()
