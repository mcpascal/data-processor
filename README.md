# 期刊文章数据处理工具

这是一个用于处理期刊文章数据的 Python 工具集，支持文章拆分、元数据提取、Excel 导出和 PDF 拆分等功能。

## 项目简介

本工具用于处理期刊文章数据，主要功能包括：

1. **拆分文章**：从 FBD 格式文件中拆分出单篇文章
2. **提取元数据**：提取文章的标题、作者、摘要、关键词等各种元数据字段
3. **导出 Excel**：将所有提取的字段导出到 Excel 文件
4. **拆分 PDF**：根据文章页码信息将 PDF 文件拆分为单篇文章

## 架构特点

- **面向对象设计**：采用清晰的类层次结构，易于扩展和维护
- **Journal 类统一接口**：提供 `Journal` 类统一管理所有操作（拆分、提取、导出、PDF拆分）
- **JSON 配置驱动**：所有提取规则通过 JSON 配置文件定义，无需修改代码
- **统一命令行接口**：通过 `src/main.py` 提供统一的命令入口
- **灵活的策略模式**：支持多种提取策略（正则、标记、基于行、基于位置等）
- **可配置的后处理**：支持链式、条件、并行等多种后处理组合方式

## 使用方式

### 方式一：使用 Journal 类（推荐用于编程）

`Journal` 类提供了统一的接口来处理期刊文章，适合在 Python 代码中使用：

```python
from pathlib import Path
from journal import Journal

# 创建 Journal 实例
journal = Journal()

# 1. 拆分文章
articles = journal.split_articles(
    input_path=Path("src/test.fbd"),
    output_dir=Path("out/articles")
)

# 2. 提取单个字段
titles = journal.extract_field("title", Path("out/articles"))

# 3. 提取所有字段
all_data = journal.extract_all_fields(Path("out/articles"))

# 4. 导出到 Excel
journal.export_to_excel(
    output_path=Path("out/metadata.xlsx"),
    articles_dir=Path("out/articles")
)

# 5. 拆分 PDF
journal.split_pdf(
    pdf_path=Path("src/test.pdf"),
    output_dir=Path("out/pdfs"),
    articles_dir=Path("out/articles")
)

# 或者使用完整工作流程（一次性完成所有步骤）
journal.process_complete_workflow(
    input_fbd=Path("src/test.fbd"),
    articles_output_dir=Path("out/articles"),
    excel_output_path=Path("out/metadata.xlsx"),
    pdf_path=Path("src/test.pdf"),
    pdf_output_dir=Path("out/pdfs")
)
```

### 方式二：使用命令行接口（推荐用于脚本）

通过 `src/main.py` 提供统一的命令行接口，适合在终端或脚本中使用。

## 快速开始

### 1. 拆分文章

将合并的 FBD 文件拆分为单篇文章文件。

**使用统一命令行接口（推荐）**：
```bash
python src/main.py split-articles --input src/test.fbd --output out/articles
```

**或使用独立脚本**：
```bash
python src/split_articles.py --input src/test.fbd --output out/articles
```

**参数说明**：
- `--input`: 输入的 FBD 文件路径（默认：`src/test.fbd`）
- `--output`: 输出目录，用于保存拆分后的文章文件（默认：`out/articles`）
- `--config`: 拆分规则配置文件路径（可选，默认使用 `src/split_config.json`）

**输出**：
- 每个文章保存为 `article_001.txt`、`article_002.txt` 等格式的文件
- 文件编号从 001 开始递增
- 输出目录会自动创建（如果不存在）

**配置文件**：
拆分规则通过 `src/split_config.json` 配置文件定义，支持：
- **分隔符规则**：定义如何识别文章之间的分隔线（支持正则表达式、精确匹配、包含匹配等）
- **预处理**：规范化行结束符、移除空白行等
- **后处理**：去除首尾空白行、最小行数限制等
- **输出配置**：文件名模式、编码格式等

