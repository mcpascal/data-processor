#!/usr/bin/env python3
"""Check if required dependencies are installed.

This script helps diagnose dependency installation issues.
"""

import sys
from pathlib import Path

def check_module(module_name: str, install_cmd: str) -> bool:
    """Check if a module can be imported."""
    try:
        __import__(module_name)
        print(f"✓ {module_name} 已安装")
        return True
    except ImportError:
        print(f"✗ {module_name} 未安装")
        print(f"  安装命令: {install_cmd}")
        return False

def main():
    print("检查依赖库安装情况...")
    print(f"Python 版本: {sys.version}")
    print(f"Python 路径: {sys.executable}")
    print()

    all_ok = True

    # Check pypdf
    print("1. 检查 pypdf (用于 PDF 拆分):")
    try:
        import pypdf
        print(f"   ✓ pypdf 已安装 (版本: {getattr(pypdf, '__version__', '未知')})")
    except ImportError:
        try:
            import PyPDF2
            print(f"   ✓ PyPDF2 已安装 (版本: {getattr(PyPDF2, '__version__', '未知')})")
        except ImportError:
            print("   ✗ pypdf 和 PyPDF2 都未安装")
            print("     安装命令: python3 -m pip install pypdf")
            all_ok = False

    print()

    # Check pandas and openpyxl
    print("2. 检查 pandas 和 openpyxl (用于 Excel 导出):")
    pandas_ok = check_module("pandas", "python3 -m pip install pandas openpyxl")
    openpyxl_ok = check_module("openpyxl", "python3 -m pip install openpyxl")

    if not pandas_ok or not openpyxl_ok:
        all_ok = False

    print()

    if all_ok:
        print("✓ 所有依赖库都已安装！")
        return 0
    else:
        print("✗ 部分依赖库未安装")
        print()
        print("安装建议：")
        print("  1. 确保使用正确的 Python 解释器（python3）")
        print("  2. 使用以下命令安装：")
        print("     python3 -m pip install pypdf pandas openpyxl")
        print("  3. 如果使用虚拟环境，请先激活虚拟环境")
        print("  4. 如果仍有问题，尝试：")
        print("     python3 -m pip install --user pypdf pandas openpyxl")
        return 1

if __name__ == "__main__":
    sys.exit(main())
