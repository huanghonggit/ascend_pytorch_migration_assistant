#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Ascend Skills CLI 命令行工具
支持关键词触发技能
"""

import sys
import argparse
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from core.skills import get_skills_engine


def cmd_search(args):
    """搜索技能"""
    engine = get_skills_engine()
    matches = engine.search_skills(args.query)

    if not matches:
        print(f"未找到与 '{args.query}' 相关的技能")
        return

    print(f"\n找到 {len(matches)} 个相关技能:\n")
    print("=" * 70)

    for i, match in enumerate(matches, 1):
        skill = match.skill
        confidence = "高" if match.match_score > 0.5 else "中" if match.match_score > 0.2 else "低"

        print(f"\n{i}. {skill.name} [{confidence}置信度] - {skill.category}")
        print(f"   匹配度: {match.match_score:.1%}")
        print(f"   描述: {skill.description}")
        print(f"   建议: {match.suggested_action}")

        if match.matched_keywords:
            print(f"   匹配关键词: {', '.join(match.matched_keywords)}")

        if skill.reference_urls:
            print(f"   参考文档:")
            for url in skill.reference_urls[:2]:  # 最多显示2个
                print(f"     - {url}")

    print("\n" + "=" * 70)


def cmd_list(args):
    """列出所有技能"""
    engine = get_skills_engine()
    stats = engine.get_skill_stats()

    print(f"\n技能库统计:")
    print(f"  总数: {stats['total']}")
    print(f"  关键词: {stats['total_keywords']}")
    print(f"\n按类别分布:")
    for cat, count in stats['by_category'].items():
        print(f"  - {cat}: {count}")

    print(f"\n所有技能列表:\n")

    skills = engine.get_all_skills()
    for skill in skills:
        print(f"  [{skill.category}] {skill.name}")
        print(f"    关键词: {', '.join(skill.keywords[:5])}")


def cmd_info(args):
    """显示技能详情"""
    engine = get_skills_engine()
    skill = engine.get_skill_by_name(args.name)

    if not skill:
        print(f"未找到技能: {args.name}")
        return

    print(f"\n技能详情: {skill.name}")
    print("=" * 60)
    print(f"类别: {skill.category}")
    print(f"描述: {skill.description}")
    print(f"\n关键词:")
    for kw in skill.keywords:
        print(f"  - {kw}")

    if skill.reference_urls:
        print(f"\n参考文档:")
        for url in skill.reference_urls:
            print(f"  - {url}")


def cmd_trigger(args):
    """触发技能 - 基于关键词自动推荐"""
    engine = get_skills_engine()

    print(f"\n检测到关键词: {args.query}")
    print("正在分析...\n")

    matches = engine.search_skills(args.query, threshold=args.threshold)

    if not matches:
        print("未找到匹配技能，建议:")
        print("  1. 尝试更通用的关键词")
        print("  2. 使用 'skills list' 查看所有可用技能")
        print("  3. 手动查阅昇腾官方文档")
        return

    print(f"推荐技能 ({len(matches)} 个):\n")

    for match in matches[:5]:  # 最多显示5个
        skill = match.skill
        print(f"  📌 {skill.name}")
        print(f"     {skill.description}")
        print(f"     匹配度: {match.match_score:.0%}")
        print()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="Ascend Skills 技能库 CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s search "PyTorch迁移"     # 搜索相关技能
  %(prog)s list                     # 列出所有技能
  %(prog)s info torch_npu          # 查看技能详情
  %(prog)s trigger "NPU设备查询"   # 触发技能推荐
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # search 子命令
    search_parser = subparsers.add_parser("search", help="搜索技能")
    search_parser.add_argument("query", help="搜索关键词")

    # list 子命令
    list_parser = subparsers.add_parser("list", help="列出所有技能")

    # info 子命令
    info_parser = subparsers.add_parser("info", help="查看技能详情")
    info_parser.add_argument("name", help="技能名称")

    # trigger 子命令
    trigger_parser = subparsers.add_parser("trigger", help="触发技能推荐")
    trigger_parser.add_argument("query", help="触发关键词")
    trigger_parser.add_argument("--threshold", "-t", type=float, default=0.1,
                                help="匹配阈值 (0-1)")

    args = parser.parse_args()

    if args.command == "search":
        cmd_search(args)
    elif args.command == "list":
        cmd_list(args)
    elif args.command == "info":
        cmd_info(args)
    elif args.command == "trigger":
        cmd_trigger(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
