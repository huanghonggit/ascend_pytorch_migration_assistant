# -*- coding: utf-8 -*-
"""
精度调优器
处理混合精度训练（AMP）迁移和 Loss Scale 管理
来源：昇腾官方 PyTorch 7.3.0 文档
"""

import re
import ast
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class AMPMode(Enum):
    """AMP 模式"""
    APEX_AMP = "apex_amp"       # NVIDIA Apex AMP
    PYTORCH_AMP = "pytorch_amp"  # PyTorch Native AMP (torch.cuda.amp)
    TORCH_NPU_AMP = "npu_amp"   # Ascend NPU AMP (torch.npu.amp)


@dataclass
class AMPMigrationRule:
    """AMP 迁移规则"""
    id: str
    name: str
    source_pattern: str
    target_api: str
    confidence: str  # HIGH/MEDIUM/LOW
    description: str
    verification_steps: List[str] = field(default_factory=list)
    example_before: str = ""
    example_after: str = ""


@dataclass
class LossScaleConfig:
    """Loss Scale 配置"""
    mode: str  # dynamic / fixed
    init_scale: float = 2**16
    growth_factor: float = 2.0
    backoff_factor: float = 0.5
    growth_interval: int = 2000


@dataclass
class PrecisionTuningResult:
    """精度调优结果"""
    file_path: str
    amp_mode: Optional[AMPMode] = None
    issues: List[Dict] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    code_snippets: List[Dict] = field(default_factory=list)
    risk_level: str = "low"  # low / medium / high


