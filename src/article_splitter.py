"""文章拆分器。

使用可配置的规则拆分文章。
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable, Dict, List, Optional


class ArticleSplitter:
    """文章拆分器。"""
    
    def __init__(self, config_path: Optional[Path] = None):
        """初始化拆分器。
        
        Args:
            config_path: 配置文件路径，如果为None则使用默认配置
        """
        self.config = self._load_config(config_path)
        self.separator_rule = self._build_rule(self.config.get("separator_rule", {}))
        self.pre_process_funcs = self._build_pre_process_funcs(self.config.get("pre_process", {}))
        self.post_process_funcs = self._build_post_process_funcs(self.config.get("post_process", {}))
        self.output_config = self.config.get("output", {})
    
    def _load_config(self, config_path: Optional[Path]) -> Dict:
        """加载配置文件。
        
        支持从统一配置文件加载（如果config_path指向统一配置文件，则提取split部分）。
        """
        if config_path and config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
            
            # 检查是否是统一配置文件（包含extractors、split、pdf_split等键）
            if "split" in config and ("extractors" in config or "pdf_split" in config):
                # 这是统一配置文件，提取split部分
                return config.get("split", {})
            else:
                # 这是单独的拆分配置文件
                return config
        else:
            # 加载默认配置
            default_config_path = Path(__file__).parent / "split_config.json"
            if default_config_path.exists():
                with open(default_config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 检查是否是统一配置文件
                    if "split" in config:
                        return config.get("split", {})
                    return config
            
            # 尝试加载统一配置文件
            unified_config_path = Path(__file__).parent / "config.json"
            if unified_config_path.exists():
                with open(unified_config_path, 'r', encoding='utf-8') as f:
                    unified_config = json.load(f)
                    if "split" in unified_config:
                        return unified_config.get("split", {})
            
            return {}
    
    def _build_rule(self, rule_config: Dict) -> Callable[[str], bool]:
        """构建分隔符规则。"""
        rule_type = rule_config.get("type", "regex")
        if rule_type == "regex":
            pattern = rule_config["pattern"]
            flags = self._parse_regex_flags(rule_config.get("flags", []))
            regex_obj = re.compile(pattern, flags)
            return lambda line: bool(regex_obj.search(line))
        elif rule_type == "exact":
            value = rule_config["value"]
            return lambda line: line.strip() == value.strip()
        elif rule_type == "contains":
            substring = rule_config["substring"]
            return lambda line: substring in line
        elif rule_type == "all_chars":
            char = rule_config["char"]
            return lambda line: all(c == char for c in line.strip()) and bool(line.strip())
        return lambda line: False
    
    def _build_pre_process_funcs(self, config: Dict) -> List[Callable[[str], str]]:
        """构建预处理函数列表。"""
        funcs = []
        if config.get("normalize_line_endings", False):
            funcs.append(lambda text: text.replace('\r\n', '\n').replace('\r', '\n'))
        if config.get("remove_blank_lines", False):
            funcs.append(lambda text: "\n".join(line for line in text.splitlines() if line.strip()))
        return funcs
    
    def _build_post_process_funcs(self, config: Dict) -> List[Callable[[List[str]], List[str]]]:
        """构建后处理函数列表。"""
        funcs = []
        if config.get("trim_blank_edges", True):
            funcs.append(self._trim_blank_edges)
        if "min_lines" in config:
            min_lines = config["min_lines"]
            funcs.append(lambda lines: lines if len(lines) >= min_lines else [])
        return funcs
    
    def _parse_regex_flags(self, flags: List[str]) -> int:
        """解析正则表达式标志。"""
        flag_map = {"IGNORECASE": re.IGNORECASE, "MULTILINE": re.MULTILINE, "DOTALL": re.DOTALL}
        return sum(flag_map[f] for f in flags if f in flag_map)
    
    def _trim_blank_edges(self, lines: List[str]) -> List[str]:
        """去除首尾空白行。"""
        start = 0
        end = len(lines)
        while start < end and not lines[start].strip():
            start += 1
        while end > start and not lines[end - 1].strip():
            end -= 1
        return lines[start:end]
    
    def split(self, text: str) -> List[str]:
        """拆分文章。
        
        Args:
            text: 输入文本
            
        Returns:
            文章列表
        """
        for func in self.pre_process_funcs:
            text = func(text)
        
        articles: List[str] = []
        current_article_lines: List[str] = []
        
        for line in text.splitlines():
            if self.separator_rule(line):
                if current_article_lines:
                    processed_article = self._apply_post_process(current_article_lines)
                    if processed_article:
                        articles.append("\n".join(processed_article))
                    current_article_lines = []
            else:
                current_article_lines.append(line)
        
        if current_article_lines:
            processed_article = self._apply_post_process(current_article_lines)
            if processed_article:
                articles.append("\n".join(processed_article))
        
        return articles
    
    def _apply_post_process(self, lines: List[str]) -> List[str]:
        """应用后处理。"""
        for func in self.post_process_funcs:
            lines = func(lines)
        return lines
    
    def save_articles(self, articles: List[str], output_dir: Path) -> None:
        """保存文章到文件。
        
        Args:
            articles: 文章列表
            output_dir: 输出目录
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        filename_pattern = self.output_config.get("filename_pattern", "article_{:03d}.txt")
        encoding = self.output_config.get("encoding", "utf-8")
        
        for idx, article in enumerate(articles, start=1):
            filename = output_dir / filename_pattern.format(idx)
            filename.write_text(article + "\n", encoding=encoding)


def split_articles(text: str, config_path: Optional[Path] = None) -> List[str]:
    """拆分文章的便捷函数。
    
    Args:
        text: 输入文本
        config_path: 配置文件路径
        
    Returns:
        文章列表
    """
    splitter = ArticleSplitter(config_path)
    return splitter.split(text)


def save_articles(articles: List[str], output_dir: Path, config_path: Optional[Path] = None) -> None:
    """保存文章的便捷函数。
    
    Args:
        articles: 文章列表
        output_dir: 输出目录
        config_path: 配置文件路径
    """
    splitter = ArticleSplitter(config_path)
    splitter.save_articles(articles, output_dir)
