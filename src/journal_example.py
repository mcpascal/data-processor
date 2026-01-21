"""Journal 类使用示例。

展示如何使用 Journal 类来完成完整的期刊文章处理流程。
"""

from pathlib import Path
from journal import Journal


def example_basic_usage():
    """基本使用示例。"""
    # 创建 Journal 实例
    journal = Journal()
    
    # 1. 拆分文章
    print("=== 步骤 1: 拆分文章 ===")
    articles = journal.split_articles(
        input_path=Path("src/test.fbd"),
        output_dir=Path("out/articles")
    )
    print(f"成功拆分 {len(articles)} 篇文章\n")
    
    # 2. 提取单个字段
    print("=== 步骤 2: 提取标题 ===")
    titles = journal.extract_field("title", Path("out/articles"))
    for filename, title in titles[:3]:  # 只显示前3个
        print(f"{filename}: {title}")
    print()
    
    # 3. 提取所有字段
    print("=== 步骤 3: 提取所有字段 ===")
    all_data = journal.extract_all_fields(Path("out/articles"))
    print(f"成功提取 {len(all_data)} 篇文章的所有字段\n")
    
    # 4. 导出到 Excel
    print("=== 步骤 4: 导出到 Excel ===")
    journal.export_to_excel(
        output_path=Path("out/metadata.xlsx"),
        articles_dir=Path("out/articles")
    )
    print()
    
    # 5. 拆分 PDF（如果提供了 PDF 文件）
    if Path("src/test.pdf").exists():
        print("=== 步骤 5: 拆分 PDF ===")
        journal.split_pdf(
            pdf_path=Path("src/test.pdf"),
            output_dir=Path("out/pdfs"),
            articles_dir=Path("out/articles")
        )
        print()


def example_complete_workflow():
    """完整工作流程示例。"""
    journal = Journal()
    
    # 一次性完成所有步骤
    journal.process_complete_workflow(
        input_fbd=Path("src/test.fbd"),
        articles_output_dir=Path("out/articles"),
        excel_output_path=Path("out/metadata.xlsx"),
        pdf_path=Path("src/test.pdf") if Path("src/test.pdf").exists() else None,
        pdf_output_dir=Path("out/pdfs") if Path("src/test.pdf").exists() else None
    )


def example_custom_config():
    """使用自定义配置的示例。"""
    # 使用自定义配置文件
    journal = Journal(
        extractors_config_path=Path("src/extractors/extractors_config.json"),
        split_config_path=Path("src/split_config.json")
    )
    
    # 使用自定义拆分配置拆分文章
    journal.split_articles(
        input_path=Path("src/test.fbd"),
        output_dir=Path("out/articles"),
        config_path=Path("custom_split_config.json")  # 使用自定义配置
    )


if __name__ == "__main__":
    print("Journal 类使用示例\n")
    print("=" * 60)
    
    # 运行基本使用示例
    try:
        example_basic_usage()
    except FileNotFoundError as e:
        print(f"错误: {e}")
        print("请确保 src/test.fbd 文件存在")
    except Exception as e:
        print(f"错误: {e}")
