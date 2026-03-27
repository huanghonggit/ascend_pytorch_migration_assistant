# -*- coding: utf-8 -*-
"""
性能调优器
处理 NPU 性能优化：Graph 模式、JIT、内存优化等
来源：昇腾官方 PyTorch 7.3.0 文档
"""

import re
import ast
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class OptimizationLevel(Enum):
    """优化级别"""
    O0 = "O0"  # 无优化
    O1 = "O1"  # 基础优化
    O2 = "O2"  # 启用 Graph 和 JIT
    O3 = "O3"  # 激进优化


@dataclass
class PerformanceIssue:
    """性能问题"""
    type: str
    severity: str  # info / warning / critical
    description: str
    suggestion: str
    expected_gain: str = ""  # 预期收益


@dataclass
class PerformanceTuningResult:
    """性能调优结果"""
    file_path: str
    optimization_level: OptimizationLevel = OptimizationLevel.O0
    issues: List[PerformanceIssue] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    optimized_code_template: str = ""


class PerformanceTuner:
    """
    性能调优器

    核心优化策略：
    1. 启用 NPU Graph 模式（减少调度开销）
    2. 启用 Torch Compile / JIT
    3. 内存优化（正确使用 empty_cache）
    4. 数据加载优化
    5. 算子融合建议
    """

    # 性能问题检测模式
    PERFORMANCE_ISSUE_PATTERNS = [
        {
            "type": "device_sync",
            "pattern": r"\.cpu\s*\(\)|\.cuda\s*\(\)|\.npu\s*\(\)",
            "severity": "critical",
            "description": "不必要的设备间数据迁移",
            "suggestion": "避免在训练循环中进行 CPU/GPU/NPU 之间的频繁数据迁移，将数据保持在 NPU 上",
            "expected_gain": "可提升 10-30% 性能"
        },
        {
            "type": "sync_point",
            "pattern": r"torch\.cuda\.synchronize\(\)|torch\.npu\.synchronize\(\)",
            "severity": "warning",
            "description": "显式同步点",
            "suggestion": "除非必要，否则移除显式同步点。同步会阻塞流水线，降低吞吐量",
            "expected_gain": "可提升 5-15% 性能"
        },
        {
            "type": "empty_cache",
            "pattern": r"torch\.npu\.empty_cache\(\)",
            "severity": "info",
            "description": "NPU 内存缓存清理",
            "suggestion": "empty_cache() 在内存压力大时使用，但不宜频繁调用",
            "expected_gain": "有助于内存管理"
        },
        {
            "type": "data_type",
            "pattern": r"\.float\(\)|\.double\(\)",
            "severity": "warning",
            "description": "可能未充分利用混合精度",
            "suggestion": "对于 NPU，建议使用 torch.float16 或 torch.bfloat16 以获得最佳性能",
            "expected_gain": "可提升 2-3 倍吞吐量"
        },
        {
            "type": "no_compile",
            "pattern": r"model\s*=",
            "severity": "info",
            "description": "未使用模型编译",
            "suggestion": "考虑使用 torch.compile() 对模型进行 JIT 编译，启用 Graph 优化",
            "expected_gain": "可提升 10-40% 性能"
        },
        {
            "type": "batch_size",
            "pattern": r"batch_size\s*=\s*1\b",
            "severity": "critical",
            "description": "Batch size 设为 1",
            "suggestion": "增大 batch_size 以充分利用 NPU 算力，或使用梯度累积",
            "expected_gain": "显著提升吞吐量"
        },
        {
            "type": "non_blocking",
            "pattern": r"\.to\s*\(\s*device\s*,\s*non_blocking\s*=\s*False\s*\)",
            "severity": "warning",
            "description": "数据传输未使用非阻塞模式",
            "suggestion": "使用 non_blocking=True 加速 CPU 到 NPU 的数据传输",
            "expected_gain": "可提升 5-10% 性能"
        },
    ]

    # NPU Graph 模式相关代码
    GRAPH_MODE_CODE = '''# NPU Graph 模式配置示例
import torch

# 启用 NPU Graph
torch.npu.enable_graph_with_inputs(model, [example_input])

# 第一次运行（捕获图）
output = model(example_input)

# 后续运行（图已捕获，开销极小）
for batch in dataloader:
    output = model(batch)
'''

    # Torch Compile 代码模板
    COMPILE_CODE = '''# Torch Compile 优化示例
import torch

# 使用 torch.compile 启用 JIT 和 Graph 优化
# mode: default / reduce-overhead / max-autotune / max-autotune-no-cudagraphs
compiled_model = torch.compile(
    model,
    mode="reduce-overhead",  # 减少调度开销，适合训练
    backend="npu",           # 指定 NPU 后端
    dynamic=False            # 禁用动态 shape 以获得更好性能
)

# 训练循环中使用 compiled_model
'''

    def __init__(self):
        self.issue_patterns = self.PERFORMANCE_ISSUE_PATTERNS

    def analyze_file(self, file_path: str) -> PerformanceTuningResult:
        """分析单个文件的性能调优需求"""
        result = PerformanceTuningResult(file_path=file_path)

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 检测优化级别
            result.optimization_level = self._detect_optimization_level(content)

            # 检测性能问题
            self._detect_performance_issues(content, result)

            # 生成推荐
            self._generate_recommendations(content, result)

            # 生成优化代码模板
            self._generate_templates(result)

        except Exception as e:
            result.issues.append(PerformanceIssue(
                type="file_error",
                severity="critical",
                description=f"分析文件时出错: {str(e)}",
                suggestion="请检查文件是否可正常读取"
            ))

        return result

    def _detect_optimization_level(self, content: str) -> OptimizationLevel:
        """检测当前优化级别"""
        if "torch.compile" in content and "torch.npu" in content:
            return OptimizationLevel.O2
        elif "torch.npu" in content:
            return OptimizationLevel.O1
        return OptimizationLevel.O0

    def _detect_performance_issues(self, content: str, result: PerformanceTuningResult):
        """检测性能问题"""
        for issue_pattern in self.issue_patterns:
            matches = list(re.finditer(issue_pattern["pattern"], content))
            if matches:
                # 统计出现次数，过滤掉注释中的匹配
                actual_matches = [
                    m for m in matches
                    if not self._is_in_comment(content, m.start())
                ]
                if actual_matches:
                    result.issues.append(PerformanceIssue(
                        type=issue_pattern["type"],
                        severity=issue_pattern["severity"],
                        description=f"{issue_pattern['description']} (出现 {len(actual_matches)} 次)",
                        suggestion=issue_pattern["suggestion"],
                        expected_gain=issue_pattern["expected_gain"]
                    ))

    def _is_in_comment(self, content: str, pos: int) -> bool:
        """检查位置是否在注释中"""
        # 简单检查：往前找到行首，看是否是 #
        line_start = content.rfind('\n', 0, pos) + 1
        line = content[line_start:pos]
        return '#' in line

    def _generate_recommendations(self, content: str, result: PerformanceTuningResult):
        """生成性能优化建议"""
        opt_level = result.optimization_level

        # 基础建议
        result.recommendations.extend([
            "确保模型和数据正确放置在 NPU 上",
            "使用混合精度训练（torch.npu.amp）以提升性能",
        ])

        if opt_level == OptimizationLevel.O0:
            result.recommendations.extend([
                "建议启用 torch.compile() 进行 JIT 编译优化",
                "考虑使用 NPU Graph 模式减少调度开销",
                "检查是否可以使用 npu_profiler 进行性能分析"
            ])
        elif opt_level == OptimizationLevel.O1:
            result.recommendations.extend([
                "当前基础优化已启用，建议启用 torch.compile",
                "考虑使用 torch.compile(mode='reduce-overhead') 减少调度开销"
            ])

        # 通用优化建议
        result.recommendations.extend([
            "使用 DataLoader 的 num_workers 和 pin_memory 加速数据加载",
            "避免在训练循环中进行不必要的数据迁移",
            "定期调用 torch.npu.synchronize() 检查实际瓶颈（仅用于分析）"
        ])

        # 梯度累积建议
        if "batch_size" in content:
            result.recommendations.append(
                "如遇到显存不足，考虑使用梯度累积（accumulation_steps）"
            )

    def _generate_templates(self, result: PerformanceTuningResult):
        """生成优化代码模板"""
        result.optimized_code_template = f'''# ========== NPU 性能优化模板 ==========

# 1. 启用 torch.compile（需要 torch_npu >= 2.0）
{self.COMPILE_CODE}

# 2. NPU Graph 模式（适合固定 shape 的推理）
{self.GRAPH_MODE_CODE}

# 3. 优化 DataLoader
dataloader = torch.utils.data.DataLoader(
    dataset,
    batch_size=batch_size,
    num_workers=4,           # 增加数据加载并行度
    pin_memory=True,          # 加速数据传输到 NPU
    persistent_workers=True,  # 保持 worker 进程
    prefetch_factor=2        # 预取因子
)

# 4. 内存优化
# 在 epoch 结束时清理缓存
torch.npu.empty_cache()  # 但不要频繁调用

# 5. 梯度同步优化（分布式训练）
# 使用 no_sync() 减少梯度同步次数
'''

    def generate_profiling_guide(self) -> str:
        """生成性能分析指南"""
        return '''# NPU 性能分析指南

## 1. 基础性能分析
```python
import torch

# 检查 NPU 利用率
print(f"NPU 可用: {{torch.npu.is_available()}}")
print(f"NPU 设备数: {{torch.npu.device_count()}}")

# 检查内存使用
print(f"已分配内存: {{torch.npu.memory_allocated() / 1024**3:.2f} GB")
print(f"缓存内存: {{torch.npu.memory_reserved() / 1024**3:.2f} GB")
```

## 2. 使用 npu_profiler（Ascend 性能分析工具）
```bash
# 设置环境变量启用 profiling
export NPU_PROFILER_OUTPUT_PATH=./profiler_output
python your_training_script.py
```

## 3. 常见性能瓶颈识别
- **Step time 过长**: 检查 GPU/NPU 利用率，可能存在 CPU 瓶颈
- **数据加载慢**: 增加 DataLoader num_workers
- **显存不足**: 减小 batch_size 或使用梯度累积
- **算子执行慢**: 使用 npu_profiler 分析具体算子

## 4. 性能调优检查清单
- [ ] batch_size 是否足够大？
- [ ] 是否启用了混合精度训练？
- [ ] DataLoader num_workers 是否合理？
- [ ] 是否使用了 torch.compile？
- [ ] 是否有不必要的设备间数据传输？
- [ ] 是否使用了 pinned memory？
'''

    def calculate_performance_score(self, result: PerformanceTuningResult) -> float:
        """计算性能得分 (0-100)"""
        score = 100

        for issue in result.issues:
            if issue.severity == "critical":
                score -= 20
            elif issue.severity == "warning":
                score -= 10
            elif issue.severity == "info":
                score -= 5

        return max(0, score)
