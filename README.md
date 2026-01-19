# Journal Article Splitter

This project stores journal issue metadata in `src/test.fbd`. Each article inside that file is separated by a line that contains only hyphens. Use the provided Python script to split the combined file into individual article files.

## Files
- `src/test.fbd`: Source file with multiple articles concatenated, separated by lines of only hyphens.
- `src/split_articles.py`: Utility script that splits the source file into individual article text files.
- `src/extract_numbers.py`: Utility script that reads split article files and extracts the article numbers (content between `文章编号：` and `DOI：`, with extra spaces removed).
- `src/extract_titles.py`: Utility script that reads split article files and extracts article titles (content after the number line and before the author line or `[摘要]` marker).
- `src/extract_english_title.py`: Utility script that reads split article files and extracts article English titles (content after the `[关键词]` or `[中图分类号]` marker and before the `[Abstract]` or `［Abstract］` marker).
- `src/extract_authors.py`: Utility script that reads split article files and extracts article authors (content after the title and before the institution line or `[摘要]` marker).
- `src/extract_english_authors.py`: Utility script that reads split article files and extracts article English authors (content after the English title and before the `[Abstract]` or `［Abstract］` marker, author names only, excluding affiliation information).
- `src/extract_english_affiliations.py`: Utility script that reads split article files and extracts article English author affiliations (content after the English author names and before the `[Abstract]` or `［Abstract］` marker).
- `src/extract_doi.py`: Utility script that reads split article files and extracts article DOI (content after `DOI：` marker in the article number line).
- `src/extract_affiliations.py`: Utility script that reads split article files and extracts author affiliations (content after the author line and before the `[摘要]` marker).
- `src/extract_categories.py`: Utility script that reads split article files and extracts article categories (content between `·` markers, typically at the beginning of articles).
- `src/extract_start_page.py`: Utility script that reads split article files and extracts article start page numbers (formatted as "P" followed by digits, e.g., "P803", or special markers like "封二").
- `src/extract_end_page.py`: Utility script that calculates article end page numbers from start pages and page counts found in article numbers (end page = start page + page count - 1).
- `src/extract_abstract.py`: Utility script that reads split article files and extracts article abstracts (content after the `[摘要]` or `［摘要］` marker and before the `[关键词]` or `［关键词］` marker).
- `src/extract_english_abstract.py`: Utility script that reads split article files and extracts article English abstracts (content after the `[Abstract]` or `［Abstract］` marker and before the `[Keywords]` or `［Keywords］` marker).
- `src/extract_keywords.py`: Utility script that reads split article files and extracts article keywords (content after the `[关键词]` or `［关键词］` marker and before the `[中图分类号]` or `［中图分类号］` marker).
- `src/extract_english_keywords.py`: Utility script that reads split article files and extracts article English keywords (content after the `[Keywords]` or `［Keywords］` marker and before the next section marker such as `[基金项目]` or `[作者简介]`, or empty line followed by Chinese text).
- `src/extract_classification.py`: Utility script that reads split article files and extracts article classification numbers (content after the `[中图分类号]` or `［中图分类号］` marker and before the `[文献标志码]` or `［文献标志码］` marker).
- `src/extract_literature_code.py`: Utility script that reads split article files and extracts article literature codes (content after the `[文献标志码]` or `［文献标志码］` marker).
- `src/extract_references.py`: Utility script that reads split article files and extracts article references (content after the `参考文献` section header and before the `[编辑]` or `［编辑］` marker or end of file).
- `src/extract_editor.py`: Utility script that reads split article files and extracts article editor information (content after the `[编辑]` or `［编辑］` marker, typically at the end of the article).
- `src/extract_funding.py`: Utility script that reads split article files and extracts article funding information (content after the `[基金项目]` or `［基金项目］` marker and before the next section marker such as `[作者简介]`, `[通信作者]`, or `[收稿日期]`).
- `src/extract_author_bio.py`: Utility script that reads split article files and extracts article author biography (content after the `[作者简介]` or `［作者简介］` marker and before the next section marker such as `[通信作者]`, `[通讯作者]`, or `[收稿日期]`).
- `src/extract_corresponding_author.py`: Utility script that reads split article files and extracts article corresponding author information (content after the `[通信作者]`, `［通信作者］`, `[通讯作者]`, or `［通讯作者］` marker and before the next section marker such as `[收稿日期]`).
- `src/extract_received_date.py`: Utility script that reads split article files and extracts article received dates (content after the `[收稿日期]` or `［收稿日期］` marker, typically in YYYY-MM-DD format).
- `src/split_pdf.py`: Utility script that splits the source PDF file (`src/test.pdf`) into individual article PDFs based on start and end page information extracted from article text files.
- `src/export_to_excel.py`: Utility script that extracts all article metadata fields and exports them to a single Excel file with one row per article.