**示例配置** (`src/split_config.json`)：
```json
{
  "separator_rule": {
    "type": "regex",
    "pattern": "^[-─━]+\\s*$",
    "flags": ["MULTILINE"],
    "description": "匹配仅包含连字符的行（忽略空格）"
  },
  "pre_process": {
    "normalize_line_endings": true,
    "remove_blank_lines": false
  },
  "post_process": {
    "trim_blank_edges": true,
    "min_lines": 1
  },
  "output": {
    "filename_pattern": "article_{:03d}.txt",
    "encoding": "utf-8"
  }
}
```

### 2. 提取字段

提取单篇文章的某个字段。

**使用统一命令行接口**：
```bash
python src/main.py extract <字段名> --articles out/articles [--output 输出文件路径]
```

**可用字段**：
- `number`: 文章编号
- `title`: 标题
- `english-title`: 英文标题
- `author`: 作者
- `english-author`: 英文作者
- `affiliation`: 作者单位
- `english-affiliation`: 英文作者单位
- `doi`: DOI
- `category`: 分类
- `start-page`: 起始页
- `end-page`: 结束页
- `abstract`: 摘要
- `english-abstract`: 英文摘要
- `keywords`: 关键词
- `english-keywords`: 英文关键词
- `classification`: 中图分类号
- `literature-code`: 文献标志码
- `funding`: 基金项目
- `author-bio`: 作者简介
- `corresponding-author`: 通信作者
- `received-date`: 收稿日期
- `references`: 参考文献
- `editor`: 编辑

**示例**：
```bash
# 提取标题，输出到控制台
python src/main.py extract title --articles out/articles

# 提取标题，保存到文件
python src/main.py extract title --articles out/articles --output out/titles.txt
```

### 3. 导出到 Excel

将所有提取的字段导出到 Excel 文件。

**使用统一命令行接口**：
```bash
python src/main.py export-excel --articles out/articles --output out/metadata.xlsx
```

**或使用独立脚本**：
```bash
python src/export_to_excel.py --articles out/articles --output out/metadata.xlsx
```

**参数说明**：
- `--articles`: 文章目录（默认：`out/articles`）
- `--output`: 输出 Excel 文件路径（默认：`out/articles_metadata.xlsx`）

**输出格式**：
- Excel 文件包含所有提取的字段作为列
- 每行对应一篇文章
- 列顺序：文章编号、标题、英文标题、作者、英文作者、作者单位、英文作者单位、DOI、分类、起始页、结束页、摘要、英文摘要、关键词、英文关键词、中图分类号、文献标志码、基金项目、作者简介、通信作者、收稿日期、参考文献、编辑

**依赖**：需要安装 `pandas` 和 `openpyxl`
```bash
python3 -m pip install pandas openpyxl
```

### 4. 拆分 PDF

根据文章页码信息将 PDF 文件拆分为单篇文章 PDF。

**使用统一命令行接口**：
```bash
python src/main.py split-pdf --pdf src/test.pdf --articles out/articles --output out/pdfs
```

**或使用独立脚本**：
```bash
python src/split_pdf.py --pdf src/test.pdf --articles out/articles --output out/pdfs
```

**参数说明**：
- `--pdf`: PDF 文件路径（默认：`src/test.pdf`）
- `--articles`: 文章目录（默认：`out/articles`）
- `--output`: 输出目录（默认：`out/pdfs`）
- `--skip-special`: 跳过特殊页面标记（如"封二"），默认为 True

**工作原理**：
- 从文章文本文件中提取起始页和结束页信息
- 根据页码范围从源 PDF 中提取相应页面
- 保存为独立的 PDF 文件（`article_001.pdf`、`article_002.pdf` 等）

**依赖**：需要安装 `pypdf`
```bash
python3 -m pip install pypdf
```

## 项目结构

