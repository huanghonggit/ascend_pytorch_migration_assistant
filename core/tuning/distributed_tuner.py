# -*- coding: utf-8 -*-
"""
分布式训练调优器
处理 NCCL 到 HCCL 的分布式训练迁移
来源：昇腾官方 PyTorch 7.3.0 文档
"""

import re
import ast
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class DistributedBackend(Enum):
    """分布式后端"""
    NCCL = "nccl"   # NVIDIA NCCL
    GLOO = "gloo"  # CPU/Gloo
    HCCL = "hccl"  # 昇腾 HCCL


@dataclass
class DistributedIssue:
    """分布式训练问题"""
    type: str
    severity: str  # critical / warning / info
    description: str
    suggestion: str
    line_hint: str = ""


@dataclass
class DistributedTuningResult:
    """分布式训练调优结果"""
    file_path: str
    backend: Optional[DistributedBackend] = None
    is_distributed: bool = False
    issues: List[DistributedIssue] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    optimized_config: Dict = field(default_factory=dict)


class DistributedTuner:
    """
    分布式训练调优器

    核心迁移内容：
    1. NCCL → HCCL 后端替换
    2. 通信初始化适配
    3. 多卡/多节点配置
    4. 集合通信操作适配
    """

    # NCCL 到 HCCL 的迁移模式
    NCCL_TO_HCCL_PATTERNS = [
        (r"nccl", "hccl"),
        (r"torch\.cuda\.nccl", "torch.npu.hccl"),
        (r"backend\s*=\s*['\"]nccl['\"]", "backend='hccl'"),
    ]

    # 分布式训练相关模式
    DISTRIBUTED_PATTERNS = [
        r"import\s+torch\.distributed",
        r"from\s+torch\.distributed",
        r"torch\.distributed\.init_process_group",
        r"torch\.cuda\.nccl",
        r"torch\.npu\.hccl",
        r"nccl",
        r"world_size",
        r"rank",
        r"local_rank",
        r"DistributedSampler",
        r"all_reduce",
        r"all_gather",
        r"broadcast",
        r"reduce",
    ]

    # 常见问题检测
    ISSUE_CHECKS = [
        {
            "type": "nccl_backend",
            "pattern": r"backend\s*=\s*['\"]nccl['\"]",
            "severity": "critical",
            "description": "NCCL 后端配置",
            "suggestion": "在昇腾 NPU 上必须使用 'hccl' 后端"
        },
        {
            "type": "nccl_import",
            "pattern": r"torch\.cuda\.nccl",
            "severity": "critical",
            "description": "NCCL 集合通信 API",
            "suggestion": "昇腾 NPU 使用 torch.npu.hccl 替代 torch.cuda.nccl"
        },
        {
            "type": "nccl_device",
            "pattern": r"nccl",
            "severity": "critical",
            "description": "NCCL 相关代码",
            "suggestion": "所有 NCCL 相关的设备/通信配置都需要迁移到 HCCL"
        },
        {
            "type": "cuda_set_device",
            "pattern": r"torch\.cuda\.set_device",
            "severity": "warning",
            "description": "CUDA 设备设置",
            "suggestion": "迁移到 torch.npu.set_device"
        },
        {
            "type": "missing_hccl_init",
            "pattern": r"init_process_group.*backend",
            "severity": "critical",
            "description": "分布式初始化",
            "suggestion": "确保 backend 参数使用 'hccl'，并正确设置 init_method"
        },
        {
            "type": "dataloader_distributed",
            "pattern": r"DistributedSampler",
            "severity": "info",
            "description": "分布式采样器",
            "suggestion": "确保 DistributedSampler 与 HCCL 后端配合使用"
        },
    ]

    def __init__(self):
        self.nccl_to_hccl_rules = self._build_nccl_rules()

    def _build_nccl_rules(self) -> List[Dict]:
        """构建 NCCL 到 HCCL 的迁移规则"""
        return [
            {
                "id": "DIST_001",
                "name": "分布式后端替换",
                "source": "backend='nccl'",
                "target": "backend='hccl'",
                "description": "NCCL 后端替换为 HCCL",
                "confidence": "HIGH",
                "example_before": """
dist.init_process_group(
    backend='nccl',
    init_method='env://',
    world_size=world_size,
    rank=rank
)
""",
                "example_after": """
dist.init_process_group(
    backend='hccl',
    init_method='env://',
    world_size=world_size,
    rank=rank
)
"""
            },
            {
                "id": "DIST_002",
                "name": "设备设置替换",
                "source": "torch.cuda.set_device(local_rank)",
                "target": "torch.npu.set_device(local_rank)",
                "description": "CUDA 设备设置替换为 NPU",
                "confidence": "HIGH",
                "example_before": "torch.cuda.set_device(local_rank)",
                "example_after": "torch.npu.set_device(local_rank)"
            },
            {
                "id": "DIST_003",
                "name": "分布式采样器",
                "source": "DistributedSampler",
                "target": "DistributedSampler (torch.distributed)",
                "description": "PyTorch 内置 DistributedSampler 可与 HCCL 配合使用",
                "confidence": "HIGH"
            },
            {
                "id": "DIST_004",
                "name": "集合通信 API",
                "source": "torch.distributed.nn",
                "target": "torch.distributed.nn (HCCL 兼容)",
                "description": "集合通信操作使用 PyTorch 内置 API，HCCL 自动适配",
                "confidence": "HIGH"
            },
        ]

    def detect_distributed(self, content: str) -> bool:
        """检测是否使用分布式训练"""
        for pattern in self.DISTRIBUTED_PATTERNS:
            if re.search(pattern, content):
                return True
        return False

    def detect_backend(self, content: str) -> Optional[DistributedBackend]:
        """检测分布式后端"""
        if re.search(r"backend\s*=\s*['\"]hccl['\"]", content):
            return DistributedBackend.HCCL
        elif re.search(r"backend\s*=\s*['\"]nccl['\"]", content):
            return DistributedBackend.NCCL
        elif re.search(r"backend\s*=\s*['\"]gloo['\"]", content):
            return DistributedBackend.GLOO
        return None

    def analyze_file(self, file_path: str) -> DistributedTuningResult:
        """分析单个文件的分布式训练调优需求"""
        result = DistributedTuningResult(file_path=file_path)

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 检测分布式训练
            result.is_distributed = self.detect_distributed(content)
            result.backend = self.detect_backend(content)

            # 检测问题
            self._check_issues(content, result)

            # 生成建议
            self._generate_suggestions(content, result)

            # 生成优化配置
            self._generate_config(result)

        except Exception as e:
            result.issues.append(DistributedIssue(
                type="file_error",
                severity="critical",
                description=f"分析文件时出错: {str(e)}",
                suggestion="请检查文件是否可正常读取"
            ))

        return result

    def _check_issues(self, content: str, result: DistributedTuningResult):
        """检查分布式训练问题"""
        for check in self.ISSUE_CHECKS:
            matches = list(re.finditer(check["pattern"], content))
            actual_matches = [
                m for m in matches
                if not self._is_in_comment(content, m.start())
            ]
            if actual_matches:
                result.issues.append(DistributedIssue(
                    type=check["type"],
                    severity=check["severity"],
                    description=check["description"],
                    suggestion=check["suggestion"],
                    line_hint=f"出现 {len(actual_matches)} 次"
                ))

    def _is_in_comment(self, content: str, pos: int) -> bool:
        """检查位置是否在注释中"""
        line_start = content.rfind('\n', 0, pos) + 1
        line = content[line_start:pos]
        return '#' in line

    def _generate_suggestions(self, content: str, result: DistributedTuningResult):
        """生成分布式训练建议"""
        if not result.is_distributed:
            result.suggestions.append("未检测到分布式训练配置")
            return

        if result.backend == DistributedBackend.NCCL:
            result.suggestions.extend([
                "检测到 NCCL 后端，需要迁移到 HCCL",
                "将所有 backend='nccl' 替换为 backend='hccl'",
                "将 torch.cuda.nccl 替换为 torch.npu.hccl",
                "确保 CANN 版本支持 HCCL"
            ])
        elif result.backend == DistributedBackend.HCCL:
            result.suggestions.extend([
                "HCCL 后端配置正确",
                "建议验证多卡通信正常",
                "可以使用 hccl-test 工具进行通信带宽测试"
            ])

        # 多卡配置建议
        if "world_size" in content:
            result.suggestions.append(
                "建议配置 HCCL_TIMEOUT 环境变量调整超时时间"
            )

    def _generate_config(self, result: DistributedTuningResult):
        """生成优化配置"""
        result.optimized_config = {
            "backend": "hccl",
            "init_method": "env://",
            "recommended_env_vars": {
                "HCCL_ALGO": "RING",        # 集合通信算法
                "HCCL_TIMEOUT": "600",      # 超时时间（秒）
                "HCCL_BUFF_SIZE": "1024",   # 缓冲区大小（MB）
                "HCCL_CONNECT_SPEED": "Loopback",  # 单机通信优化
            },
            "device_config": {
                "set_device": "torch.npu.set_device(local_rank)",
                "synchronize": "推荐在调试时使用 torch.npu.synchronize()"
            },
            "dataparallel": {
                "DistributedSampler": "torch.utils.data.DistributedSampler",
                "建议": "确保每个进程使用不同的 sampler"
            }
        }

    def apply_migration(self, content: str) -> Tuple[str, List[Dict]]:
        """应用分布式训练迁移规则"""
        migrated_content = content
        applied_rules = []

        for pattern, replacement in self.NCCL_TO_HCCL_PATTERNS:
            new_content = re.sub(pattern, replacement, migrated_content)
            if new_content != migrated_content:
                applied_rules.append({
                    "pattern": pattern,
                    "replacement": replacement,
                    "type": "nccl_to_hccl"
                })
                migrated_content = new_content

        return migrated_content, applied_rules

    def generate_launch_script(self, num_gpus: int = 8) -> str:
        """生成分布式训练启动脚本"""
        return f'''# HCCL 分布式训练启动脚本示例
# 使用 torch.distributed.launch 或 torchrun 启动

# 单机多卡启动（{num_gpus} 卡）
python -m torch.distributed.launch \\
    --nproc_per_node={num_gpus} \\
    --master_port=29500 \\
    your_training_script.py

# 或使用 torchrun（推荐，PyTorch 2.0+）
torchrun \\
    --nproc_per_node={num_gpus} \\
    --master_port=29500 \\
    your_training_script.py

# 多机多卡启动
# Node 0 (主节点):
torchrun \\
    --nproc_per_node={num_gpus} \\
    --nnodes=2 \\
    --node_rank=0 \\
    --master_addr=<主节点IP> \\
    --master_port=29500 \\
    your_training_script.py

# Node 1:
torchrun \\
    --nproc_per_node={num_gpus} \\
    --nnodes=2 \\
    --node_rank=1 \\
    --master_addr=<主节点IP> \\
    --master_port=29500 \\
    your_training_script.py

# 常用环境变量
export HCCL_ALGO=RING          # 集合通信算法
export HCCL_TIMEOUT=600        # 超时时间（秒）
export HCCL_BUFF_SIZE=1024     # 缓冲区大小
export HCCL_LOG_LEVEL=INFO     # 日志级别
'''

    def generate_hccl_config(self) -> str:
        """生成 HCCL 配置文件模板"""
        return '''# HCCL 配置文件 (hccl.json)
# 用于多机多卡训练时的通信配置

{
    "version": "1.0",
    "comm": {
        "backend": "hccl",
        "algorithm": "ring",    # ring / tree
        "fusion_enable": true,   # 启用通信融合
        "fusion_threshold": {
            "all_reduce": 1048576,
            "all_gather": 2097152
        }
    },
    "nic": {
        "enable": true,
        "mode": "auto",         # auto / manual
        "priority": "high"      # high / low
    },
    "rank_table": {
        "version": "1.0",
        "server_count": "1",
        "server_list": [
            {
                "server_id": "127.0.0.1",
                "device": [
                    {
                        "device_id": "0",
                        "device_ip": "192.168.1.1",
                        "rank": "0"
                    }
                ]
            }
        ]
    }
}
'''
