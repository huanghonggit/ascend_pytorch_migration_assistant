# -*- coding: utf-8 -*-
"""
知识库查询工具
封装知识库操作为 Agent 可调用的工具
"""

from typing import Dict, Any, List

from core.agent.tools.base import BaseTool, ToolResult
from knowledge_base import get_knowledge_base, ConfidenceLevel


class KnowledgeTool(BaseTool):
    """知识库查询工具"""

    name = "query_knowledge_base"
    description = (
        "查询昇腾 PyTorch 迁移知识库中的 API 规则。"
        "可以按名称、类别、置信度搜索迁移规则。"
        "返回规则的源 API、目标 API、置信度、来源 URL 等信息。"
        "适用于：查询某个 CUDA API 如何迁移到 NPU。"
    )
    parameters = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "搜索关键词（如 'torch.cuda.amp', 'memory', 'distributed'）",
            },
            "category": {
                "type": "string",
                "description": "规则类别过滤，可选: device / memory / stream / amp / distributed / tuning",
            },
            "confidence": {
                "type": "string",
                "description": "置信度过滤，可选: HIGH / MEDIUM / LOW / UNKNOWN",
            },
        },
        "required": ["query"],
    }

    def __init__(self):
        self._kb = None

    @property
    def knowledge_base(self):
        if self._kb is None:
            self._kb = get_knowledge_base()
        return self._kb

    def execute(self, query: str = None, category: str = None, confidence: str = None, **kwargs) -> ToolResult:
        """
        查询知识库
        """
        try:
            if not query:
                return ToolResult(success=False, error="缺少 query 参数")

            rules = self.knowledge_base
            matched = []

            query_lower = query.lower()

            for rule in rules:
                # 关键词匹配（名称、源 API、目标 API）
                if (query_lower in rule.name.lower() or
                    query_lower in rule.source_pattern.lower() or
                    (rule.target_api and query_lower in rule.target_api.lower())):

                    # 类别过滤
                    if category and rule.category != category:
                        continue

                    # 置信度过滤
                    if confidence:
                        try:
                            conf_enum = ConfidenceLevel(confidence.upper())
                            if rule.confidence != conf_enum:
                                continue
                        except ValueError:
                            pass

                    matched.append(rule)

            if not matched:
                return ToolResult(
                    success=True,
                    content=f"未找到匹配 '{query}' 的规则（category={category}, confidence={confidence}）",
                )

            lines = [f"知识库查询结果: '{query}'", "=" * 60]
            lines.append(f"\n找到 {len(matched)} 条规则:")

            for rule in matched[:20]:
                conf_emoji = {
                    ConfidenceLevel.HIGH: "🟢",
                    ConfidenceLevel.MEDIUM: "🟡",
                    ConfidenceLevel.LOW: "🔴",
                    ConfidenceLevel.UNKNOWN: "⚪",
                }.get(rule.confidence, "⚪")

                lines.append(f"\n{conf_emoji} [{rule.id}] {rule.name}")
                lines.append(f"   源 API: {rule.source_pattern}")
                lines.append(f"   目标: {rule.target_api or 'N/A'}")
                lines.append(f"   类别: {rule.category} | 置信度: {rule.confidence.value}")

                if rule.behavioral_notes:
                    lines.append(f"   说明: {rule.behavioral_notes}")

                if rule.source.url:
                    lines.append(f"   来源: {rule.source.url}")

                if rule.requires_verification:
                    lines.append(f"   ⚠️  需验证")

            if len(matched) > 20:
                lines.append(f"\n... 还有 {len(matched) - 20} 条规则未显示")

            return ToolResult(success=True, content="\n".join(lines), data={
                "rules": [
                    {
                        "id": r.id,
                        "name": r.name,
                        "source_pattern": r.source_pattern,
                        "target_api": r.target_api,
                        "confidence": r.confidence.value,
                        "category": r.category,
                        "behavioral_notes": r.behavioral_notes,
                        "source_url": r.source.url,
                    }
                    for r in matched
                ]
            })

        except Exception as e:
            return ToolResult(success=False, error=f"知识库查询失败: {str(e)}")
