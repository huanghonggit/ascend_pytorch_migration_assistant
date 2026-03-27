# -*- coding: utf-8 -*-
"""
迁移调优 Agent
整合精度调优、性能调优、分布式调优的智能调优引擎
基于昇腾 PyTorch 7.3.0 官方文档设计
"""

import ast
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime

from core.tuning.precision_tuner import PrecisionTuner, PrecisionTuningResult, AMPMode
from core.tuning.performance_tuner import PerformanceTuner, PerformanceTuningResult, OptimizationLevel
from core.tuning.distributed_tuner import DistributedTuner, DistributedTuningResult, DistributedBackend
from core.analyzer.python_analyzer import ProjectAnalysisResult, FileAnalysisResult
from core.skills.skills_engine import get_skills_engine


@dataclass
class TuningCategory:
    """调优分类"""
    id: str
    name: str
    name_cn: str
    description: str
    priority: int  # 1-5, 越高越重要
    skills_keywords: List[str]


@dataclass
class TuningReport:
    """完整调优报告"""
    project_path: str
    generated_at: datetime
    overall_score: float = 0.0
    precision_results: List[PrecisionTuningResult] = field(default_factory=list)
    performance_results: List[PerformanceTuningResult] = field(default_factory=list)
    distributed_results: List[DistributedTuningResult] = field(default_factory=list)
    summary: Dict = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)
    quick_wins: List[Dict] = field(default_factory=list)  # 快速见效的优化


@dataclass
class TuningSuggestion:
    """调优建议"""
    category: str  # precision / performance / distributed
    title: str
    description: str
    code_snippet: str = ""
    expected_impact: str = ""
    difficulty: str = "easy"  # easy / medium / hard
    risk: str = "low"  # low / medium / high


