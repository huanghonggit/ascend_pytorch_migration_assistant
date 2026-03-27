#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""项目初始化脚本"""
import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path("C:/Users/HankHuang/claude_start/ascend_pytorch_migration_assistant")

# 目录结构
DIRECTORIES = [
    "app/pages",
    "app/components",
    "core/analyzer",
    "core/migration",
    "knowledge_base/api_rules",
    "knowledge_base/behavioral_rules",
    "knowledge_base/metadata",
    "docs_updater",
    "tests",
    "config",
    "logs",
]

def create_directories():
    """创建目录结构"""
    for dir_path in DIRECTORIES:
        full_path = PROJECT_ROOT / dir_path
        full_path.mkdir(parents=True, exist_ok=True)
        print(f"Created: {full_path}")

    # 创建 __init__.py 文件
    init_files = [
        "app/__init__.py",
        "app/pages/__init__.py",
        "app/components/__init__.py",
        "core/__init__.py",
        "core/analyzer/__init__.py",
        "core/migration/__init__.py",
        "knowledge_base/__init__.py",
        "knowledge_base/base/__init__.py",
        "knowledge_base/api_rules/__init__.py",
        "knowledge_base/behavioral_rules/__init__.py",
        "knowledge_base/metadata/__init__.py",
        "docs_updater/__init__.py",
        "tests/__init__.py",
        "config/__init__.py",
    ]

    for init_file in init_files:
        full_path = PROJECT_ROOT / init_file
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.touch()
        print(f"Created: {full_path}")

if __name__ == "__main__":
    create_directories()
    print("\n项目结构创建完成！")
