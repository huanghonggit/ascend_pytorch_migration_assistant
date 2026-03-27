# -*- coding: utf-8 -*-
"""
调优工具
封装 TuningAgent 为 Agent 可调用的工具
"""

from pathlib import Path
from typing import Dict, Any

from core.agent.tools.base import BaseTool, ToolResult
from core.tuning import TuningAgent


class TuningTool(BaseTool):
    """迁移调优工具"""

    name = "tuning_analysis"
    description = (
        "分析 PyTorch 项目的迁移调优状态。"
        "从精度调优（AMP）、性能调优（JIT/Graph）、分布式调优（NCCL→HCCL）三个维度，"
        "评估项目调优水平（0-100分），并给出优化建议和快速见效项。"
        "适用于：用户想了解项目在昇腾 NPU 上的调优空间。"
    )
    parameters = {
        "type": "object",
        "properties": {
            "project_path": {
                "type": "string",
                "description": "Python 项目路径",
            },
            "category": {
                "type": "string",
                "description": "调优类别，可选: precision / performance / distributed（可选，不填则全分析）",
            },
        },
        "required": ["project_path"],
    }

    def __init__(self):
        self.tuning_agent = TuningAgent()

    def execute(self, project_path: str = None, category: str = None, **kwargs) -> ToolResult:
        """
        执行调优分析
        """
        try:
            if not project_path:
                return ToolResult(success=False, error="缺少 project_path 参数")

            project_dir = Path(project_path)
            if not project_dir.exists():
                return ToolResult(success=False, error=f"项目路径不存在: {project_path}")

            # 分析项目
            report = self.tuning_agent.analyze_project(project_path)

            # 如果指定了类别，只返回该类别的结果
            if category:
                content = self._format_category_result(report, category)
            else:
                content = self._format_full_report(report)

            return ToolResult(success=True, content=content)

        except Exception as e:
            return ToolResult(success=False, error=f"调优分析失败: {str(e)}")

    def _format_full_report(self, report) -> str:
        """格式化完整调优报告"""
        lines = [
            f"昇腾 PyTorch 迁移调优报告",
            f"项目: {report.project_path}",
            f"生成时间: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 60,
        ]

        lines.append(f"\n🎯 整体评分: {report.overall_score:.1f}/100 "
                     f"({report.summary.get('score_label', '')})")

        # 快速见效优化
        if report.quick_wins:
            lines.append(f"\n⚡ 快速见效优化 ({len(report.quick_wins)} 项):")
            for qw in report.quick_wins[:5]:
                lines.append(f"  • {qw['title']} | 预期收益: {qw['expected_gain']} | 难度: {qw['difficulty']}")

        # 精度调优
        if report.precision_results:
            lines.append(f"\n🎯 精度调优: {len(report.precision_results)} 个文件有问题")
            for r in report.precision_results[:3]:
                if r.issues:
                    for issue in r.issues[:3]:
                        lines.append(f"  - [{issue.get('type', '')}] {issue.get('suggestion', '')}")

        # 性能调优
        if report.performance_results:
            lines.append(f"\n🚀 性能调优: {len(report.performance_results)} 个文件有问题")
            for r in report.performance_results[:3]:
                if r.issues:
                    for issue in r.issues[:3]:
                        lines.append(f"  - [{issue.type}] {issue.suggestion}")

        # 分布式调优
        if report.distributed_results:
            lines.append(f"\n🔗 分布式调优: {len(report.distributed_results)} 个文件有问题")
            for r in report.distributed_results[:3]:
                if r.issues:
                    for issue in r.issues[:3]:
                        lines.append(f"  - [{issue.type}] {issue.suggestion}")

        # 详细建议
        if report.recommendations:
            lines.append(f"\n📋 调优建议:")
            for rec in report.recommendations[:10]:
                if isinstance(rec, str):
                    lines.append(f"  {rec}")

        return "\n".join(lines)

    def _format_category_result(self, report, category: str) -> str:
        """格式化特定类别的结果"""
        lines = [f"调优分析 - {category.upper()}", "=" * 60]

        if category == "precision":
            results = report.precision_results
            if not results:
                return "✅ 未检测到精度调优问题"
            lines.append(f"\n发现 {len(results)} 个文件涉及精度调优:")
            for r in results:
                lines.append(f"\n文件: {r.file_path}")
                lines.append(f"AMP 模式: {r.amp_mode}")
                for issue in r.issues[:5]:
                    lines.append(f"  - {issue.get('suggestion', issue.get('type', ''))}")

        elif category == "performance":
            results = report.performance_results
            if not results:
                return "✅ 未检测到性能调优问题"
            lines.append(f"\n发现 {len(results)} 个文件涉及性能调优:")
            for r in results:
                lines.append(f"\n文件: {r.file_path}")
                lines.append(f"优化级别: {r.optimization_level}")
                for issue in r.issues[:5]:
                    lines.append(f"  - [{issue.type}] {issue.suggestion}")

        elif category == "distributed":
            results = report.distributed_results
            if not results:
                return "✅ 未检测到分布式调优问题"
            lines.append(f"\n发现 {len(results)} 个文件涉及分布式调优:")
            for r in results:
                lines.append(f"\n文件: {r.file_path}")
                lines.append(f"后端: {r.backend}")
                for issue in r.issues[:5]:
                    lines.append(f"  - [{issue.type}] {issue.suggestion}")

        return "\n".join(lines)
