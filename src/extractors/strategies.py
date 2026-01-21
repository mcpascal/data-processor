"""提取策略。"""

from __future__ import annotations

import re
from typing import Callable, Optional


class RegexExtractionStrategy:
    """正则表达式提取策略。"""
    
    def __init__(self, pattern: str, group: int = 1, flags: int = 0):
        """初始化策略。
        
        Args:
            pattern: 正则表达式模式
            group: 捕获组编号
            flags: 正则标志
        """
        self.pattern = re.compile(pattern, flags)
        self.group = group
    
    def extract(self, text: str) -> Optional[str]:
        """提取内容。"""
        match = self.pattern.search(text)
        if match:
            return match.group(self.group)
        return None


class MarkerExtractionStrategy:
    """标记提取策略。"""
    
    def __init__(
        self,
        start_marker: str,
        end_marker: Optional[str],
        start_flags: int = 0,
        end_flags: int = 0,
        include_markers: bool = False
    ):
        """初始化策略。
        
        Args:
            start_marker: 起始标记
            end_marker: 结束标记
            start_flags: 起始标记的正则标志
            end_flags: 结束标记的正则标志
            include_markers: 是否包含标记本身
        """
        self.start_pattern = re.compile(start_marker, start_flags)
        self.end_pattern = re.compile(end_marker, end_flags) if end_marker else None
        self.include_markers = include_markers
    
    def extract(self, text: str) -> Optional[str]:
        """提取内容。"""
        start_match = self.start_pattern.search(text)
        if not start_match:
            return None
        
        start_pos = start_match.start() if self.include_markers else start_match.end()
        
        if self.end_pattern:
            end_match = self.end_pattern.search(text, start_match.end())
            if end_match:
                end_pos = end_match.end() if self.include_markers else end_match.start()
                return text[start_pos:end_pos].strip()
            return text[start_pos:].strip()
        
        return text[start_pos:].strip()


class LineBasedExtractionStrategy:
    """基于行的提取策略。"""
    
    def __init__(
        self,
        start_condition: Optional[Callable[[str], bool]],
        end_condition: Optional[Callable[[str], bool]],
        line_filter: Optional[Callable[[str], bool]]
    ):
        """初始化策略。
        
        Args:
            start_condition: 开始条件
            end_condition: 结束条件
            line_filter: 行过滤器
        """
        self.start_condition = start_condition
        self.end_condition = end_condition
        self.line_filter = line_filter
    
    def extract(self, text: str) -> Optional[str]:
        """提取内容。"""
        lines = text.splitlines()
        result_lines = []
        started = False
        
        for line in lines:
            if not started and self.start_condition and self.start_condition(line):
                started = True
                if self.line_filter and self.line_filter(line):
                    result_lines.append(line)
                continue
            
            if started:
                if self.end_condition and self.end_condition(line):
                    break
                
                if self.line_filter:
                    if self.line_filter(line):
                        result_lines.append(line)
                else:
                    result_lines.append(line)
        
        if result_lines:
            return "\n".join(result_lines).strip()
        return None


class PositionBasedExtractionStrategy:
    """基于位置的提取策略。"""
    
    def __init__(
        self,
        position_locator: Callable[[str], Optional[int]],
        boundary_condition: Optional[Callable[[str], bool]]
    ):
        """初始化策略。
        
        Args:
            position_locator: 位置定位器
            boundary_condition: 边界条件
        """
        self.position_locator = position_locator
        self.boundary_condition = boundary_condition
    
    def extract(self, text: str) -> Optional[str]:
        """提取内容。"""
        start_pos = self.position_locator(text)
        if start_pos is None:
            return None
        
        if self.boundary_condition:
            remaining = text[start_pos:]
            lines = remaining.splitlines()
            result_lines = []
            
            for line in lines:
                if self.boundary_condition(line):
                    break
                result_lines.append(line)
            
            if result_lines:
                return "\n".join(result_lines).strip()
        else:
            return text[start_pos:].strip()
        
        return None


class CompositeExtractionStrategy:
    """组合提取策略。"""
    
    def __init__(self, strategies: list, combine_mode: str = "join"):
        """初始化策略。
        
        Args:
            strategies: 子策略列表
            combine_mode: 组合模式
        """
        self.strategies = strategies
        self.combine_mode = combine_mode
    
    def extract(self, text: str) -> Optional[str]:
        """提取内容。"""
        results = [strategy.extract(text) for strategy in self.strategies]
        
        if self.combine_mode == "join":
            return " ".join(r for r in results if r)
        elif self.combine_mode == "first":
            for r in results:
                if r:
                    return r
        elif self.combine_mode == "calculate_end_page":
            if len(results) >= 2 and results[0] and results[1]:
                try:
                    start = int(results[0])
                    page_count = int(results[1])
                    return str(start + page_count - 1)
                except ValueError:
                    return None
        
        return None


class ConditionalExtractionStrategy:
    """条件提取策略。"""
    
    def __init__(self, conditions: list[Callable[[str], bool]], strategies: list):
        """初始化策略。
        
        Args:
            conditions: 条件列表
            strategies: 策略列表
        """
        self.conditions = conditions
        self.strategies = strategies
    
    def extract(self, text: str) -> Optional[str]:
        """提取内容。"""
        for condition, strategy in zip(self.conditions, self.strategies):
            if condition(text):
                return strategy.extract(text)
        return None