class PrecisionTuner:
    """
    精度调优器

    处理 PyTorch AMP 到 Ascend NPU AMP 的迁移：
    1. torch.cuda.amp → torch.npu.amp
    2. Apex AMP → NPU 兼容模式
    3. Loss Scale 配置优化
    """

    # AMP 相关模式
    AMP_PATTERNS = [
        # torch.cuda.amp 相关
        (r"torch\.cuda\.amp", "torch.npu.amp"),
        (r"from\s+torch\.cuda\s+import\s+amp", "from torch.npu amp import amp"),
        (r"import\s+torch\.cuda\.amp", "import torch.npu.amp"),
        # GradScaler
        (r"torch\.cuda\.amp\.GradScaler", "torch.npu.amp.GradScaler"),
        # autocast
        (r"torch\.cuda\.amp\.autocast", "torch.npu.amp.autocast"),
        (r"from\s+torch\.cuda\.amp\s+import\s+autocast", "from torch.npu.amp import autocast"),
        # Apex AMP
        (r"from\s+apex\s+import\s+amp", "# Apex AMP 需要迁移到 torch.npu.amp"),
        (r"apex\.amp\.initialize", "# 需要使用 torch.npu.amp.GradScaler 替代"),
        (r"apex\.amp\.scale_loss", "# 需要使用 GradScaler.scale() 替代"),
        # Loss Scale
        (r"loss\.scale", "# Loss Scale 在 NPU 上由 GradScaler 自动管理"),
    ]

    # 需要检查的问题
    ISSUE_CHECKS = [
        {
            "pattern": r"torch\.(cuda|npu)\.amp\.autocast",
            "issue": "autocast 上下文管理器",
            "severity": "high",
            "suggestion": "将 torch.cuda.amp.autocast 替换为 torch.npu.amp.autocast"
        },
        {
            "pattern": r"from\s+apex\s+import\s+amp",
            "issue": "Apex AMP 导入",
            "severity": "high",
            "suggestion": "Apex 不支持 NPU，请迁移到 torch.npu.amp"
        },
        {
            "pattern": r"GradScaler\s*\(",
            "issue": "GradScaler 初始化",
            "severity": "medium",
            "suggestion": "确保使用 torch.npu.amp.GradScaler"
        },
        {
            "pattern": r"loss\.scale\s*\(",
            "issue": "Loss Scale 调用",
            "severity": "medium",
            "suggestion": "使用 scaler.scale(loss) 替代"
        },
    ]

    def __init__(self):
        self.amp_rules = self._build_amp_rules()

    def _build_amp_rules(self) -> List[AMPMigrationRule]:
        """构建 AMP 迁移规则"""
        return [
            AMPMigrationRule(
                id="AMP_001",
                name="torch.cuda.amp 导入替换",
                source_pattern="from torch.cuda import amp",
                target_api="from torch.npu import amp",
                confidence="HIGH",
                description="将 CUDA AMP 导入替换为 NPU AMP",
                example_before="from torch.cuda import amp",
                example_after="from torch.npu import amp"
            ),
            AMPMigrationRule(
                id="AMP_002",
                name="autocast 替换",
                source_pattern="torch.cuda.amp.autocast",
                target_api="torch.npu.amp.autocast",
                confidence="HIGH",
                description="autocast 上下文管理器从 CUDA 迁移到 NPU",
                verification_steps=[
                    "检查模型是否正确放置在 NPU 上",
                    "验证混合精度训练正常进行",
                    "检查 loss 是否正常"
                ],
                example_before="""
with torch.cuda.amp.autocast():
    output = model(input)
""",
                example_after="""
with torch.npu.amp.autocast():
    output = model(input)
"""
            ),
            AMPMigrationRule(
                id="AMP_003",
                name="GradScaler 替换",
                source_pattern="torch.cuda.amp.GradScaler",
                target_api="torch.npu.amp.GradScaler",
                confidence="HIGH",
                description="GradScaler 用于动态 Loss Scale 管理",
                verification_steps=[
                    "检查 scaler.scale() 正确使用",
                    "验证 scaler.step() 和 scaler.update() 正确调用"
                ],
                example_before="""
scaler = torch.cuda.amp.GradScaler()
""",
                example_after="""
scaler = torch.npu.amp.GradScaler()
"""
            ),
            AMPMigrationRule(
                id="AMP_004",
                name="Apex AMP 迁移",
                source_pattern="from apex import amp",
                target_api="torch.npu.amp (原生)",
                confidence="HIGH",
                description="Apex AMP 需要完全重写为 NPU 原生 AMP",
                verification_steps=[
                    "确认所有 amp 调用已迁移",
                    "验证 Loss Scale 行为一致",
                    "检查精度是否符合预期"
                ],
                example_before="""
from apex import amp
model, optimizer = amp.initialize(model, optimizer)
with amp.scale_loss(loss, optimizer) as scaled_loss:
    scaled_loss.backward()
""",
                example_after="""
scaler = torch.npu.amp.GradScaler()
with torch.npu.amp.autocast():
    output = model(input)
    loss = criterion(output, target)

scaler.scale(loss).backward()
scaler.step(optimizer)
scaler.update()
"""
            ),
            AMPMigrationRule(
                id="AMP_005",
                name="NPU AMP 初始化检查",
                source_pattern="torch.cuda.is_available()",
                target_api="torch.npu.is_available()",
                confidence="HIGH",
                description="AMP 使用前需确保 NPU 可用",
                verification_steps=[
                    "检查 torch.npu.is_available() 返回 True",
                    "确认 CANN 和 torch_npu 版本正确"
                ]
            ),
        ]

    def detect_amp_mode(self, content: str) -> Optional[AMPMode]:
        """检测代码中使用的 AMP 模式"""
        if "torch.npu.amp" in content or "from torch.npu import amp" in content:
            return AMPMode.TORCH_NPU_AMP
        elif "torch.cuda.amp" in content or "from torch.cuda import amp" in content:
            return AMPMode.PYTORCH_AMP
        elif "from apex import amp" in content or "apex.amp" in content:
            return AMPMode.APEX_AMP
        return None

    def analyze_file(self, file_path: str) -> PrecisionTuningResult:
        """分析单个文件的精度调优需求"""
        result = PrecisionTuningResult(file_path=file_path)

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 检测 AMP 模式
            result.amp_mode = self.detect_amp_mode(content)

            # 检查问题
            self._check_issues(content, result)

            # 生成建议
            self._generate_suggestions(content, result)

            # 生成代码片段
            self._generate_code_snippets(content, result)

            # 评估风险
            self._assess_risk(result)

        except Exception as e:
            result.issues.append({
                "type": "file_error",
                "message": f"分析文件时出错: {str(e)}",
                "severity": "high"
            })

        return result

    def _check_issues(self, content: str, result: PrecisionTuningResult):
        """检查精度相关的问题"""
        for check in self.ISSUE_CHECKS:
            if re.search(check["pattern"], content):
                result.issues.append({
                    "type": check["issue"],
                    "pattern": check["pattern"],
                    "suggestion": check["suggestion"],
                    "severity": check["severity"]
                })

    def _generate_suggestions(self, content: str, result: PrecisionTuningResult):
        """生成精度调优建议"""
        amp_mode = result.amp_mode

        if amp_mode == AMPMode.PYTORCH_AMP:
            result.suggestions.extend([
                "检测到 PyTorch CUDA AMP，建议迁移到 torch.npu.amp",
                "将所有 'torch.cuda.amp' 替换为 'torch.npu.amp'",
                "验证 GradScaler 在 NPU 上正常工作"
            ])
        elif amp_mode == AMPMode.APEX_AMP:
            result.suggestions.extend([
                "检测到 Apex AMP，Apex 不支持 NPU，需要完全迁移",
                "使用 torch.npu.amp.GradScaler 替代 apex.amp.initialize",
                "使用 scaler.scale() 替代 apex.amp.scale_loss",
                "建议在测试环境中验证精度一致性"
            ])
        elif amp_mode is None:
            result.suggestions.extend([
                "未检测到 AMP 使用，建议在 NPU 上启用混合精度训练",
                "推荐使用 torch.npu.amp.autocast + GradScaler",
                "NPU 支持 FP16/BF16 混合精度"
            ])

        # 检查是否有 Loss Scale 相关的最佳实践
        if "GradScaler" in content and "torch.cuda.amp" in content:
            result.suggestions.append(
                "GradScaler 与 CUDA AMP 一起使用，请替换为 torch.npu.amp.GradScaler"
            )

    def _generate_code_snippets(self, content: str, result: PrecisionTuningResult):
        """生成推荐的代码片段"""
        amp_mode = result.amp_mode

        # 基础 AMP 训练模板
        result.code_snippets.append({
            "name": "NPU AMP 完整训练循环",
            "description": "在昇腾 NPU 上使用混合精度训练的完整示例",
            "code": '''# NPU AMP 完整训练模板
import torch
import torch.npu amp as amp

# 检查 NPU 可用性
assert torch.npu.is_available(), "NPU 不可用"
device = torch.npu.current_device()

# 模型和数据移动到 NPU
model = model.to(device)
criterion = criterion.to(device)

# 创建 GradScaler
scaler = amp.GradScaler()

for epoch in range(num_epochs):
    for batch_data, batch_labels in dataloader:
        batch_data = batch_data.to(device)
        batch_labels = batch_labels.to(device)

        optimizer.zero_grad()

        # 使用 autocast 上下文
        with amp.autocast():
            outputs = model(batch_data)
            loss = criterion(outputs, batch_labels)

        # 使用 scaler 进行反向传播
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()

print("NPU AMP 训练完成！")
'''
        })

        # BF16 配置模板（如果适用）
        result.code_snippets.append({
            "name": "NPU BF16 配置",
            "description": "使用 BF16 混合精度训练的配置",
            "code": '''# BF16 混合精度配置
scaler = amp.GradScaler(
    init_scale=1.0,      # BF16 不需要大 scale
    growth_factor=2.0,
    backoff_factor=0.5,
    growth_interval=2000
)

# 或者使用 enabled=False 禁用 GradScaler（BF16 通常不需要）
with amp.autocast(dtype=torch.bfloat16):
    outputs = model(inputs)
'''
        })

    def _assess_risk(self, result: PrecisionTuningResult):
        """评估精度调优风险"""
        high_severity = sum(1 for i in result.issues if i.get("severity") == "high")
        medium_severity = sum(1 for i in result.issues if i.get("severity") == "medium")

        if high_severity > 0:
            result.risk_level = "high"
        elif medium_severity > 0:
            result.risk_level = "medium"
        else:
            result.risk_level = "low"

    def apply_amp_migration(self, content: str) -> Tuple[str, List[Dict]]:
        """应用 AMP 迁移规则"""
        migrated_content = content
        applied_rules = []

        for pattern, replacement in self.AMP_PATTERNS:
            if re.search(pattern, migrated_content):
                new_content = re.sub(pattern, replacement, migrated_content)
                if new_content != migrated_content:
                    applied_rules.append({
                        "pattern": pattern,
                        "replacement": replacement,
                        "original": pattern,
                        "result": replacement
                    })
                    migrated_content = new_content

        return migrated_content, applied_rules

    def get_loss_scale_config(self, content: str) -> Optional[LossScaleConfig]:
        """从代码中提取 Loss Scale 配置"""
        config = LossScaleConfig(mode="dynamic")

        # 检查是否有显式配置
        if "init_scale" in content:
            # 尝试提取 init_scale
            match = re.search(r"init_scale\s*=\s*([0-9.]+)", content)
            if match:
                config.init_scale = float(match.group(1))

        if "growth_factor" in content:
            match = re.search(r"growth_factor\s*=\s*([0-9.]+)", content)
            if match:
                config.growth_factor = float(match.group(1))

        if "backoff_factor" in content:
            match = re.search(r"backoff_factor\s*=\s*([0-9.]+)", content)
            if match:
                config.backoff_factor = float(match.group(1))

        return config
