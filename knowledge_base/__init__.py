# -*- coding: utf-8 -*-
"""
Ascend PyTorch Migration Assistant - Knowledge Base
知识库核心模块

核心原则：准确性优先
- 每个规则必须有明确的来源标注
- 置信度决定迁移行为
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Optional, List
from datetime import date


class ConfidenceLevel(Enum):
    """置信度等级"""
    HIGH = "HIGH"           # 官方文档验证，完全兼容 - 自动应用
    MEDIUM = "MEDIUM"       # 官方兼容，但有行为差异可能 - 应用+警告
    LOW = "LOW"             # 社区贡献，未官方验证 - 需人工审查
    UNKNOWN = "UNKNOWN"     # 知识库无此规则 - 显示无法确定提示


class SourceType(Enum):
    """来源类型"""
    OFFICIAL_DOCS = "official_docs"      # 昇腾官方文档
    OFFICIAL_API_REF = "official_api"   # 官方API参考
    COMMUNITY = "community"             # 社区贡献
    VERIFIED_BY_TEST = "test_verified"  # 测试验证
    INFERRED = "inferred"              # 推断（最后手段）


@dataclass
class Source:
    """规则来源"""
    type: SourceType
    url: Optional[str] = None
    verified_date: Optional[date] = None
    document_version: Optional[str] = None
    contributor: Optional[str] = None
    notes: Optional[str] = None

    def is_authoritative(self) -> bool:
        """检查来源是否权威"""
        return self.type in [SourceType.OFFICIAL_DOCS, SourceType.OFFICIAL_API_REF]

    def is_verified(self) -> bool:
        """检查是否经过验证"""
        return self.verified_date is not None


@dataclass
class MigrationRule:
    """迁移规则"""
    id: str
    name: str
    source_pattern: str
    target_api: Optional[str]
    confidence: ConfidenceLevel
    source: Source
    behavioral_notes: Optional[str] = None
    requires_verification: bool = False
    verification_checklist: Optional[List[str]] = None
    category: str = "device"

    def requires_manual_review(self) -> bool:
        """是否需要人工审查"""
        return self.confidence in [ConfidenceLevel.LOW, ConfidenceLevel.UNKNOWN]

    def can_auto_apply(self) -> bool:
        """是否可以自动应用"""
        return self.confidence == ConfidenceLevel.HIGH

    def needs_confirmation(self) -> bool:
        """是否需要确认"""
        return self.confidence == ConfidenceLevel.MEDIUM


@dataclass
class WarningItem:
    """警告项"""
    rule_id: str
    severity: str
    title: str
    description: str
    original_code: str
    suggested_replacement: Optional[str]
    source: Source
    check_instructions: str
    requires_manual_check: bool = False


@dataclass
class UnknownAPIItem:
    """未知API项（知识库中不存在的）"""
    original_api: str
    context: str
    file_path: str
    line_number: int
    suggestion: str = ""
    reference_url: Optional[str] = None


def load_knowledge_base():
    """加载知识库"""
    from pathlib import Path
    import yaml

    kb_dir = Path(__file__).parent
    rules = []

    api_rules_dir = kb_dir / "api_rules"
    if api_rules_dir.exists():
        for yaml_file in api_rules_dir.glob("*.yaml"):
            with open(yaml_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                if data and 'rules' in data:
                    for rule_data in data['rules']:
                        rule = _parse_rule(rule_data)
                        if rule:
                            rules.append(rule)

    # 加载调优规则
    tuning_rules_dir = kb_dir / "tuning_rules"
    if tuning_rules_dir.exists():
        for yaml_file in tuning_rules_dir.glob("*.yaml"):
            with open(yaml_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
                if data and 'rules' in data:
                    for rule_data in data['rules']:
                        rule = _parse_rule(rule_data)
                        if rule:
                            rules.append(rule)

    return rules


def _parse_rule(data: dict) -> Optional[MigrationRule]:
    """解析规则数据"""
    try:
        confidence = ConfidenceLevel(data.get('confidence', 'UNKNOWN'))
        source_type = SourceType(data.get('source', {}).get('type', 'community'))

        source = Source(
            type=source_type,
            url=data.get('source', {}).get('url'),
            verified_date=_parse_date(data.get('source', {}).get('verified_date')),
            document_version=data.get('source', {}).get('document_version'),
        )

        return MigrationRule(
            id=data['id'],
            name=data['name'],
            source_pattern=data['source_pattern'],
            target_api=data.get('target_api'),
            confidence=confidence,
            source=source,
            behavioral_notes=data.get('behavioral_notes'),
            requires_verification=data.get('requires_verification', False),
            verification_checklist=data.get('verification_checklist'),
            category=data.get('category', 'device'),
        )
    except Exception as e:
        print(f"Warning: Failed to parse rule {data.get('id', 'unknown')}: {e}")
        return None


def _parse_date(date_str: Optional[str]) -> Optional[date]:
    """解析日期"""
    if not date_str:
        return None
    try:
        from datetime import datetime
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except:
        return None


# 全局知识库实例
_knowledge_base: Optional[List[MigrationRule]] = None


def get_knowledge_base() -> List[MigrationRule]:
    """获取知识库"""
    global _knowledge_base
    if _knowledge_base is None:
        _knowledge_base = load_knowledge_base()
    return _knowledge_base


def reload_knowledge_base():
    """重新加载知识库"""
    global _knowledge_base
    _knowledge_base = load_knowledge_base()
    return _knowledge_base