## Dependencies

Before using the scripts, you may need to install some Python packages. Run the diagnostic script to check:

```bash
python3 check_dependencies.py
```

This will show which packages are missing and provide installation instructions.

## Usage
Run the splitter from the project root:

```bash
python src/split_articles.py --input src/test.fbd --output out/articles
```

### Arguments
- `--input`: Path to the `.fbd` source file. Defaults to `src/test.fbd`.
- `--output`: Directory to save the split article files. Defaults to `out/articles`. The directory is created if it does not exist.

### Output
- The script saves each article as `article_XXX.txt` inside the output directory (`XXX` starts at `001`). It also prints how many articles were extracted.

### Extract article numbers
After splitting, run:

```bash
python src/extract_numbers.py --articles out/articles --output out/article_numbers.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted numbers; if omitted, results print to stdout.

### Extract article titles
After splitting, run:

```bash
python src/extract_titles.py --articles out/articles --output out/article_titles.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted titles; if omitted, results print to stdout.

### Extract article English titles
After splitting, run:

```bash
python src/extract_english_title.py --articles out/articles --output out/article_english_titles.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted English titles; if omitted, results print to stdout.
- **Note**: English titles are extracted from the content after the `[关键词]` or `[中图分类号]` marker and before the `[Abstract]` or `［Abstract］` marker. The script automatically separates the title from author names and affiliation information.

### Extract article authors
After splitting, run:

```bash
python src/extract_authors.py --articles out/articles --output out/article_authors.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted authors; if omitted, results print to stdout.

### Extract article English authors
After splitting, run:

```bash
python src/extract_english_authors.py --articles out/articles --output out/article_english_authors.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted English authors; if omitted, results print to stdout.
- **Note**: English authors are extracted from the content after the English title and before the `[Abstract]` or `［Abstract］` marker. Only author names (in all caps) are extracted, excluding affiliation information. For affiliation information, use `extract_english_affiliations.py`.

### Extract article English author affiliations
After splitting, run:

```bash
python src/extract_english_affiliations.py --articles out/articles --output out/article_english_affiliations.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted English affiliations; if omitted, results print to stdout.
- **Note**: English author affiliations are extracted from the content after the English author names (after the period) and before the `[Abstract]` or `［Abstract］` marker. Multiple affiliations (separated by semicolons) are preserved.

### Extract article DOI
After splitting, run:

```bash
python src/extract_doi.py --articles out/articles --output out/article_doi.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted DOI; if omitted, results print to stdout.

### Extract author affiliations
After splitting, run:

```bash
python src/extract_affiliations.py --articles out/articles --output out/article_affiliations.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted affiliations; if omitted, results print to stdout.

### Extract article categories
After splitting, run:

```bash
python src/extract_categories.py --articles out/articles --output out/article_categories.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted categories; if omitted, results print to stdout.

### Extract article start pages
After splitting, run:

```bash
python src/extract_start_page.py --articles out/articles --output out/article_start_pages.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted start pages; if omitted, results print to stdout.

### Extract article end pages
After splitting, run:

```bash
python src/extract_end_page.py --articles out/articles --output out/article_end_pages.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted end pages; if omitted, results print to stdout.
- **Note**: End pages are calculated from start pages and page counts found in article numbers. The formula is: end page = start page + page count - 1. For articles with special start page markers (like "封二"), end page cannot be calculated and will be empty.

### Extract article abstracts
After splitting, run:

```bash
python src/extract_abstract.py --articles out/articles --output out/article_abstracts.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted abstracts; if omitted, results print to stdout (long abstracts are printed on separate lines for readability).

### Extract article English abstracts
After splitting, run:

```bash
python src/extract_english_abstract.py --articles out/articles --output out/article_english_abstracts.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted English abstracts; if omitted, results print to stdout (long abstracts are printed on separate lines for readability).
- **Note**: English abstracts are extracted from the `[Abstract]` or `［Abstract］` marker and before the `[Keywords]` or `［Keywords］` marker. Multi-line abstracts are automatically merged.

### Extract article keywords
After splitting, run:

```bash
python src/extract_keywords.py --articles out/articles --output out/article_keywords.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted keywords; if omitted, results print to stdout.

### Extract article English keywords
After splitting, run:

```bash
python src/extract_english_keywords.py --articles out/articles --output out/article_english_keywords.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted English keywords; if omitted, results print to stdout.
- **Note**: English keywords are extracted from the `[Keywords]` or `［Keywords］` marker and before the next section marker such as `[基金项目]` or `[作者简介]`, or empty line followed by Chinese text.

### Extract article classification numbers
After splitting, run:

```bash
python src/extract_classification.py --articles out/articles --output out/article_classifications.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted classification numbers; if omitted, results print to stdout.

