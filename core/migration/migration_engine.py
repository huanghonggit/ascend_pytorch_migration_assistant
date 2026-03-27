# -*- coding: utf-8 -*-
"""
迁移引擎
基于规则的代码迁移
核心原则：准确性优先 - 不确定的绝不自动迁移
"""

import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field

from knowledge_base import (
    get_knowledge_base, MigrationRule, ConfidenceLevel,
    WarningItem, UnknownAPIItem, Source
)
from core.analyzer.python_analyzer import FileAnalysisResult, APICall


@dataclass
class MigrationChange:
    """迁移变更"""
    line_number: int
    original_code: str
    migrated_code: str
    rule_id: str
    rule_name: str
    confidence: ConfidenceLevel
    source_url: Optional[str] = None
    warning_message: Optional[str] = None
    requires_confirmation: bool = False


@dataclass
class FileMigrationResult:
    """文件迁移结果"""
    file_path: str
    changes: List[MigrationChange] = field(default_factory=list)
    warnings: List[WarningItem] = field(default_factory=list)
    unknown_apis: List[UnknownAPIItem] = field(default_factory=list)
    success: bool = True
    error_message: Optional[str] = None


@dataclass
class ProjectMigrationResult:
    """项目迁移结果"""
    project_path: str
    files_migrated: int = 0
    total_changes: int = 0
    warnings_count: int = 0
    unknown_apis_count: int = 0
    file_results: List[FileMigrationResult] = field(default_factory=list)


