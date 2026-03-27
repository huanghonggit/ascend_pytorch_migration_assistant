#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Ascend Skills 关键词触发演示
演示如何基于用户输入自动触发相关技能
"""

import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from core.skills import get_skills_engine


def demo_keywords_trigger():
    """演示关键词触发功能"""
    print("=" * 70)
    print("Ascend Skills 关键词触发演示")
    print("=" * 70)

    engine = get_skills_engine()

    # 模拟用户输入的场景
    scenarios = [
        "我想把PyTorch代码从CUDA迁移到NPU上",
        "如何查询NPU设备状态和温度",
        "HCCL通信测试怎么做",
        "模型量化压缩用什么工具",
        "vLLM推理服务如何部署",
        "MindSpeed训练环境怎么配置",
        "Docker容器中使用NPU",
        "Triton算子GPU转NPU",
        "性能分析profiling",
        "YOLO模型端到端部署",
    ]

    print("\n模拟用户场景触发测试:\n")

    for i, scenario in enumerate(scenarios, 1):
        print(f"\n【场景 {i}】用户输入: \"{scenario}\"")
        print("-" * 60)

        matches = engine.search_skills(scenario)

        if matches:
            # 显示前3个最相关的技能
            for j, match in enumerate(matches[:3], 1):
                skill = match.skill
                print(f"  {j}. {skill.name} (匹配度: {match.match_score:.0%})")
                print(f"     类别: {skill.category}")
                print(f"     建议: {match.suggested_action}")
        else:
            print("  ❌ 未找到匹配技能")

    print("\n" + "=" * 70)
    print("演示完成")
    print("=" * 70)


def demo_cli_trigger():
    """演示CLI触发"""
    print("\n\nCLI 命令演示:\n")

    commands = [
        ("skills search PyTorch迁移", "search PyTorch迁移"),
        ("skills trigger NPU设备查询", "trigger NPU设备查询"),
        ("skills list", "list"),
    ]

    for desc, cmd in commands:
        print(f"  $ python cli.py {cmd}")
        # 这里实际调用会执行命令
        print()


if __name__ == "__main__":
    demo_keywords_trigger()
    demo_cli_trigger()