```
src/
├── main.py                    # 统一命令行接口
├── article_splitter.py        # 文章拆分器（可配置规则）
├── split_articles.py          # 文章拆分脚本（独立使用）
├── split_config.json          # 文章拆分配置文件
├── split_pdf.py               # PDF 拆分脚本
├── pdf_split_config.json      # PDF 拆分配置文件（页码偏移等）
├── export_to_excel.py        # Excel 导出脚本
└── extractors/                # 提取器模块
    ├── __init__.py
    ├── base.py                # 提取器基类
    ├── registry.py            # 提取器注册表
    ├── processor.py           # 文章处理器
    ├── config_loader.py       # JSON 配置加载器
    ├── strategies.py          # 提取策略
    ├── generic.py            # 通用提取器
    └── extractors_config.json # 提取器配置文件
```

## 配置说明

### 文章拆分配置 (`src/split_config.json`)

定义如何识别和拆分文章：

- **separator_rule**: 分隔符规则（如何识别文章之间的分隔线）
- **pre_process**: 预处理选项（规范化行结束符等）
- **post_process**: 后处理选项（去除首尾空白行等）
- **output**: 输出配置（文件名模式、编码等）

### 提取器配置 (`src/extractors/extractors_config.json`)

定义所有字段的提取规则，支持：

- **策略类型**：`regex`（正则）、`marker`（标记）、`line_based`（基于行）、`position_based`（基于位置）、`composite`（组合）、`conditional`（条件）
- **后处理**：`normalize_spaces`、`replace`、`replace_regex`、`remove_all_spaces`、`chain`（链式）、`conditional`（条件）、`parallel`（并行）

### PDF 拆分配置 (`src/pdf_split_config.json`)

定义 PDF 拆分相关参数：

- **page_offset**: 页码偏移量（用于补偿实际 PDF 页码与文章页码的偏差）
- **skip_special**: 是否跳过特殊页面标记（如"封二"）

## 完整工作流程示例

```bash
# 1. 拆分文章
python src/main.py split-articles --input src/test.fbd --output out/articles

# 2. 导出所有字段到 Excel
python src/main.py export-excel --articles out/articles --output out/metadata.xlsx

# 3. 拆分 PDF（从文章文本提取页码）
python src/main.py split-pdf --pdf src/test.pdf --articles out/articles --output out/pdfs

# 或者：提取单个字段
python src/main.py extract title --articles out/articles --output out/titles.txt
```

## 依赖库

在使用脚本之前，可能需要安装一些 Python 包。运行诊断脚本检查：

```bash
python3 check_dependencies.py
```

这会显示缺少哪些包并提供安装说明。

**主要依赖**：
- **pypdf**：用于 PDF 拆分（`python3 -m pip install pypdf`）
- **pandas** 和 **openpyxl**：用于 Excel 导出（`python3 -m pip install pandas openpyxl`）

## 注意事项

- 文章通过分隔符行识别（默认是仅包含连字符的行，忽略周围空格）
- 拆分器会保留每篇文章的原始文本，但会去除每篇文章的首尾空白行
- 所有提取规则通过 JSON 配置文件定义，可以根据需要修改配置文件来调整提取逻辑
- 支持从 Excel 文件读取页码信息进行 PDF 拆分（优先使用 Excel，如果不存在则从文本文件提取）

## 项目改进历程

### 已完成的功能

1. ✅ **面向对象架构重构**：采用清晰的类层次结构，易于扩展和维护
2. ✅ **JSON 配置驱动**：所有提取规则通过 JSON 配置文件定义，无需修改代码
3. ✅ **统一命令行接口**：通过 `main.py` 提供统一的命令入口
4. ✅ **灵活的提取策略**：支持正则、标记、基于行、基于位置、组合、条件等多种策略
5. ✅ **强大的后处理**：支持链式、条件、并行等多种后处理组合方式
6. ✅ **可配置的文章拆分**：支持自定义分隔符规则和预处理/后处理选项
7. ✅ **PDF 拆分增强**：支持从 Excel 读取页码、页码偏移、封面检测等功能
8. ✅ **完整的字段提取**：支持 23 个字段的提取，包括中英文标题、作者、摘要、关键词等

### 未来可能的改进

- 支持更多数据格式的导出（JSON、CSV 等）
- 添加数据验证功能，确保提取的数据质量
- 支持批量处理多个期刊文件
- 添加 Web 界面或 API 接口
- 支持自定义提取器插件系统
