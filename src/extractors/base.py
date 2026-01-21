"""提取器基类。"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional
import re


class BaseExtractor(ABC):
    """提取器基类。
    
    所有提取器都应该继承这个基类，并实现 extract 方法。
    """
    
    def __init__(self, field_name: str, description: str = ""):
        """初始化提取器。
        
        Args:
            field_name: 字段名称
            description: 字段描述
        """
        self.field_name = field_name
        self.description = description
    
    @abstractmethod
    def extract(self, text: str) -> Optional[str]:
        """从文本中提取字段值。
        
        Args:
            text: 输入文本
            
        Returns:
            提取的字段值，如果未找到则返回 None
        """
        pass
    
    def normalize_spaces(self, text: str) -> str:
        """规范化空格。
        
        将多个连续空格替换为单个空格，并去除首尾空格。
        
        Args:
            text: 输入文本
            
        Returns:
            规范化后的文本
        """
        if not text:
            return ""
        return re.sub(r"\s+", " ", text.strip())
    
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(field='{self.field_name}')>"