class TuningAgent:
    """
    迁移调优 Agent

    功能：
    1. 自动分析项目的调优需求
    2. 检测精度、性能、分布式训练问题
    3. 生成智能调优建议
    4. 集成技能库，提供操作指引
    """

    def __init__(self):
        self.precision_tuner = PrecisionTuner()
        self.performance_tuner = PerformanceTuner()
        self.distributed_tuner = DistributedTuner()
        self.skills_engine = get_skills_engine()

        # 定义调优分类
        self.tuning_categories = [
            TuningCategory(
                id="precision",
                name="Precision Tuning",
                name_cn="精度调优",
                description="混合精度训练（AMP）迁移、Loss Scale 管理、精度验证",
                priority=5,
                skills_keywords=["amp", "mixed precision", "loss scale", "fp16", "bf16", "autocast", "gradscaler"]
            ),
            TuningCategory(
                id="performance",
                name="Performance Tuning",
                name_cn="性能调优",
                description="Graph 模式、JIT 编译、内存优化、算子融合",
                priority=4,
                skills_keywords=["performance", "profiling", "graph", "compile", "optimize", "throughput"]
            ),
            TuningCategory(
                id="distributed",
                name="Distributed Tuning",
                name_cn="分布式调优",
                description="NCCL 到 HCCL 迁移、多卡训练配置、集合通信优化",
                priority=3,
                skills_keywords=["distributed", "hccl", "nccl", "multinode", "parallel", "allreduce"]
            ),
        ]

    def analyze_project(self, project_path: str) -> TuningReport:
        """分析整个项目的调优需求"""
        report = TuningReport(
            project_path=project_path,
            generated_at=datetime.now()
        )

        project_dir = Path(project_path)
        python_files = list(project_dir.rglob("*.py"))

        # 过滤非必要文件
        python_files = [
            f for f in python_files
            if not any(x in str(f) for x in ['__pycache__', '.venv', 'test_', '_test.py'])
        ]

        # 分析每个文件
        for py_file in python_files:
            file_path = str(py_file)

            # 精度调优分析
            precision_result = self.precision_tuner.analyze_file(file_path)
            if precision_result.issues or precision_result.amp_mode is not None:
                report.precision_results.append(precision_result)

            # 性能调优分析
            performance_result = self.performance_tuner.analyze_file(file_path)
            if performance_result.issues or performance_result.optimization_level != OptimizationLevel.O0:
                report.performance_results.append(performance_result)

            # 分布式调优分析
            distributed_result = self.distributed_tuner.analyze_file(file_path)
            if distributed_result.is_distributed or distributed_result.issues:
                report.distributed_results.append(distributed_result)

        # 计算整体评分
        report.overall_score = self._calculate_overall_score(report)

        # 生成摘要
        report.summary = self._generate_summary(report)

        # 生成建议
        report.recommendations = self._generate_recommendations(report)

        # 识别快速见效的优化
        report.quick_wins = self._identify_quick_wins(report)

        return report

    def analyze_file(self, file_path: str) -> Dict:
        """分析单个文件的调优需求"""
        return {
            "precision": self.precision_tuner.analyze_file(file_path).__dict__,
            "performance": self.performance_tuner.analyze_file(file_path).__dict__,
            "distributed": self.distributed_tuner.analyze_file(file_path).__dict__,
        }

    def _calculate_overall_score(self, report: TuningReport) -> float:
        """计算整体调优评分 (0-100)"""
        score = 100
        deductions = 0

        # 精度问题扣分
        for result in report.precision_results:
            for issue in result.issues:
                if issue.get("severity") == "high":
                    deductions += 15
                elif issue.get("severity") == "medium":
                    deductions += 8
                else:
                    deductions += 3

        # 性能问题扣分
        for result in report.performance_results:
            perf_score = self.performance_tuner.calculate_performance_score(result)
            deductions += (100 - perf_score) / 10

        # 分布式问题扣分
        for result in report.distributed_results:
            for issue in result.issues:
                if issue.severity == "critical":
                    deductions += 15
                elif issue.severity == "warning":
                    deductions += 8

        return max(0, min(100, score - deductions))

    def _generate_summary(self, report: TuningReport) -> Dict:
        """生成调优摘要"""
        precision_issues = sum(len(r.issues) for r in report.precision_results)
        perf_issues = sum(len(r.issues) for r in report.performance_results)
        dist_issues = sum(len(r.issues) for r in report.distributed_results)

        # 检测到的问题类型
        precision_types = []
        for r in report.precision_results:
            for issue in r.issues:
                if issue.get("type") not in precision_types:
                    precision_types.append(issue.get("type"))

        perf_types = []
        for r in report.performance_results:
            for issue in r.issues:
                if issue.type not in perf_types:
                    perf_types.append(issue.type)

        dist_types = []
        for r in report.distributed_results:
            for issue in r.issues:
                if issue.type not in dist_types:
                    dist_types.append(issue.type)

        return {
            "total_files_analyzed": (
                len(report.precision_results) +
                len(report.performance_results) +
                len(report.distributed_results)
            ),
            "issues_by_category": {
                "precision": {
                    "count": precision_issues,
                    "types": precision_types
                },
                "performance": {
                    "count": perf_issues,
                    "types": perf_types
                },
                "distributed": {
                    "count": dist_issues,
                    "types": dist_types
                }
            },
            "score_label": self._get_score_label(report.overall_score),
            "priority_actions": self._get_priority_actions(report)
        }

    def _get_score_label(self, score: float) -> str:
        """获取评分标签"""
        if score >= 90:
            return "优秀"
        elif score >= 70:
            return "良好"
        elif score >= 50:
            return "需改进"
        elif score >= 30:
            return "较差"
        else:
            return "严重问题"

    def _get_priority_actions(self, report: TuningReport) -> List[str]:
        """获取优先级行动"""
        actions = []

        # 精度问题优先级
        for r in report.precision_results:
            for issue in r.issues:
                if issue.get("severity") == "high":
                    actions.append(f"[精度-高] {issue.get('suggestion', issue.get('type', ''))}")

        # 分布式问题优先级
        for r in report.distributed_results:
            for issue in r.issues:
                if issue.severity == "critical":
                    actions.append(f"[分布式-关键] {issue.suggestion}")

        # 性能问题
        for r in report.performance_results:
            for issue in r.issues:
                if issue.severity == "critical":
                    actions.append(f"[性能-关键] {issue.suggestion}")

        return actions[:10]  # 返回前10个

    def _generate_recommendations(self, report: TuningReport) -> List[str]:
        """生成调优建议"""
        recommendations = []

        # 精度建议
        if report.precision_results:
            recommendations.append("## 精度调优建议")
            for result in report.precision_results:
                if result.amp_mode == AMPMode.PYTORCH_AMP:
                    recommendations.append("建议将 torch.cuda.amp 迁移到 torch.npu.amp")
                elif result.amp_mode == AMPMode.APEX_AMP:
                    recommendations.append("Apex AMP 不支持 NPU，建议迁移到 torch.npu.amp.GradScaler")
                recommendations.extend(result.suggestions)

        # 性能建议
        if report.performance_results:
            recommendations.append("\n## 性能调优建议")
            for result in report.performance_results:
                if result.optimization_level == OptimizationLevel.O0:
                    recommendations.append("建议启用 torch.compile() 进行 JIT 编译优化")
                recommendations.extend(result.recommendations)

        # 分布式建议
        if report.distributed_results:
            recommendations.append("\n## 分布式调优建议")
            for result in report.distributed_results:
                if result.backend == DistributedBackend.NCCL:
                    recommendations.append("建议将 NCCL 后端替换为 HCCL")
                recommendations.extend(result.suggestions)

        return recommendations

    def _identify_quick_wins(self, report: TuningReport) -> List[Dict]:
        """识别快速见效的优化（容易实施且效果明显）"""
        quick_wins = []

        # 精度类快速优化
        for result in report.precision_results:
            if result.amp_mode in [AMPMode.PYTORCH_AMP, AMPMode.APEX_AMP]:
                quick_wins.append({
                    "title": "启用 NPU AMP",
                    "category": "precision",
                    "description": "将 CUDA AMP 迁移到 NPU AMP，利用混合精度加速训练",
                    "expected_gain": "可提升 2-3 倍吞吐量",
                    "difficulty": "easy",
                    "risk": "medium"
                })

        # 性能类快速优化
        for result in report.performance_results:
            for issue in result.issues:
                if issue.type == "non_blocking":
                    quick_wins.append({
                        "title": "启用数据传输异步",
                        "category": "performance",
                        "description": "将 .to(device) 改为 .to(device, non_blocking=True)",
                        "expected_gain": "可提升 5-10% 性能",
                        "difficulty": "easy",
                        "risk": "low"
                    })
                elif issue.type == "no_compile":
                    quick_wins.append({
                        "title": "启用 torch.compile",
                        "category": "performance",
                        "description": "使用 torch.compile(model) 启用 JIT 编译",
                        "expected_gain": "可提升 10-40% 性能",
                        "difficulty": "medium",
                        "risk": "medium"
                    })

        # 分布式快速优化
        for result in report.distributed_results:
            for issue in result.issues:
                if issue.type == "nccl_backend":
                    quick_wins.append({
                        "title": "迁移到 HCCL 后端",
                        "category": "distributed",
                        "description": "将 backend='nccl' 替换为 backend='hccl'",
                        "expected_gain": "使分布式训练在 NPU 上正常工作",
                        "difficulty": "easy",
                        "risk": "medium"
                    })

        return quick_wins

    def get_skill_suggestions(self, category: str) -> List[Dict]:
        """获取技能库建议"""
        category_obj = next((c for c in self.tuning_categories if c.id == category), None)
        if not category_obj:
            return []

        suggestions = []
        for kw in category_obj.skills_keywords:
            matches = self.skills_engine.search_skills(kw, threshold=0.1)
            for match in matches:
                suggestions.append({
                    "skill_name": match.skill.name,
                    "description": match.skill.description,
                    "match_score": match.match_score,
                    "suggested_action": match.suggested_action,
                    "keywords": match.matched_keywords
                })

        return suggestions

    def generate_tuning_report_markdown(self, report: TuningReport) -> str:
        """生成 Markdown 格式的调优报告"""
        lines = [
            "# 昇腾 PyTorch 迁移调优报告",
            "",
            f"**项目路径**: {report.project_path}",
            f"**生成时间**: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}",
            f"**整体评分**: {report.overall_score:.1f}/100 ({report.summary.get('score_label', '')})",
            "",
            "---",
            "",
            "## 调优摘要",
            "",
        ]

        # 摘要表格
        lines.append("| 类别 | 问题数 | 主要问题类型 |")
        lines.append("|------|--------|-------------|")

        for cat, data in report.summary.get("issues_by_category", {}).items():
            types_str = ", ".join(data.get("types", [])[:3])
            lines.append(f"| {cat} | {data.get('count', 0)} | {types_str} |")

        lines.append("")

        # 优先级行动
        if report.summary.get("priority_actions"):
            lines.append("## 优先级行动")
            for action in report.summary["priority_actions"]:
                lines.append(f"- {action}")
            lines.append("")

        # 快速见效优化
        if report.quick_wins:
            lines.append("## 快速见效优化")
            lines.append("")
            for qw in report.quick_wins:
                lines.append(f"### {qw['title']}")
                lines.append(f"- **类别**: {qw['category']}")
                lines.append(f"- **预期收益**: {qw['expected_gain']}")
                lines.append(f"- **难度**: {qw['difficulty']}")
                lines.append(f"- **风险**: {qw['risk']}")
                lines.append("")

        # 详细建议
        lines.append("## 详细调优建议")
        for rec in report.recommendations:
            lines.append(rec)

        lines.append("")
        lines.append("---")
        lines.append(f"*报告生成时间: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}*")

        return "\n".join(lines)
