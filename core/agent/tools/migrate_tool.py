# -*- coding: utf-8 -*-
"""
迁移工具
封装 MigrationEngine 为 Agent 可调用的工具
"""

import json
from pathlib import Path
from typing import Dict, Any

from core.agent.tools.base import BaseTool, ToolResult
from core.analyzer.python_analyzer import PyTorchAnalyzer
from core.migration.migration_engine import MigrationEngine


class MigrateTool(BaseTool):
    """CUDA 代码迁移工具"""

    name = "migrate_code"
    description = (
        "将 PyTorch CUDA 代码迁移到 Ascend NPU。"
        "支持预览差异（dry_run）和实际执行迁移。"
        "仅对知识库中 HIGH/MEDIUM 置信度的 API 进行迁移，"
        "UNKNOWN API 会标记但不自动迁移。"
    )
    parameters = {
        "type": "object",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "要迁移的 Python 文件路径",
            },
            "dry_run": {
                "type": "boolean",
                "description": "是否仅预览，不实际写入（默认 True）",
            },
            "project_path": {
                "type": "string",
                "description": "项目根目录（用于加载分析结果）",
            },
        },
        "required": ["file_path"],
    }

    def __init__(self):
        self.analyzer = PyTorchAnalyzer()
        self.migration_engine = MigrationEngine()

    def execute(self, file_path: str = None, dry_run: bool = True, project_path: str = None, **kwargs) -> ToolResult:
        """
        执行代码迁移
        """
        try:
            if not file_path:
                return ToolResult(success=False, error="缺少 file_path 参数")

            f = Path(file_path)
            if not f.exists():
                return ToolResult(success=False, error=f"文件不存在: {file_path}")

            # 分析文件
            analysis_result = self.analyzer.analyze_file(file_path)

            if dry_run:
                # 仅预览
                _, changes, warnings, unknown_apis = self.migration_engine.preview_migration(
                    file_path, analysis_result
                )
                content = self._format_preview(file_path, changes, warnings, unknown_apis)
                return ToolResult(success=True, content=content)
            else:
                # 执行迁移
                migration_result = self.migration_engine.migrate_file(file_path, analysis_result, dry_run=False)
                content = self._format_migration_result(migration_result)
                return ToolResult(success=migration_result.success, content=content)

        except Exception as e:
            return ToolResult(success=False, error=f"迁移失败: {str(e)}")

    def _format_preview(self, file_path: str, changes, warnings, unknown_apis) -> str:
        """格式化预览结果"""
        lines = [f"迁移预览: {file_path}", "=" * 60]

        lines.append(f"\n📝 将要修改 ({len(changes)} 处):")
        for i, change in enumerate(changes[:20], 1):
            conf_emoji = {"HIGH": "🟢", "MEDIUM": "🟡", "LOW": "🔴"}.get(change.confidence.value, "⚪")
            lines.append(f"  {i}. {conf_emoji} 第 {change.line_number} 行 [{change.rule_name}]")
            lines.append(f"     原: {change.original_code[:60]}")
            lines.append(f"     新: {change.migrated_code[:60]}")

        if len(changes) > 20:
            lines.append(f"  ... 还有 {len(changes) - 20} 处修改")

        if warnings:
            lines.append(f"\n⚠️  警告 ({len(warnings)}):")
            for w in warnings[:5]:
                lines.append(f"  - [{w.rule_id}] {w.title}: {w.description}")

        if unknown_apis:
            lines.append(f"\n⚠️  未知 API ({len(unknown_apis)} 个，需人工处理):")
            for u in unknown_apis[:10]:
                lines.append(f"  第 {u.line_number} 行: {u.original_api}")
                if u.suggestion:
                    lines.append(f"    建议: {u.suggestion}")

        return "\n".join(lines)

    def _format_migration_result(self, result) -> str:
        """格式化迁移结果"""
        lines = [f"迁移完成: {result.file_path}", "=" * 60]
        lines.append(f"\n状态: {'✅ 成功' if result.success else '❌ 失败'}")
        lines.append(f"修改数: {len(result.changes)}")
        lines.append(f"警告数: {len(result.warnings)}")
        lines.append(f"未知 API: {len(result.unknown_apis)}")

        if result.error_message:
            lines.append(f"\n❌ 错误: {result.error_message}")

        if result.unknown_apis:
            lines.append(f"\n⚠️  以下 API 未被迁移，需人工处理:")
            for u in result.unknown_apis:
                lines.append(f"  - {u.original_api} (第 {u.line_number} 行)")

        return "\n".join(lines)
