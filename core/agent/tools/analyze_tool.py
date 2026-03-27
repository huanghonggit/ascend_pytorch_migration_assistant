# -*- coding: utf-8 -*-
"""
分析工具
封装 PyTorchAnalyzer 为 Agent 可调用的工具
"""

import json
from pathlib import Path
from typing import Dict, Any

from core.agent.tools.base import BaseTool, ToolResult
from core.analyzer.python_analyzer import PyTorchAnalyzer, ProjectAnalysisResult


class AnalyzeTool(BaseTool):
    """CUDA 代码分析工具"""

    name = "analyze_project"
    description = (
        "分析 PyTorch 项目中的 CUDA API 使用情况。"
        "返回项目中所有 CUDA API 调用、未匹配规则、依赖项等信息。"
        "适用于：用户想了解项目中有哪些 CUDA 代码需要迁移。"
    )
    parameters = {
        "type": "object",
        "properties": {
            "project_path": {
                "type": "string",
                "description": "Python 项目路径（包含 .py 文件的目录）",
            },
            "file_path": {
                "type": "string",
                "description": "单个文件路径（可选，不填则分析整个项目）",
            },
        },
        "required": ["project_path"],
    }

    def __init__(self):
        self.analyzer = PyTorchAnalyzer()

    def execute(self, project_path: str = None, file_path: str = None, **kwargs) -> ToolResult:
        """
        执行项目/文件分析

        Args:
            project_path: 项目根目录路径
            file_path: 单个文件路径（可选）
        """
        try:
            if not project_path:
                return ToolResult(success=False, error="缺少 project_path 参数")

            project_dir = Path(project_path)
            if not project_dir.exists():
                return ToolResult(success=False, error=f"项目路径不存在: {project_path}")

            if file_path:
                # 分析单个文件
                result = self.analyzer.analyze_file(file_path)
                content = self._format_file_result(result)
            else:
                # 分析整个项目
                result = self.analyzer.analyze_project(project_path)
                content = self._format_project_result(result)

            return ToolResult(success=True, content=content)

        except Exception as e:
            return ToolResult(success=False, error=f"分析失败: {str(e)}")

    def _format_file_result(self, result) -> str:
        """格式化单个文件的分析结果"""
        lines = [f"文件: {result.file_path}", "=" * 60]

        if result.imports:
            lines.append(f"\n检测到的 CUDA 相关导入 ({len(result.imports)}):")
            for imp in result.imports[:10]:
                lines.append(f"  - {imp}")
            if len(result.imports) > 10:
                lines.append(f"  ... 还有 {len(result.imports) - 10} 个")

        if result.cuda_api_calls:
            lines.append(f"\nCUDA API 调用 ({len(result.cuda_api_calls)} 个):")
            for api in result.cuda_api_calls:
                rule_info = ""
                if api.matched_rule:
                    rule_info = f" → {api.matched_rule.target_api} (置信度: {api.matched_rule.confidence.value})"
                elif api.is_cuda_api:
                    rule_info = " [未知 API]"
                lines.append(f"  第 {api.line_number} 行: {api.api_name}{rule_info}")

        if result.unknown_apis:
            lines.append(f"\n⚠️  未识别 API ({len(result.unknown_apis)} 个，需人工审查):")
            for api in result.unknown_apis:
                lines.append(f"  第 {api.line_number} 行: {api.api_name}")

        if result.warnings:
            lines.append(f"\n⚠️  警告 ({len(result.warnings)}):")
            for w in result.warnings[:5]:
                lines.append(f"  - {w}")

        lines.append(f"\n可自动迁移: {'是' if result.can_auto_migrate else '否'}")
        lines.append(f"需人工审查: {'是' if result.requires_manual_review else '否'}")

        return "\n".join(lines)

    def _format_project_result(self, result: ProjectAnalysisResult) -> str:
        """格式化项目分析结果"""
        lines = [f"项目分析报告: {result.project_path}", "=" * 60]
        lines.append(f"\n📊 统计概览:")
        lines.append(f"  - Python 文件总数: {len(result.files)}")
        lines.append(f"  - CUDA API 调用总数: {result.total_cuda_apis}")
        lines.append(f"  - 可自动迁移: {result.auto_migratable_count}")
        lines.append(f"  - 需人工审查: {result.requires_manual_count}")
        lines.append(f"  - 警告数量: {result.warnings_count}")
        lines.append(f"  - 复杂度: {result.complexity_score}")
        lines.append(f"  - 预估迁移工作量: {result.estimated_effort}")

        # 显示前 5 个文件
        if result.files:
            lines.append(f"\n📁 文件详情（前 {min(5, len(result.files))} 个）:")
            for f in result.files[:5]:
                lines.append(f"  {f.file_path}")
                lines.append(f"    API 调用: {len(f.cuda_api_calls)}, "
                             f"未知: {len(f.unknown_apis)}, "
                             f"警告: {len(f.warnings)}")

        if result.requires_manual_count > 0:
            lines.append(f"\n⚠️  存在 {result.requires_manual_count} 个 API 需要人工审查")
            lines.append("  建议在知识库页面查看详细规则")

        return "\n".join(lines)
