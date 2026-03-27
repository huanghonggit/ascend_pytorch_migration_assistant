#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Ascend PyTorch 迁移助手
快速启动脚本
"""

import subprocess
import sys
from pathlib import Path

# 获取项目根目录
PROJECT_ROOT = Path(__file__).parent


def check_dependencies():
    """检查依赖是否安装"""
    try:
        import streamlit
        import yaml
        print("✓ 依赖检查通过")
        return True
    except ImportError as e:
        print(f"✗ 缺少依赖: {e}")
        print("\n请运行以下命令安装依赖:")
        print(f"  pip install -r {PROJECT_ROOT / 'requirements.txt'}")
        return False


def main():
    """主函数"""
    print("=" * 50)
    print("Ascend PyTorch 迁移助手")
    print("=" * 50)

    # 检查依赖
    if not check_dependencies():
        sys.exit(1)

    # 启动 Streamlit
    print("\n启动 Web UI...")
    print("=" * 50)

    app_path = PROJECT_ROOT / "0_home.py"

    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        str(app_path),
        "--browser.gatherUsageStats", "false",
        "--theme.base", "light"
    ])


if __name__ == "__main__":
    main()