### Extract article literature codes
After splitting, run:

```bash
python src/extract_literature_code.py --articles out/articles --output out/article_literature_codes.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted literature codes; if omitted, results print to stdout.

### Extract article references
After splitting, run:

```bash
python src/extract_references.py --articles out/articles --output out/article_references.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted references; if omitted, results print to stdout.
- **Note**: References are extracted with their original formatting preserved (including line breaks). Each article's references are separated by a clear marker in the output file.

### Extract article editor information
After splitting, run:

```bash
python src/extract_editor.py --articles out/articles --output out/article_editors.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted editor information; if omitted, results print to stdout.
- **Note**: Editor information is extracted from the `[编辑]` or `［编辑］` marker, typically at the end of the article after the references section.

### Extract article funding information
After splitting, run:

```bash
python src/extract_funding.py --articles out/articles --output out/article_funding.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted funding information; if omitted, results print to stdout.
- **Note**: Funding information is extracted from the `[基金项目]` or `［基金项目］` marker. If an article has no funding information, the result will be empty.

### Extract article author biography
After splitting, run:

```bash
python src/extract_author_bio.py --articles out/articles --output out/article_author_bios.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted author biography; if omitted, results print to stdout.
- **Note**: Author biography is extracted from the `[作者简介]` or `［作者简介］` marker. Multi-line author biography is automatically merged. If an article has no author biography, the result will be empty.

### Extract article corresponding author information
After splitting, run:

```bash
python src/extract_corresponding_author.py --articles out/articles --output out/article_corresponding_authors.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted corresponding author information; if omitted, results print to stdout.
- **Note**: Corresponding author information is extracted from the `[通信作者]`, `［通信作者］`, `[通讯作者]`, or `［通讯作者］` marker. Multiple corresponding authors (separated by semicolons) are preserved. If an article has no corresponding author, the result will be empty.

### Extract article received dates
After splitting, run:

```bash
python src/extract_received_date.py --articles out/articles --output out/article_received_dates.txt
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Optional file to save the extracted received dates; if omitted, results print to stdout.
- **Note**: Received dates are extracted from the `[收稿日期]` or `［收稿日期］` marker. The date format is normalized to YYYY-MM-DD. If an article has no received date, the result will be empty.

### Split PDF into individual article PDFs
After extracting start and end pages, run:

```bash
python src/split_pdf.py --pdf src/test.pdf --articles out/articles --output out/pdfs
```

- `--pdf`: Path to the source PDF file (default: `src/test.pdf`).
- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Directory to save split PDFs (default: `out/pdfs`). The directory is created if it does not exist.
- `--skip-special`: Skip articles with special page markers like "封二" (default: True).
- **Note**: This script requires the `pypdf` library.
  - **安装方法**：使用与运行脚本相同的 Python 解释器安装：
    ```bash
    python3 -m pip install pypdf
    ```
  - **如果安装后仍然提示找不到模块**：
    1. 确保使用 `python3 -m pip` 而不是 `pip` 或 `pip3`
    2. 检查 Python 版本是否一致：`python3 --version` 和 `python3 -m pip --version`
    3. 如果使用虚拟环境，请先激活虚拟环境
    4. 尝试使用 `--user` 参数：`python3 -m pip install --user pypdf`
    5. 运行诊断脚本检查：`python3 check_dependencies.py`
  - The script automatically extracts start and end page information from article text files and splits the PDF accordingly. Articles with special page markers (like "封二") or invalid page ranges are skipped by default.

### Export all fields to Excel
To export all extracted metadata fields to a single Excel file, run:

```bash
python src/export_to_excel.py --articles out/articles --output out/articles_metadata.xlsx
```

- `--articles`: Directory containing the split `article_XXX.txt` files (default: `out/articles`).
- `--output`: Output Excel file path (default: `out/articles_metadata.xlsx`).
- **Note**: This script requires the `pandas` and `openpyxl` libraries.
  - **安装方法**：使用与运行脚本相同的 Python 解释器安装：
    ```bash
    python3 -m pip install pandas openpyxl
    ```
  - **如果安装后仍然提示找不到模块**：参考上面的 PDF 拆分脚本的安装说明。
  - The script extracts all metadata fields (article number, titles, authors, affiliations, DOI, abstracts, keywords, classification, references, funding, etc.) and combines them into a single Excel file with one row per article.

## Notes
- Articles are detected by separator lines that consist solely of hyphens (ignoring surrounding whitespace). Multiple separator lines in a row are treated as a single boundary.
- The splitter keeps the original text for each article but trims leading and trailing blank lines per article.

## Post-task reflection
- Initial version focuses on reliable splitting with minimal assumptions. Future improvements could include validation that each article contains expected metadata fields and exporting JSON alongside plain text for easier downstream processing.
- Added extractors to pull `文章编号` values (content between `文章编号：` and `DOI：` with normalized spacing), article titles (content after the number line and before the author line), article English titles (content after the `[关键词]` or `[中图分类号]` marker and before the `[Abstract]` or `［Abstract］` marker, automatically separated from author names), article authors (content after the title and before the institution line), article English authors (content after the English title and before the `[Abstract]` or `［Abstract］` marker, author names only, excluding affiliation information), article English author affiliations (content after the English author names and before the `[Abstract]` or `［Abstract］` marker), article DOI (content after `DOI：` marker), author affiliations (content after the author line and before the `[摘要]` marker), article categories (content between `·` markers at the beginning of articles), article start pages (formatted as "P" followed by digits or special markers like "封二"), article end pages (calculated from start pages and page counts), article abstracts (content after the `[摘要]` or `［摘要］` marker and before the `[关键词]` or `［关键词］` marker), article English abstracts (content after the `[Abstract]` or `［Abstract］` marker and before the `[Keywords]` or `［Keywords］` marker), article keywords (content after the `[关键词]` or `［关键词］` marker and before the `[中图分类号]` or `［中图分类号］` marker), article English keywords (content after the `[Keywords]` or `［Keywords］` marker and before the next section marker or empty line followed by Chinese text), article classification numbers (content after the `[中图分类号]` or `［中图分类号］` marker and before the `[文献标志码]` or `［文献标志码］` marker), article literature codes (content after the `[文献标志码]` or `［文献标志码］` marker), article references (content after the `参考文献` section header and before the `[编辑]` or `［编辑］` marker or end of file), article editor information (content after the `[编辑]` or `［编辑］` marker, typically at the end of the article), article funding information (content after the `[基金项目]` or `［基金项目］` marker and before the next section marker), article author biography (content after the `[作者简介]` or `［作者简介］` marker and before the next section marker), article corresponding author information (content after the `[通信作者]`, `［通信作者］`, `[通讯作者]`, or `［通讯作者］` marker and before the next section marker), and article received dates (content after the `[收稿日期]` or `［收稿日期］` marker, normalized to YYYY-MM-DD format). A next step could be exporting a structured CSV/JSON with all metadata fields combined.
# 项目简介
- 目标：从 `src/test.fbd` 杂志排版源文件中自动拆分并提取每篇文章的正文内容。
- 核心脚本：`src/extract_fbd_articles.py`（Python 3，无额外依赖）。

# 使用步骤（面向零基础同学）
1. 电脑需要有 Python 3（macOS 默认已带，若没有可以去 python.org 下载）。
2. 打开终端，进入项目目录：
   - `cd /Users/yuwenshenbing/Documents/code/youthank/journal`
3. 运行脚本（示例）：
   - `python src/extract_fbd_articles.py --input src/test.fbd --out-dir output --json`
4. 查看结果：
   - `output/article_1.txt`、`output/article_2.txt` … 每个文件是一篇文章的正文。
   - 若加了 `--json`，还会生成 `output/articles.json`，里面包含标题猜测和正文。

# 脚本做了什么（浅显版）
- 读取 `test.fbd` 原始内容，用 `gb18030` 解码并自动忽略无法识别的符号。
- 利用版式标记 `BT(...MZ(1H` 定位每篇文章开头，再按位置切分全文。
- 清洗版式控制符，仅保留中文、英文、数字和常见标点，压缩多余空格换行。
- 为每段内容猜一个标题（取首行文本），然后按篇序号存盘。

# 命令参数
- `--input`：输入文件路径，默认 `src/test.fbd`。
- `--out-dir`：输出目录，默认 `output`，会自动创建。
- `--json`：可选，生成含标题与正文的 `articles.json` 方便后续处理。

# 已知局限与改进想法
- 文章起始标记基于当前文件的版式编码（`BT(...MZ(1H`）；若遇到其他刊物格式，需要调整正则。
- 文本清洗为“尽量保留正文，去掉控制符”，但极个别特殊符号可能被删除，可根据需要放宽保留字符集。
- 标题是依据清洗后首行猜测的，若想更准，可根据具体刊物规则（如作者行、摘要标记）进一步优化。

# 本次交付后复盘
- 完成内容：新建 README，给出全流程说明；编写 Python 脚本实现文章拆分、清洗与输出。
- 后续可做：加入简单单元测试；把提取逻辑做成模块/命令行工具；支持用户自定义正则和字符保留表。
