"""配置加载器。

从JSON配置创建提取器。
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Callable, Optional

from extractors.base import BaseExtractor
from extractors.generic import GenericExtractor


class ConfigLoader:
    """配置加载器。
    
    从JSON配置创建提取器。
    """
    
    def __init__(self):
        """初始化配置加载器。"""
        self._strategy_builders = {
            "regex": self._build_regex_strategy,
            "marker": self._build_marker_strategy,
            "line_based": self._build_line_based_strategy,
            "position_based": self._build_position_based_strategy,
            "composite": self._build_composite_strategy,
            "conditional": self._build_conditional_strategy,
        }
    
    def load_from_file(self, config_path: Path) -> dict[str, BaseExtractor]:
        """从JSON文件加载提取器配置。
        
        Args:
            config_path: JSON配置文件路径
            
        Returns:
            提取器字典，键为字段名，值为提取器实例
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return self.load_from_dict(config)
    
    def load_from_dict(self, config: dict[str, Any]) -> dict[str, BaseExtractor]:
        """从字典加载提取器配置。
        
        Args:
            config: 配置字典
            
        Returns:
            提取器字典，键为字段名，值为提取器实例
        """
        extractors = {}
        
        for field_name, field_config in config.items():
            extractor = self._build_extractor(field_name, field_config)
            extractors[field_name] = extractor
        
        return extractors
    
    def _build_extractor(self, field_name: str, config: dict[str, Any]) -> BaseExtractor:
        """构建提取器。
        
        Args:
            field_name: 字段名称
            config: 字段配置
            
        Returns:
            提取器实例
        """
        strategy_type = config.get("type", "regex")
        description = config.get("description", f"提取{field_name}")
        
        if strategy_type not in self._strategy_builders:
            raise ValueError(f"未知的策略类型: {strategy_type}")
        
        builder = self._strategy_builders[strategy_type]
        strategy = builder(config)
        
        # 构建后处理函数
        post_process = self._build_post_process(config.get("post_process"))
        
        # 创建提取函数
        def extract_func(text: str) -> Optional[str]:
            result = strategy.extract(text)
            if result and post_process:
                result = post_process(result)
            return result
        
        return GenericExtractor(field_name, extract_func, description)
    
    def _build_regex_strategy(self, config: dict[str, Any]):
        """构建正则表达式策略。"""
        from extractors.strategies import RegexExtractionStrategy
        pattern = config["pattern"]
        group = config.get("group", 1)
        flags = self._parse_regex_flags(config.get("flags", []))
        return RegexExtractionStrategy(pattern, group, flags)
    
    def _build_marker_strategy(self, config: dict[str, Any]):
        """构建标记策略。"""
        from extractors.strategies import MarkerExtractionStrategy
        start_marker = config["start_marker"]
        end_marker = config.get("end_marker")
        start_flags = self._parse_regex_flags(config.get("start_flags", []))
        end_flags = self._parse_regex_flags(config.get("end_flags", []))
        include_markers = config.get("include_markers", False)
        return MarkerExtractionStrategy(
            start_marker, end_marker, start_flags, end_flags, include_markers
        )
    
    def _build_line_based_strategy(self, config: dict[str, Any]):
        """构建基于行的策略。"""
        from extractors.strategies import LineBasedExtractionStrategy
        start_condition = self._build_condition(config.get("start_condition", {}))
        # 支持 end_condition 或 end_conditions
        end_config = config.get("end_condition") or config.get("end_conditions")
        if isinstance(end_config, list):
            # 如果是列表，使用 or 条件
            def or_condition(text: str) -> bool:
                for cond_config in end_config:
                    cond = self._build_condition(cond_config)
                    if cond and cond(text):
                        return True
                return False
            end_condition = or_condition
        else:
            end_condition = self._build_condition(end_config or {})
        line_filter = self._build_condition(config.get("line_filter", {}))
        return LineBasedExtractionStrategy(start_condition, end_condition, line_filter)
    
    def _build_position_based_strategy(self, config: dict[str, Any]):
        """构建基于位置的策略。"""
        from extractors.strategies import PositionBasedExtractionStrategy
        position_locator = self._build_position_locator(config.get("position_locator", {}))
        # 支持 boundary_condition 或 boundary_conditions
        boundary_config = config.get("boundary_condition") or config.get("boundary_conditions")
        if isinstance(boundary_config, list):
            # 如果是列表，使用 or 条件
            def or_condition(text: str) -> bool:
                for cond_config in boundary_config:
                    cond = self._build_condition(cond_config)
                    if cond and cond(text):
                        return True
                return False
            boundary_condition = or_condition
        else:
            boundary_condition = self._build_condition(boundary_config or {})
        return PositionBasedExtractionStrategy(position_locator, boundary_condition)
    
    def _build_composite_strategy(self, config: dict[str, Any]):
        """构建组合策略。"""
        from extractors.strategies import CompositeExtractionStrategy
        strategies_config = config.get("strategies", [])
        strategies = []
        for strat_config in strategies_config:
            strat_type = strat_config.get("type", "regex")
            if strat_type in self._strategy_builders:
                strategies.append(self._strategy_builders[strat_type](strat_config))
        combine_mode = config.get("combine_mode", "join")
        return CompositeExtractionStrategy(strategies, combine_mode)
    
    def _build_conditional_strategy(self, config: dict[str, Any]):
        """构建条件策略。"""
        from extractors.strategies import ConditionalExtractionStrategy
        conditions_config = config.get("conditions", [])
        conditions = [self._build_condition(c) for c in conditions_config]
        strategies_config = config.get("strategies", [])
        strategies = []
        for strat_config in strategies_config:
            strat_type = strat_config.get("type", "regex")
            if strat_type in self._strategy_builders:
                strategies.append(self._strategy_builders[strat_type](strat_config))
        return ConditionalExtractionStrategy(conditions, strategies)
    
    def _build_condition(self, config: dict[str, Any]) -> Optional[Callable[[str], bool]]:
        """构建条件函数。"""
        if not config:
            return None
        
        cond_type = config.get("type", "regex")
        
        if cond_type == "regex":
            pattern = config["pattern"]
            flags = self._parse_regex_flags(config.get("flags", []))
            regex_obj = re.compile(pattern, flags)
            return lambda text: bool(regex_obj.search(text))
        elif cond_type == "contains":
            substring = config["substring"]
            return lambda text: substring in text
        elif cond_type == "starts_with":
            prefix = config["prefix"]
            return lambda text: text.startswith(prefix)
        elif cond_type == "ends_with":
            suffix = config["suffix"]
            return lambda text: text.endswith(suffix)
        elif cond_type == "and":
            conditions_config = config.get("conditions", [])
            conditions = [self._build_condition(c) for c in conditions_config]
            conditions = [c for c in conditions if c is not None]
            
            def and_condition(text: str) -> bool:
                return all(cond(text) for cond in conditions)
            return and_condition
        elif cond_type == "or":
            conditions_config = config.get("conditions", [])
            conditions = [self._build_condition(c) for c in conditions_config]
            conditions = [c for c in conditions if c is not None]
            
            def or_condition(text: str) -> bool:
                return any(cond(text) for cond in conditions)
            return or_condition
        elif cond_type == "not":
            condition_config = config.get("condition", {})
            condition = self._build_condition(condition_config)
            if condition:
                return lambda text: not condition(text)
        
        return None
    
    def _build_position_locator(self, config: dict[str, Any]) -> Callable[[str], Optional[int]]:
        """构建位置定位器。"""
        locator_type = config.get("type", "regex")
        
        if locator_type == "regex":
            pattern = config["pattern"]
            flags = self._parse_regex_flags(config.get("flags", []))
            pattern_obj = re.compile(pattern, flags)
            
            def locator(text: str) -> Optional[int]:
                match = pattern_obj.search(text)
                return match.end() if match else None
            return locator
        elif locator_type == "or":
            conditions_config = config["conditions"]
            conditions = [self._build_position_locator(c) for c in conditions_config]
            
            def or_locator(text: str) -> Optional[int]:
                for cond_func in conditions:
                    pos = cond_func(text)
                    if pos is not None:
                        return pos
                return None
            return or_locator
        
        raise ValueError(f"未知的定位器类型: {locator_type}")
    
    def _build_post_process(self, config: Any) -> Optional[Callable[[str], str]]:
        """构建后处理函数。"""
        if not config:
            return None
        
        if isinstance(config, dict):
            proc_type = config.get("type", "normalize_spaces")
            
            if proc_type == "normalize_spaces":
                return lambda text: re.sub(r"\s+", " ", text.strip()) if text else ""
            elif proc_type == "remove_prefix":
                prefix = config.get("prefix", "")
                return lambda text: text[len(prefix):] if text.startswith(prefix) else text
            elif proc_type == "remove_suffix":
                suffix = config.get("suffix", "")
                return lambda text: text[:-len(suffix)] if text.endswith(suffix) else text
            elif proc_type == "replace":
                old = config.get("old", "")
                new = config.get("new", "")
                return lambda text: text.replace(old, new) if text else ""
            elif proc_type == "remove_all_spaces":
                return lambda text: text.replace(" ", "") if text else ""
            elif proc_type == "replace_regex":
                pattern = config.get("pattern", "")
                replacement = config.get("replacement", "")
                flags = self._parse_regex_flags(config.get("flags", []))
                regex_obj = re.compile(pattern, flags)
                return lambda text: regex_obj.sub(replacement, text) if text else ""
            elif proc_type == "chain":
                processes_config = config.get("processes", [])
                processes = [self._build_post_process(p) for p in processes_config]
                processes = [p for p in processes if p is not None]
                
                def chain_func(text: str) -> str:
                    result = text
                    for proc in processes:
                        result = proc(result)
                    return result
                return chain_func
        
        return None
    
    def _parse_regex_flags(self, flags: list[str]) -> int:
        """解析正则表达式标志。"""
        flag_map = {
            "IGNORECASE": re.IGNORECASE,
            "MULTILINE": re.MULTILINE,
            "DOTALL": re.DOTALL,
            "VERBOSE": re.VERBOSE,
        }
        
        result = 0
        for flag_name in flags:
            if flag_name in flag_map:
                result |= flag_map[flag_name]
        
        return result


def load_extractors_from_config(config_path: Path) -> dict[str, BaseExtractor]:
    """从JSON配置文件加载提取器。
    
    Args:
        config_path: JSON配置文件路径
        
    Returns:
        提取器字典
    """
    loader = ConfigLoader()
    return loader.load_from_file(config_path)


def load_extractors_from_dict(config: dict[str, Any]) -> dict[str, BaseExtractor]:
    """从配置字典加载提取器。
    
    Args:
        config: 配置字典
        
    Returns:
        提取器字典
    """
    loader = ConfigLoader()
    return loader.load_from_dict(config)