class MigrationEngine:
    """迁移引擎"""

    def __init__(self):
        self.knowledge_base = get_knowledge_base()

    def migrate_file(
        self,
        file_path: str,
        analysis_result: FileAnalysisResult,
        dry_run: bool = False
    ) -> FileMigrationResult:
        """迁移单个文件"""
        result = FileMigrationResult(file_path=file_path)

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            # 按行应用迁移规则
            migrated_lines = lines.copy()
            applied_changes = []

            for api_call in analysis_result.cuda_api_calls:
                line_idx = api_call.line_number - 1
                line = lines[line_idx]

                if api_call.matched_rule:
                    rule = api_call.matched_rule

                    # 准确性优先原则：不自动处理不确定的情况
                    if rule.confidence == ConfidenceLevel.UNKNOWN:
                        # 未知API，只记录不迁移
                        result.unknown_apis.append(UnknownAPIItem(
                            original_api=api_call.api_name,
                            context=api_call.context,
                            file_path=file_path,
                            line_number=api_call.line_number,
                            suggestion="请查阅昇腾官方文档确定正确的迁移方式",
                            reference_url="https://www.hiascend.com/document/detail/zh/Pytorch/730/apiguide/docs/zh/apiporting/npu_api_porting.html"
                        ))
                        continue

                    # LOW 置信度需要警告
                    if rule.confidence == ConfidenceLevel.LOW:
                        result.warnings.append(WarningItem(
                            rule_id=rule.id,
                            severity="warning",
                            title=f"低置信度迁移: {rule.name}",
                            description=rule.behavioral_notes or "此规则来自社区，未官方验证",
                            original_code=api_call.api_name,
                            suggested_replacement=rule.target_api,
                            source=rule.source,
                            check_instructions="请手动验证此迁移的正确性",
                            requires_manual_check=True
                        ))

                    # 应用迁移
                    new_line = self._apply_rule(line, rule)
                    if new_line != line:
                        migrated_lines[line_idx] = new_line
                        applied_changes.append(MigrationChange(
                            line_number=api_call.line_number,
                            original_code=line.strip(),
                            migrated_code=new_line.strip(),
                            rule_id=rule.id,
                            rule_name=rule.name,
                            confidence=rule.confidence,
                            source_url=rule.source.url,
                            requires_confirmation=rule.needs_confirmation()
                        ))

                        # MEDIUM 置信度添加警告
                        if rule.confidence == ConfidenceLevel.MEDIUM:
                            result.warnings.append(WarningItem(
                                rule_id=rule.id,
                                severity="info",
                                title=f"建议验证: {rule.name}",
                                description=rule.behavioral_notes or "此API可能有行为差异",
                                original_code=api_call.api_name,
                                suggested_replacement=rule.target_api,
                                source=rule.source,
                                check_instructions="\n".join(rule.verification_checklist or []),
                                requires_manual_check=False
                            ))
                else:
                    # 未找到匹配规则
                    result.unknown_apis.append(UnknownAPIItem(
                        original_api=api_call.api_name,
                        context=api_call.context,
                        file_path=file_path,
                        line_number=api_call.line_number,
                        suggestion="知识库中暂无此API的迁移规则",
                        reference_url="https://www.hiascend.com/document/detail/zh/Pytorch/730/apiguide/docs/zh/apiporting/npu_api_porting.html"
                    ))

            result.changes = applied_changes

            # 如果不是 dry_run，写入文件
            if not dry_run and applied_changes:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.writelines(migrated_lines)

        except Exception as e:
            result.success = False
            result.error_message = str(e)

        return result

    def _apply_rule(self, line: str, rule: MigrationRule) -> str:
        """应用迁移规则到一行代码"""
        pattern = rule.source_pattern

        # 处理不同的模式
        if rule.source_pattern == "torch.cuda.empty_cache()":
            # 特殊处理：需要添加 synchronize
            return line.replace(
                "torch.cuda.empty_cache()",
                "torch.npu.synchronize(); torch.npu.empty_cache()"
            )
        elif rule.source_pattern == "nccl":
            # 特殊处理：NCCL 到 HCCL
            return line.replace("nccl", "hccl")
        else:
            # 通用替换
            escaped_pattern = re.escape(pattern)
            escaped_pattern = escaped_pattern.replace(r'\.', r'\.')

            if rule.target_api:
                return re.sub(escaped_pattern, rule.target_api, line)

        return line

    def preview_migration(
        self,
        file_path: str,
        analysis_result: FileAnalysisResult
    ) -> Tuple[str, List[MigrationChange], List[WarningItem], List[UnknownAPIItem]]:
        """
        预览迁移结果（不实际修改文件）
        返回: (预览代码, 变更列表, 警告列表, 未知API列表)
        """
        result = self.migrate_file(file_path, analysis_result, dry_run=True)

        # 读取原始文件
        with open(file_path, 'r', encoding='utf-8') as f:
            original_content = f.read()

        # 应用变更生成预览
        preview_lines = original_content.split('\n')
        for change in result.changes:
            line_idx = change.line_number - 1
            if 0 <= line_idx < len(preview_lines):
                preview_lines[line_idx] = change.migrated_code

        preview_content = '\n'.join(preview_lines)

        return (
            preview_content,
            result.changes,
            result.warnings,
            result.unknown_apis
        )

    def generate_migration_report(
        self,
        analysis_result,
        migration_results: List[FileMigrationResult]
    ) -> str:
        """生成迁移报告"""
        report_lines = [
            "# PyTorch CUDA to Ascend NPU 迁移报告",
            "",
            "## 概要",
            "",
            f"- 分析文件数: {len(analysis_result.files)}",
            f"- CUDA API 使用总数: {analysis_result.total_cuda_apis}",
            f"- 自动迁移数: {analysis_result.auto_migratable_count}",
            f"- 需人工审查数: {analysis_result.requires_manual_count}",
            f"- 迁移复杂度: {analysis_result.complexity_score}",
            "",
            "## 警告和注意事项",
            "",
        ]

        # 添加警告
        for file_result in migration_results:
            for warning in file_result.warnings:
                report_lines.append(f"### {warning.title}")
                report_lines.append(f"**文件**: {file_result.file_path}")
                report_lines.append(f"**描述**: {warning.description}")
                if warning.check_instructions:
                    report_lines.append(f"**验证步骤**:")
                    report_lines.append(warning.check_instructions)
                report_lines.append("")

        # 添加未知 API
        unknown_apis = []
        for file_result in migration_results:
            for unknown in file_result.unknown_apis:
                unknown_apis.append(unknown)

        if unknown_apis:
            report_lines.append("## 需要人工处理的 API")
            report_lines.append("")
            report_lines.append("以下 API 知识库中没有迁移规则，需要手动处理：")
            report_lines.append("")
            for unknown in unknown_apis:
                report_lines.append(f"- `{unknown.original_api}` ({unknown.file_path}:{unknown.line_number})")
                report_lines.append(f"  - 上下文: {unknown.context}")
                if unknown.reference_url:
                    report_lines.append(f"  - 参考: {unknown.reference_url}")
                report_lines.append("")

        return '\n'.join(report_lines)
