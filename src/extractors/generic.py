"""通用提取器。"""

from __future__ import annotations

from typing import Callable, Optional

from extractors.base import BaseExtractor


class GenericExtractor(BaseExtractor):
    """通用提取器。
    
    使用自定义提取函数创建提取器。
    """
    
    def __init__(
        self,
        field_name: str,
        extract_func: Callable[[str], Optional[str]],
        description: str = ""
    ):
        """初始化提取器。
        
        Args:
            field_name: 字段名称
            extract_func: 提取函数
            description: 字段描述
        """
        super().__init__(field_name, description)
        self.extract_func = extract_func
    
    def extract(self, text: str) -> Optional[str]:
        """从文本中提取字段值。"""
        return self.extract_func(text)
