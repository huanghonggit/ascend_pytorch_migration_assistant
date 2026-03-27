# -*- coding: utf-8 -*-
"""
Ascend Skills 技能库引擎
基于 awesome-ascend-skills 实现关键词触发机制
支持多 Agent 平台：Claude Code, OpenCode, Cursor, Trae, Codex 等
"""

import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Skill:
    """技能定义"""
    name: str                           # 技能名称
    description: str                    # 技能描述
    keywords: List[str] = field(default_factory=list)  # 触发关键词
    category: str = ""                  # 类别: 运维/测试/开发
    content: str = ""                   # 完整内容
    source_file: str = ""               # 来源文件
    confidence: str = "HIGH"            # 置信度
    reference_urls: List[str] = field(default_factory=list)  # 参考链接

    def match_score(self, query: str) -> float:
        """
        计算与查询的匹配分数
        返回 0-1 之间的分数
        """
        query_lower = query.lower()
        score = 0.0

        # 精确关键词匹配（权重最高）
        for keyword in self.keywords:
            if keyword.lower() in query_lower:
                score += 1.0

        # 名称匹配
        if self.name.lower() in query_lower:
            score += 0.8

        # 描述匹配
        if any(word in query_lower for word in self.description.lower().split()):
            score += 0.3

        # 类别匹配
        if self.category.lower() in query_lower:
            score += 0.2

        # 归一化
        max_possible = len(self.keywords) + 1.8  # 关键词 + 名称
        return min(score / max_possible, 1.0) if max_possible > 0 else 0


@dataclass
class SkillMatch:
    """技能匹配结果"""
    skill: Skill
    match_score: float
    matched_keywords: List[str]
    suggested_action: str


class SkillsEngine:
    """
    技能库引擎
    实现关键词触发和技能推荐
    """

    def __init__(self):
        self.skills: List[Skill] = []
        self._load_builtin_skills()

    def _load_builtin_skills(self):
        """加载内置技能库"""
        # 从 awesome-ascend-skills 导入的核心技能
        builtin_skills = [
            # 运维类
            Skill(
                name="npu-smi",
                description="NPU 设备管理：健康状态查询、温度/功耗监控、固件升级、虚拟化配置、证书管理",
                keywords=["npu-smi", "NPU状态", "设备查询", "温度监控", "功耗", "固件", "故障", "驱动"],
                category="运维",
                confidence="HIGH",
                content="""## npu-smi 昇腾 NPU 设备管理工具

npu-smi 是昇腾 CANN 工具链提供的 NPU 状态监控与管理工具，用于查询设备健康状态，温度、功耗、固件版本、利用率等信息。

### 基础查询命令

```bash
# 查看所有 NPU 设备概览
npu-smi info

# 查看特定设备详细信息
npu-smi info -i 0

# 实时监控（每秒刷新）
watch -n 1 npu-smi info

# 查看设备健康状态
npu-smi info -health

# 查看设备可用性
npu-smi info -availability
```

### 温度监控

```bash
# 查看所有设备温度
npu-smi info -t

# 查看详细温度信息（含芯片/贴片温度）
npu-smi info -i 0 -t

# 输出示例：
# NPU Id  Temperature     Temperature   Temperature  Chip
#        (Board)(℃)      (Core)(℃)    (Viral)(℃)
# 0          42             43            --         42
```

### 功耗查询

```bash
# 查看所有设备功耗
npu-smi info -p

# 查看详细功耗信息
npu-smi info -i 0 -p

# 输出示例：
# NPU Id  Chip Power    Board Power   Vcore Voltage  AiCore Voltage
# 0        125 W          180 W          850 mV          750 mV
```

### 固件与驱动信息

```bash
# 查看 CANN 版本（驱动+固件+计算库）
npu-smi info -v

# 查看驱动版本
cat /usr/local/Ascend/driver/version.info

# 查看芯片信息
npu-smi info -c

# 查看设备 UUID
npu-smi info -u
```

### 利用率监控

```bash
# 查看计算利用率
npu-smi info -i 0 -u

# 查看内存利用率
npu-smi info -i 0 -m

# 采样统计（10次）
npu-smi info -i 0 -u -s 10 -a
```

### 故障诊断

```bash
# 查看错误和异常信息
npu-smi info -e

# 查看设备自检结果
npu-smi info -i 0 -d

# 导出诊断报告
npu-smi dump -i 0 -f /tmp/npu_diag

# 查看告警历史
npu-smi info -alarm
```

### 设备管理操作

```bash
# 重置单设备（清理错误状态）
npu-smi set -i 0 -rst

# 重置所有设备
npu-smi set -rst -a

# 设置功耗上限（单位：瓦特）
npu-smi set -i 0 -pm 200

# 禁用/启用设备
npu-smi set -i 0 -d false   # 禁用
npu-smi set -i 0 -d true    # 启用
```

### 常见故障排查

| 故障现象 | 可能原因 | 排查命令 |
|---------|---------|---------|
| can not connect to driver | 驱动未加载 | lsmod \\| grep Ascend, service ascend-agent status |
| device not found | 设备未识别 | npu-smi info -i 0，确认驱动与 CANN 版本匹配 |
| 温度 > 85℃ | 散热异常 | 检查风扇/液冷，检查机房温度 |
| 功耗异常高 | 计算满载 | npu-smi info -p 对比正常基线 |
| ECC 错误 | 显存位翻转 | npu-smi info -i 0 -e 查看错误计数 |
| 设备 not available | 虚拟化占用或故障 | npu-smi set -i 0 -rst 重置，或重启 agent |

### 相关路径

| 路径 | 说明 |
|------|------|
| /usr/local/Ascend/driver/ | 驱动文件 |
| /usr/local/Ascend/nnae/ | CANN 基础包 |
| /usr/local/Ascend/nnrt/ | CANN 推理包 |
| /var/log/npu/smi/ | npu-smi 日志目录 |
| /var/log/npu/agent/ | 上层 agent 日志 |
""",
                reference_urls=[
                    "https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file",
                ]
            ),
            Skill(
                name="ascend-docker",
                description="Docker 容器配置：NPU 设备映射、卷挂载，开发环境隔离",
                keywords=["docker", "容器", "镜像", "NPU映射", "设备挂载", "卷", "容器编排"],
                category="运维",
                confidence="HIGH",
                content="""## 昇腾 NPU Docker 容器配置指南

在 Docker 容器中使用昇腾 NPU，需要正确映射设备文件和安装 CANN 驱动包。

### 基础 NPU 设备映射

```bash
# 基础运行容器（NPU 设备映射）
docker run -it \\
    --device /dev/davinci0 \\
    --device /dev/davinci1 \\
    --device /dev/davinci2 \\
    --device /dev/davinci3 \\
    --device /dev/davinci4 \\
    --device /dev/davinci5 \\
    --device /dev/davinci6 \\
    --device /dev/davinci7 \\
    --device /dev/Ascend910-s \\
    --device /dev/davinci_manager \\
    --device /dev/hisi_hdc \\
    --chardev /dev/hisi_hdc \\
    ascend-npu-runtime:8.0.RC1.beta \\
    bash
```

### 完整设备映射（含日志和驱动）

```bash
# 完整 NPU + HCCL + 驱动 设备映射
docker run -it \\
    --device /dev/davinci0 \\
    --device /dev/davinci1 \\
    --device /dev/davinci2 \\
    --device /dev/davinci3 \\
    --device /dev/Ascend910-s \\
    --device /dev/davinci_manager \\
    --device /dev/hisi_hdc \\
    --chardev /dev/hisi_hdc \\
    --ipc=host \\
    --device /dev/hccscommunicationcard0 \\
    -v /usr/local/Ascend:/usr/local/Ascend \\
    -v /var/log/npu:/var/log/npu \\
    ascend-npu-torch:8.0.RC1.beta \\
    bash
```

### Docker Run 关键参数说明

| 参数 | 说明 |
|------|------|
| `--device /dev/davinciN` | NPU 计算设备（N=0~7）|
| `--device /dev/Ascend910-s` | 主机与容器共享的调度资源 |
| `--device /dev/davinci_manager` | 设备管理接口（必须）|
| `--device /dev/hisi_hdc` | HCCL 集合通信必需 |
| `--ipc=host` | 共享内存模式，支持多卡通信 |
| `-v /usr/local/Ascend:/usr/local/Ascend` | CANN 驱动和算子库挂载 |
| `-v /var/log/npu:/var/log/npu` | 日志目录（故障排查用）|

### Docker Compose 配置

```yaml
version: "3.8"
services:
  npu-train:
    image: ascend-npu-torch:8.0.RC1.beta
    runtime: ascend-runtime  # 需要安装 ascend-runtime
    container_name: npu_train
    shm_size: "64gb"        # 共享内存（多卡通信必需）
    ipc: host               # 进程间通信模式
    volumes:
      - /usr/local/Ascend:/usr/local/Ascend
      - /var/log/npu:/var/log/npu
      - ./workspace:/workspace
    environment:
      - ASCEND_VISIBLE_DEVICES=0,1,2,3
      - HCCL_TIMEOUT=120
    deploy:
      resources:
        reservations:
          devices:
            - driver: ascend
              device_ids: ["0", "1", "2", "3"]
              capabilities: [gpu]
```

### Ascend Runtime 安装（宿主机）

```bash
# 1. 安装 ascend-runtime（宿主机侧，容器内不需要）
sudo apt install ./ ascend-runtime-8.0.RC1.linux.x86_64.run

# 2. 验证安装
npu-smi info

# 3. 启动容器时使用 --runtime ascend-runtime
docker run --runtime ascend-runtime \\
    --device /dev/davinci0 \\
    ... \\
    your-image bash
```

### PyTorch + NPU 容器环境验证

```bash
# 进入容器后验证 NPU 识别
python -c "
import torch
import torch.npu

print(f'PyTorch版本: {torch.__version__}')
print(f'NPU可用: {torch.npu.is_available()}')
print(f'设备数: {torch.npu.device_count()}')
for i in range(torch.npu.device_count()):
    print(f'  NPU {i}: {torch.npu.get_device_name(i)}')
"

# 验证 HCCL 通信
python -c "
import torch.distributed as dist
dist.init_process_group('hccl')
print('HCCL 初始化成功')
dist.destroy_process_group()
"
```

### 多卡/多节点训练配置

```bash
# 8卡训练启动
torchrun \\
    --nnodes=1 \\
    --nproc_per_node=8 \\
    --master_port=29500 \\
    train.py \\
    --model xxx \\
    --dataset xxx

# 多节点（2节点 × 8卡）
torchrun \\
    --nnodes=2 \\
    --node_rank=0 \\
    --nproc_per_node=8 \\
    --master_addr=10.0.0.1 \\
    --master_port=29500 \\
    train.py
```

### 常见问题排查

| 故障现象 | 可能原因 | 解决方法 |
|---------|---------|---------|
| `RuntimeError: ascend runtime not initialized` | 设备未映射 | 检查 --device 参数是否包含所有 davinci 设备 |
| `HCCL init failed` | 共享内存不足 | 添加 --shm-size=64gb 或 --ipc=host |
| `ImportError: libtorch.so not found` | CANN 未挂载 | 添加 -v /usr/local/Ascend:/usr/local/Ascend |
| `NPU not found` | runtime 未安装 | 宿主机安装 ascend-runtime.deb |
| 容器内 torch.npu.is_available()=False | 驱动版本不匹配 | 确认容器 CANN 版本与宿主机一致 |
""",
                reference_urls=[
                    "https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file",
                ]
            ),

            # 测试类
            Skill(
                name="hccl-test",
                description="HCCL 集合通信性能测试：带宽测试、AllReduce/AllGather 等集合操作基准测试",
                keywords=["hccl", "集合通信", "NCCL", "AllReduce", "AllGather", "Broadcast", "通信测试", "带宽"],
                category="测试",
                confidence="HIGH",
                content="""## HCCL 集合通信性能测试

HCCL（华为集合通信库）是昇腾 NPU 的通信库，用于多卡/多节点分布式训练中的集合通信操作。

### 基础带宽测试

```bash
# 2 卡 AllReduce 带宽测试
bash hccl_test -f allreduce_2p -b 32M -i 100

# 4 卡 AllReduce 带宽测试
bash hccl_test -f allreduce_4p -b 32M -i 100

# 查看所有可用测试用例
bash hccl_test -t
```

### 常用集合通信测试

```bash
# AllReduce（规约求和）
bash hccl_test -f allreduce_b256w32 -b 256M -i 1000

# AllGather（收集）
bash hccl_test -f allgather_b256w32 -b 256M -i 1000

# Broadcast（广播）
bash hccl_test -f broadcast_b256w32 -b 256M -i 1000

# ReduceScatter（分散规约）
bash hccl_test -f reducescatter_b256w32 -b 256M -i 1000
```

### 多节点 HCCL 测试

```bash
# 2节点测试（每节点2卡）
# 节点0:
bash hccl_test -f allreduce_4p \\
    -b 32M -i 100 \\
    --rank 0 \\
    --rank_size 2 \\
    --master_ip 10.0.0.1 --master_port 5678

# 节点1:
bash hccl_test -f allreduce_4p \\
    -b 32M -i 100 \\
    --rank 1 \\
    --rank_size 2 \\
    --master_ip 10.0.0.1 --master_port 5678
```

### 带宽基线参考

| 集合操作 | 理论带宽 | 正常实测 | 异常判断 |
|---------|---------|---------|---------|
| AllReduce（单卡）| ~900 GB/s | >800 GB/s | <500 GB/s |
| AllGather（单卡）| ~900 GB/s | >750 GB/s | <400 GB/s |
| NCCL Ring（8卡）| ~7.2 TB/s | >5.0 TB/s | <3.0 TB/s |

### 常见问题

| 现象 | 原因 | 解决方法 |
|------|------|---------|
| HCCL init timeout | 多节点网络不通 | 检查 --master_ip 和防火墙 |
| 带宽远低于理论值 | HCCL 算法配置不当 | 设置 HCCL_ALGO=Ring |
| 单卡带宽异常低 | 驱动问题 | 重装 CANN 或升级驱动 |
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="ais-bench",
                description="AI 模型评估工具：精度评估（MMLU/GSM8K/MMMU 等 15+ 基准）、性能压测、Function Call",
                keywords=["ais-bench", "评估", "基准测试", "MMLU", "GSM8K", "MMMU", "性能压测", "精度评估"],
                category="测试",
                confidence="HIGH",
                content="""## ais-bench 昇腾模型评估工具

ais-bench 是昇腾官方提供的 AI 模型精度评估和性能压测工具，支持 MMLU/GSM8K/MMMU 等 15+ 主流基准测试。

### 安装

```bash
pip install ais-bench
# 或从昇腾社区下载 wheel 包安装
pip install ais_bench-xxx.whl
```

### 精度评估

```bash
# MMLU 基准测试
ais-bench --model /path/to/model \\
    --task mmlu \\
    --device NPU \\
    --batch_size 8

# GSM8K 数学推理测试
ais-bench --model /path/to/model \\
    --task gsm8k \\
    --dataset gsm8k_test.jsonl \\
    --device NPU

# MMMU 多模态基准
ais-bench --model /path/to/model \\
    --task mmmu \\
    --dataset mmmu_val \\
    --device NPU
```

### 性能压测

```bash
# 吞吐量测试
ais-bench --model /path/to/model \\
    --task throughput \\
    --batch_size 16 \\
    --seq_length 2048 \\
    --device NPU \\
    --num_iterations 1000

# 延迟测试
ais-bench --model /path/to/model \\
    --task latency \\
    --batch_size 1 \\
    --seq_length 512 \\
    --device NPU
```

### 常用参数

| 参数 | 说明 |
|------|------|
| --task | 测试任务：mmlu / gsm8k / mmmu / throughput / latency |
| --model | 模型路径（HuggingFace 格式或 Megatron 格式）|
| --device | 设备类型：NPU / GPU |
| --batch_size | 批大小 |
| --seq_length | 输入序列长度 |
| --num_iterations | 迭代次数（性能测试用）|
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="training-mfu-calculator",
                description="MFU 计算工具：Dense/MoE 模型 FLOPs 计算、Ascend NPU 硬件峰值参考、性能分析报告",
                keywords=["MFU", "FLOPs", "计算力", "性能分析", "吞吐量", "硬件峰值", "算力"],
                category="测试",
                confidence="MEDIUM",
                content="""## MFU（Model FLOPS Utilization）算力利用率计算

MFU = 实际 FLOPS / 理论峰值 FLOPS，反映模型训练效率。

### Ascend 910B 硬件峰值

| 精度 | FP16 | BF16 | FP32 |
|------|------|------|------|
| 向量峰值 | 310 TFLOPS | 310 TFLOPS | 37.5 TFLOPS |
| 矩阵峰值 | 1248 TFLOPS | 1248 TFLOPS | — |

### 计算公式

```python
def calculate_mfu(
    model,          # 模型实例
    batch_size,     # 批大小
    seq_length,     # 序列长度
    num_layers,     # 层数
    hidden_size,     # 隐层维度
    num_heads,      # 注意力头数
    vocab_size,      # 词表大小
    step_time_ms,   # 每步耗时（毫秒）
):
    # 计算理论峰值 FLOPS（以 Llama-7B 为例）
    # 每个 token 的前向 FLOPS ≈ 2 * parameters * (1 - 2/3h) ≈ 2 * 7B * 0.33 ≈ 4.6T
    # 实际每步 FLOPS = 2 * num_parameters * (2*seq_len - 1) * batch_size
    flops_per_step = 2 * model.num_parameters * batch_size * (2 * seq_length - 1)

    # 理论峰值 = 硬件 FLOPS * 利用率系数
    hardware_tflops = 310  # Ascend 910B FP16
    mfu = (flops_per_step / (step_time_ms / 1000)) / (hardware_tflops * 1e12)
    return mfu * 100  # 百分比
```

### 经验参考值

| 模型 | MFU 基线 | 说明 |
|------|---------|------|
| GPT-3 175B（8卡）| 45-55% | 正常范围 |
| Llama-2 70B（8卡）| 40-52% | 正常范围 |
| 百亿参数（8卡）| 50-60% | 正常范围 |
| MoE 模型 | 30-45% | 专家并行通信开销大 |

### 提升 MFU 的方法

1. 增大 batch_size（提高计算/通信比）
2. 启用 NPU Graph 模式（减少调度开销）
3. 使用混合并行（TP+PP+DP 减少通信）
4. 开启 torch.compile JIT 编译
5. 使用 Chunked Prefill 减少碎片化
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="profiling-analysis",
                description="Profiling 性能分析：分析 step_trace_time.csv 识别下发、通信、计算瓶颈",
                keywords=["profiling", "性能分析", "瓶颈", "Trace", "计算", "通信", "下发"],
                category="分析",
                confidence="MEDIUM",
                content="""## Profiling 性能分析指南

昇腾 NPU 训练的性能分析通过采集 step_trace_time.csv 和 kernel 级别数据，识别计算/通信/下发瓶颈。

### 采集 Profiling 数据

```bash
# 启用 profiling 环境变量
export ASCEND_PROFILING_ENABLE=1
export ASCEND_PROFILING_OUTPUT_PATH=/workspace/profiling_result

# 运行训练任务
torchrun --nnodes=1 --nproc_per_node=8 train.py

# 会在 /workspace/profiling_result/ 下生成 step_trace_time.csv
```

### 分析 step_trace_time.csv

```python
import pandas as pd

df = pd.read_csv("step_trace_time.csv")

# 计算各类耗时占比
total_time = df["Duration(us)"].sum()
compute = df[df["KernelName"].str.contains("MatMul|Conv")]["Duration(us)"].sum()
comm = df[df["KernelName"].str.contains("AllReduce|AllGather")]["Duration(us)"].sum()
dispatch = df[df["KernelName"].str.contains("Enque")]["Duration(us)"].sum()

print(f"计算耗时: {compute/total_time*100:.1f}%")
print(f"通信耗时: {comm/total_time*100:.1f}%")
print(f"下发耗时: {dispatch/total_time*100:.1f}%")
```

### 常见瓶颈识别

| 瓶颈类型 | csv 特征 | 原因 | 解决方案 |
|---------|---------|------|---------|
| 计算瓶颈 | MatMul/Conv 占 >70% | batch太小 | 增大 batch_size |
| 通信瓶颈 | AllReduce 占 >30% | TP/PP 配置不当 | 调整并行度 |
| 下发瓶颈 | EnqueCub 调度耗时长 | kernel 碎片化 | 启用 NPU Graph |
| 内存瓶颈 | Allocator 占 >20% | 内存碎片 | 开启 gradient accumulation |

### 使用 MindInsight 可视化

```bash
# 启动 MindInsight
mindinsight start --port 8080 --profile /workspace/profiling_result

# 浏览器打开 http://localhost:8080 查看 Timeline 和 Kernel 统计
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),

            # 开发类
            Skill(
                name="torch_npu",
                description="PyTorch 昇腾扩展：环境检查、部署指引、PyTorch 迁移到 NPU 的完整指南",
                keywords=["torch_npu", "PyTorch", "迁移", "适配", "NPU", "Ascend", "环境", "安装", "cuda"],
                category="开发",
                confidence="HIGH",
                content="""## PyTorch NPU 迁移完整指南

torch_npu 是 PyTorch 在昇腾 NPU 上的适配扩展，提供与 CUDA API 兼容的 NPU API，支持从 CUDA 无缝迁移。

### 环境检查

```bash
# 1. 确认 CANN 已安装
npu-smi info

# 2. 确认 PyTorch 版本
python -c "import torch; print(torch.__version__)"

# 3. 安装 torch_npu
pip install torch-npu

# 4. 验证安装
python -c "
import torch
import torch.npu
print(f'NPU可用: {torch.npu.is_available()}')
print(f'设备数: {torch.npu.device_count()}')
print(f'当前设备: {torch.npu.current_device()}')
"
```

### CUDA → NPU 代码迁移

```python
# 迁移前（CUDA）
model = model.cuda()
inputs = inputs.cuda()
torch.cuda.synchronize()
torch.cuda.empty_cache()

# 迁移后（NPU）
model = model.npu()           # .cuda() → .npu()
inputs = inputs.npu()         # .cuda() → .npu()
torch.npu.synchronize()       # torch.cuda → torch.npu
torch.npu.empty_cache()       # torch.cuda → torch.npu

# 或者用字符串
model = model.to('npu')
inputs = inputs.to('npu')

# AMP 迁移
# 迁移前
from torch.cuda.amp import autocast, GradScaler
# 迁移后
from torch.npu.amp import autocast, GradScaler
```

### 分布式训练迁移

```python
# 迁移前
torch.distributed.init_process_group(backend='nccl')
torch.cuda.set_device(rank)

# 迁移后
torch.distributed.init_process_group(backend='hccl')  # nccl → hccl
torch.npu.set_device(rank)
```

### 常用 API 映射表

| CUDA API | NPU API |
|---------|---------|
| torch.cuda.is_available() | torch.npu.is_available() |
| torch.cuda.device_count() | torch.npu.device_count() |
| tensor.cuda() | tensor.npu() |
| torch.cuda.Stream() | torch.npu.Stream() |
| torch.cuda.synchronize() | torch.npu.synchronize() |
| torch.cuda.amp.GradScaler | torch.npu.amp.GradScaler |
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="atc-model-converter",
                description="ATC 模型转换：ONNX 转 .om 格式、OM 推理、精度对比、YOLO 端到端部署",
                keywords=["atc", "模型转换", "ONNX", "om", "离线模型", "YOLO", "推理", "精度对比"],
                category="开发",
                confidence="HIGH",
                content="""## ATC 模型转换工具（昇腾模型转换器）

ATC（Ascend Tensor Compiler）是华为昇腾 CANN 工具链中的模型编译组件，负责将 ONNX/TFLite/MindSpore 等格式模型转换为昇腾 .om 离线模型。

### 🔄 完整转换流程

#### 步骤 1：导出 ONNX 模型
```python
# PyTorch → ONNX
import torch
model = load_your_model()
model.eval()
dummy_input = torch.randn(1, 3, 640, 640)
torch.onnx.export(
    model, dummy_input,
    "model.onnx",
    input_names=["input"],
    output_names=["output"],
    dynamic_axes={"input": {0: "batch"}, "output": {0: "batch"}},
    opset_version=11
)
```

#### 步骤 2：ATC 转换 .om
```bash
# 标准转换命令
atc \\
    --model=model.onnx \\
    --output=model \\
    --framework=5 \\
    --input_shape="input:1,3,640,640" \\
    --input_format=NCHW \\
    --soc_version=Ascend310 \\
    --log=info
```

| 参数 | 说明 |
|------|------|
| `--model` | 输入模型路径（.onnx/.pb/.mindspore）|
| `--output` | 输出 .om 文件名（不含扩展名）|
| `--framework` | 原始框架：5=ONNX，3=TensorFlow，2=Caffe |
| `--input_shape` | 输入张量形状（动态 batch 用 -1）|
| `--soc_version` | 芯片版本：Ascend310 / Ascend910 |
| `--log` | 日志级别：error/warn/info |

#### 步骤 3：动态batch/动态分辨率
```bash
# 动态 batch（batch_size 支持 1~4）
atc \\
    --model=model.onnx \\
    --output=model_bs \\
    --framework=5 \\
    --input_shape="input:1,3,640,640" \\
    --dynamic_batch_size="1,2,3,4" \\
    --soc_version=Ascend310

# 动态分辨率（高宽可变）
atc \\
    --model=model.onnx \\
    --output=model_dyn \\
    --framework=5 \\
    --input_shape="input:1,3,-1,-1" \\
    --dynamic_image_size="320,416;640,640;960,1280" \\
    --soc_version=Ascend310
```

### 📊 精度对比验证
```python
import onnxruntime as ort
import aclruntime as acl

# ONNX 推理（FP32 参考）
ort_session = ort.InferenceSession("model.onnx")
ort_output = ort_session.run(None, {"input": input_data})

# ACL 推理（昇腾 .om）
session = acl.acl.rt.create(model_path="model.om")
acl_output = session.run(input_data)

# 对比结果
import numpy as np
diff = np.abs(ort_output - acl_output)
print(f"最大误差: {diff.max():.6f}")
print(f"平均误差: {diff.mean():.6f}")
```

### ⚠️ 常见错误处理
| 错误信息 | 原因 | 解决方法 |
|---------|------|---------|
| `shape mismatch` | input_shape 与模型不匹配 | 用 `atc --model=model.onnx --info` 查看真实输入 shape |
| `op not supported` | 算子不支持 | 用 `atc --insert_op_config` 添加自定义算子或替换算子 |
| `soc_version error` | 芯片版本错误 | 确认机器上 `npu-smi info` 显示的型号 |
| `dynamic shape error` | 动态维度配置错误 | 检查 `--dynamic_image_size` 格式是否正确 |

### 🚀 YOLO 端到端示例
```bash
# YOLOv5 ONNX → .om
atc \\
    --model=yolov5s.onnx \\
    --output=yolov5s \\
    --framework=5 \\
    --input_shape="images:1,3,640,640" \\
    --input_format=NCHW \\
    --dynamic_batch_size="1,2,4,8" \\
    --soc_version=Ascend310 \\
    --insert_op_config=./ops_insert.cfg \\
    --precision_mode=allow_fp32_to_fp16 \\
    --log=info
```""",
                reference_urls=[
                    "https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file",
                ]
            ),
            Skill(
                name="msmodelslim",
                description="模型压缩量化：W4A8/W8A8/W8A8S 量化、MoE/多模态模型支持、精度自动调优",
                keywords=["msmodelslim", "量化", "压缩", "W4A8", "W8A8", "MoE", "多模态", "INT4", "INT8"],
                category="开发",
                confidence="MEDIUM",
                content="""## msmodelslim 模型压缩量化工具

msmodelslim 是昇腾官方模型压缩工具，支持 W4A8/W8A8/W8A8S 等多种量化方案，适用于 Llama/Mixtral/MoE 等大模型。

### 安装

```bash
pip install msmodelslim
```

### 量化命令

```bash
# AWQ 量化（权重激活缩放）
msmodelslim llama \\
    --model /path/to/llama-7b \\
    --output ./llama-7b-w4a8 \\
    --quantization_bit 4 \\
    --quantization_method AWQ \\
    --device npu

# GPTQ 量化
msmodelslim llama \\
    --model /path/to/llama-7b \\
    --output ./llama-7b-w8a8 \\
    --quantization_bit 8 \\
    --quantization_method GPTQ \\
    --device npu

# 校准数据集（AWQ/GPTQ 必需）
msmodelslim llama \\
    --model /path/to/llama-7b \\
    --calibrate_dataset ./calibration_data.jsonl \\
    --quantization_bit 4 \\
    --quantization_method AWQ
```

### 量化后验证

```python
import torch
from msmodelslim import load_quantized_model

# 加载量化模型
model = load_quantized_model("llama-7b-w4a8", device="npu")

# 对比精度
original_output = original_model(input_ids)
quantized_output = model(input_ids)
diff = (original_output - quantized_output).abs().mean()
print(f"量化精度损失: {diff:.6f}")
```

### MoE 模型量化注意事项

```bash
# MoE 模型需单独量化 Expert 层
msmodelslim moe \\
    --model /path/to/mixtral-8x7b \\
    --output ./mixtral-8x7b-w4a8 \\
    --quantization_bit 4 \\
    --moe_num_experts 8 \\
    --expert_router_type topk
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="vllm-ascend",
                description="vLLM 推理引擎：离线批推理、OpenAI 兼容 API、量化模型服务、分布式推理",
                keywords=["vllm", "推理", "LLM", "大模型", "OpenAI", "API", "量化", "分布式", "批量推理"],
                category="开发",
                confidence="MEDIUM",
                content="""## vLLM 昇腾 NPU 推理引擎

vLLM-Ascend 是 vLLM 在昇腾 NPU 上的适配版本，提供高吞吐量 LLM 推理服务，支持 PagedAttention、OpenAI 兼容 API。

### 安装

```bash
pip install vllm-ascend
# 或从源码编译
git clone https://github.com/ascend/vllm-ascend.git
cd vllm-ascend && pip install .
```

### 离线推理

```bash
python -m vllm.entrypoints.openai.api_server \\
    --model /path/to/llama-7b \\
    --device npu \\
    --tensor-parallel-size 2 \\
    --port 8000
```

### OpenAI 兼容 API

```bash
# 启动服务
vllm serve /path/to/llama-7b \\
    --device npu \\
    --host 0.0.0.0 \\
    --port 8000

# 调用示例
curl http://localhost:8000/v1/chat/completions \\
    -H "Content-Type: application/json" \\
    -d '{
        "model": "llama-7b",
        "messages": [{"role": "user", "content": "Hello!"}],
        "max_tokens": 256
    }'
```

### 量化模型推理

```bash
# INT8 量化模型
vllm serve /path/to/llama-7b-int8 \\
    --device npu \\
    --quantization awq \\
    --max-model-len 4096
```

### 性能调优

```bash
# 高吞吐配置
vllm serve /path/to/model \\
    --device npu \\
    --tensor-parallel-size 4 \\
    --gpu-memory-utilization 0.9 \\
    --max-num-batched-tokens 8192 \\
    --max-num-seqs 64
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="ascendc",
                description="AscendC 算子开发：FFN/GMM/MoE 等 Transformer 算子实现、CANN API 示例",
                keywords=["ascendc", "算子", "kernel", "CANN", "API", "FFN", "GEMM", "MoE", "自定义算子"],
                category="开发",
                confidence="MEDIUM",
                content="""## AscendC 算子开发指南

AscendC 是昇腾 CANN 的算子开发接口，支持在 Host（Python/C++）和 Device（NPU Kernel）两侧编写自定义算子。

### 基础算子开发流程

```cpp
// kernel_impl.cpp — Device 侧算子实现
#include "acl/acl.h"
#include "kernel_operator.h"

// 定义算子类型和名称
REG_OP(FlashAttention)
    .INPUT(query, DataType::DT_FLOAT)
    .INPUT(key, DataType::DT_FLOAT)
    .INPUT(value, DataType::DT_FLOAT)
    .OUTPUT(output, DataType::DT_FLOAT)
    .ATTR(head_dim, int, 64)
    .ATTR(num_heads, int, 12)
    .OP_END();

// Kernel 实现
class FlashAttentionKernel {
public:
    __aicore__ void DoCompute(GM_ADDR query, GM_ADDR key,
                                GM_ADDR value, GM_ADDR output) {
        // 1. 分配 GM（Global Memory）临时缓冲区
        LocalTensor<float> q = GetGMAddr<float>(query);
        // 2. 搬入数据到 UB（Unified Buffer）
        // 3. 在 UB 上计算 attention
        // 4. 搬出结果
    }
};

// 注册算子
REG_OP_KERNEL(flash_attention, flash_attention_Provider,
              FlashAttentionKernel, flash_attentionKernelOpt);
```

### 昇腾 NPU 内存层级

| 层级 | 大小 | 带宽 | 用途 |
|------|------|------|------|
| L1 Cache | 256KB/核 | 8 TB/s | kernel 代码缓存 |
| L2 Cache | 8MB/核 | 2 TB/s | 中间结果缓存 |
| Unified Buffer (UB) | 512KB/核 | 8 TB/s | 算子计算缓冲 |
| Global Memory | ~64 GB | 400 GB/s | 模型权重/输入输出 |

### 关键开发原则

1. 尽量在 UB 上完成计算，减少与 Global Memory 的交互
2. 使用 `GetSingleBestTiling` 获得最优分块策略
3. 避免 `if-else` 分支，分支预测在 NPU 上代价高
4. 合理使用 `pipe_barrier` 同步数据搬入搬出
5. 用 `profiling` 工具验证 kernel 性能

### 编译和注册

```bash
# 编译算子
atc --opKernel=flash_attention \\
    --kernel_name=flash_attentionKernel \\
    --op_file=./kernel/flash_attention_op.json \\
    -- Soc_version=Ascend910 \\
    --log=info
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="ascend-opplugin",
                description="op-plugin 环境安装与 torch_npu 自定义算子接入",
                keywords=["opplugin", "自定义算子", "算子插件", "tiling", "workspace", "kernel"],
                category="开发",
                confidence="MEDIUM",
                content="""## Ascend op-plugin 自定义算子接入

op-plugin 是 torch_npu 的自定义算子扩展机制，允许在 PyTorch 层注册昇腾 NPU 的自定义算子实现。

### 安装 op-plugin

```bash
# 方式一：pip 安装（推荐）
pip install ascend-opplugin

# 方式二：从源码编译
git clone https://github.com/ascend/ascend-opplugin.git
cd ascend-opplugin && bash build.sh
pip install ./dist/ascend_opplugin*.whl
```

### 验证安装

```python
import torch
import ascend_opplugin

# 检查自定义算子是否注册
print(ascend_opplugin.list_custom_ops())
# 输出示例：['flash_attention', 'rms_norm', 'fused_linear']
```

### 自定义算子注册

```python
import torch
from ascend_opplugin import register_custom_op

# 注册自定义 Flash Attention 算子
@register_custom_op(['npu', 'cpu'], 'flash_attention')
def flash_attention(query, key, value, scale):
    \'\'\'
    自定义 flash attention 实现
    会在 NPU 上调用底层 TIK/CANN 实现
    \'\'\'
    return torch.ops.flash_attention(query, key, value, scale)
```

### 使用自定义算子加速推理

```python
import torch
import ascend_opplugin

# 用自定义算子替换标准实现
model.bert.encoder.layer[0].attention.forward = ascend_opplugin.replace_with_npu_attention(
    model.bert.encoder.layer[0].attention
)
```

### Tiling 配置

```python
# 配置 tiling 参数（影响 NPU 内存分配）
tiling_config = ascend_opplugin.TilingConfig(
    tile_size=512,        # tile 大小
    num_stages=2,         # 流水线 stages
    buffer_mode="double"   # 单/双缓冲
)
ascend_opplugin.set_tiling_config(tiling_config)
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),

            # MindSpeed LLM 全流程
            Skill(
                name="mindspeed-llm-pipeline",
                description="MindSpeed-LLM 端到端流水线：环境搭建→数据预处理→权重转换→训练→评估→导出",
                keywords=["mindspeed", "LLM", "大模型", "训练", "全流程", "流水线", "端到端"],
                category="开发",
                confidence="HIGH",
                content="""## MindSpeed-LLM 全流程流水线

MindSpeed-LLM 是昇腾 NPU 上的 LLM 训练框架，基于 Megatron-LM 深度定制，支持预训练/SFT/LoRA/QLoRA 全流程。

### 完整流程概览

```
环境搭建（CANN + torch_npu + MindSpeed）
        ↓
数据预处理（Alpaca/ShareGPT → 分词 → 二进制打包）
        ↓
权重转换（HF ↔ Megatron，TP/PP 切分）
        ↓
分布式训练（预训练 / SFT / LoRA / QLoRA）
        ↓
评估导出（MindSpeed → HF 格式导出）
```

### 各环节详情

1. **环境搭建** → mindspeed-llm-env-setup 技能
2. **数据预处理** → mindspeed-llm-data-prep 技能
3. **权重转换** → mindspeed-llm-weight-prep 技能
4. **训练启动** → mindspeed-llm-training 技能
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="mindspeed-llm-env-setup",
                description="MindSpeed-LLM 环境搭建：CANN + torch_npu + MindSpeed + Megatron-LM 安装配置",
                keywords=["mindspeed", "环境", "安装", "CANN", "Megatron", "配置"],
                category="开发",
                confidence="HIGH",
                content="""## MindSpeed-LLM 环境搭建

### 依赖版本要求

| 组件 | 版本 |
|------|------|
| CANN | >= 8.0.RC1 |
| PyTorch | >= 2.1.0 |
| torch_npu | 与 CANN 版本匹配 |
| MindSpeed-LLM | latest |
| Megatron-LM | 配套版本 |

### 安装步骤

```bash
# 1. 安装 CANN（昇腾计算库）
wget https://昇腾社区下载链接/ascend-xxx.run
bash ascend-xxx.run --install

# 2. 安装 PyTorch + torch_npu
pip install torch>=2.1.0
pip install torch-npu --index-url https:// Ascend wheel 仓库

# 3. 安装 MindSpeed-LLM
git clone https://github.com/ascend-mindspeed/mindspeed-llm.git
cd mindspeed-llm
pip install -e .

# 4. 验证安装
python -c "import mindspeed; print(mindspeed.__version__)"
python -c "import torch; print(torch.npu.is_available())"
```

### 启动训练环境变量

```bash
export HCCL_KERNEL_DEBUG=0
export ASCEND_VISIBLE_DEVICES=0,1,2,3,4,5,6,7
export PYTORCH_NPU_ALLOCATOR_CONFIG=expandable_segments:True
export HCCL_WHITELIST_DISABLE=0
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="mindspeed-llm-data-prep",
                description="MindSpeed-LLM 数据预处理：Alpaca/ShareGPT/预训练数据格式转换、分词打包",
                keywords=["mindspeed", "数据", "预处理", "分词", "tokenize", "Alpaca", "ShareGPT"],
                category="开发",
                confidence="HIGH",
                content="""## MindSpeed-LLM 数据预处理

### Alpaca 格式

```json
[
  {
    "instruction": "用一句话解释量子物理",
    "input": "",
    "output": "量子物理是研究微观粒子运动规律的物理学分支..."
  }
]
```

### ShareGPT 格式

```json
[
  {
    "conversations": [
      {"from": "human", "value": "你好"},
      {"from": "gpt", "value": "你好！有什么可以帮你？"}
    ]
  }
]
```

### 分词打包

```bash
# 分词
python mindspeed/data/tokenizer_preprocess.py \\
    --input_file ./data/alpaca.json \\
    --output_file ./data/alpaca_tokenized \\
    --tokenizer meta-llama/Llama-2-7b-hf \\
    --max_seq_length 2048

# 二进制打包（用于 Megatron 训练）
python mindspeed/data/prepack_data.py \\
    --input_file ./data/alpaca_tokenized \\
    --output_file ./data/alpacapacked \\
    --dtype fp16
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="mindspeed-llm-weight-prep",
                description="MindSpeed-LLM 权重转换：HF↔Megatron 格式转换、LoRA 权重合并、TP/PP 切分",
                keywords=["mindspeed", "权重", "转换", "LoRA", "合并", "TP", "PP", "切分"],
                category="开发",
                confidence="HIGH",
                content="""## MindSpeed-LLM 权重转换

详细内容已在 MindSpeedTool.weight_prep 分支完整覆盖，包括：
- HF ↔ Megatron 格式互转（hf2megatron.py / megatron2hf.py）
- LoRA / QLoRA 权重合并（merge_lora.py，含 NF4 dequantize）
- TP/PP 切分配置（torchrun 参数详解）
- HCCL 分布式通信配置

请通过技能卡「MindSpeed 权重转换」获取完整命令和配置示例。
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="mindspeed-llm-training",
                description="MindSpeed-LLM 训练启动：预训练/SFT/LoRA/QLoRA 分布式训练、可选评估",
                keywords=["mindspeed", "训练", "SFT", "LoRA", "QLoRA", "分布式", "预训练"],
                category="开发",
                confidence="HIGH",
                content="""## MindSpeed-LLM 训练启动

### 分布式训练基础命令

```bash
# 8卡预训练（TP=4, PP=2）
torchrun \\
    --nnodes=1 \\
    --nproc_per_node=8 \\
    --master_port=29500 \\
    mindspeed/train.py \\
    --model-config Llama2-7B \\
    --train-data /path/to/data \\
    --tensor-model-parallel-size 4 \\
    --pipeline-model-parallel-size 2 \\
    --num-layers 32 \\
    --hidden-size 4096 \\
    --ffn-hidden-size 11008 \\
    --num-attention-heads 32 \\
    --micro-batch-size 1 \\
    --global-batch-size 32 \\
    --lr 1e-5 \\
    --max-steps 10000
```

### SFT 微调

```bash
torchrun \\
    --nnodes=1 --nproc_per_node=8 \\
    mindspeed/train.py \\
    --mode sft \\
    --model-config Llama2-7B \\
    --train-data /path/to/sft_data \\
    --tensor-model-parallel-size 4 \\
    --pipeline-model-parallel-size 2 \\
    --lr 2e-5 \\
    --max-steps 5000
```

### LoRA / QLoRA

```bash
torchrun \\
    --nnodes=1 --nproc_per_node=8 \\
    mindspeed/train.py \\
    --mode lora \\
    --lora-rank 16 \\
    --lora-alpha 32 \\
    --lora-dropout 0.05 \\
    --model-config Llama2-7B \\
    --train-data /path/to/sft_data
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),

            # Diffusers
            Skill(
                name="diffusers-ascend-env-setup",
                description="Diffusers 环境配置：CANN 版本检测、PyTorch + torch_npu 安装、Diffusers 安装验证",
                keywords=["diffusers", "环境", "安装", "CANN", "StableDiffusion", "图片生成"],
                category="开发",
                confidence="MEDIUM",
                content="""## Diffusers 昇腾 NPU 环境配置

### 安装步骤

```bash
# 1. CANN 版本检测
npu-smi info | head -5

# 2. 安装 PyTorch + torch_npu
pip install torch>=2.0.0 torch-npu

# 3. 安装 diffusers + accelerate
pip install diffusers accelerate

# 4. 安装昇腾适配的 optimum
pip install optimum[ascend]
```

### 验证安装

```python
import torch
from diffusers import StableDiffusionPipeline

pipe = StableDiffusionPipeline.from_pretrained(
    "runwayml/stable-diffusion-v1-5",
    torch_dtype=torch.float16,
)
pipe = pipe.to("npu")

image = pipe("a photo of an astronaut on a horse").images[0]
image.save("output.png")
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="diffusers-ascend-pipeline",
                description="Diffusers Pipeline 推理：环境预检、通用推理（图像/视频）、内存优化、LoRA 集成",
                keywords=["diffusers", "推理", "Pipeline", "图像", "视频", "LoRA", "生成"],
                category="开发",
                confidence="MEDIUM",
                content="""## Diffusers 昇腾 Pipeline 推理

### 基础图像生成

```python
import torch
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler

pipe = StableDiffusionPipeline.from_pretrained(
    "runwayml/stable-diffusion-v1-5",
    torch_dtype=torch.float16,
)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(
    pipe.scheduler.config
)
pipe = pipe.to("npu")

# NPU 内存优化：启用 xformers
pipe.enable_xformers_memory_efficient_attention()

image = pipe(
    prompt="a beautiful landscape",
    num_inference_steps=20,
    guidance_scale=7.5
).images[0]
image.save("output.png")
```

### LoRA 集成

```python
pipe = StableDiffusionPipeline.from_pretrained(
    "runwayml/stable-diffusion-v1-5",
    torch_dtype=torch.float16,
).to("npu")

pipe.load_lora_weights("/path/to/lora_weights")
pipe.fuse_lora(lora_scale=0.8)

image = pipe("a photo in the style of <lora>").images[0]
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),

            # 辅助工具
            Skill(
                name="github-issue-summary",
                description="GitHub Issue 分析：从已关闭 issue 生成故障排查案例、根因分析、经验总结",
                keywords=["github", "issue", "故障", "排查", "案例", "问题"],
                category="开发",
                confidence="LOW",
                content="""## GitHub Issue 分析工具

此技能用于分析 GitHub issues 并生成故障排查案例。

### 使用方法

提供昇腾相关 GitHub 仓库的 issue 列表，系统将分析并生成：
- 故障现象分类统计
- 根因分析
- 解决方案汇总
- 经验总结

### 示例

当遇到昇腾 NPU 相关问题时，可以通过以下方式获取类似问题的解决方案：
1. 访问昇腾官方 GitHub 仓库
2. 搜索相关 issue 或 discussions
3. 参考已关闭 issues 中的解决方案

### 常用昇腾相关仓库

- https://github.com/ascend-ai-coding/awesome-ascend-skills
- https://github.com/ascend-mindspeed/mindspeed-llm
- https://github.com/ascend-research/ascend-docs
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),

            # GPU适配相关
            Skill(
                name="npu-adapter-reviewer",
                description="GPU代码到昇腾NPU适配审查专家：全面审查GPU到NPU迁移的堵点",
                keywords=["GPU", "NPU", "适配", "迁移", "审查", "CUDA", "代码审查"],
                category="开发",
                confidence="MEDIUM",
                content="""## GPU → NPU 代码适配审查

此技能用于全面审查 PyTorch CUDA 代码到昇腾 NPU 的迁移堵点。

### 常见迁移堵点清单

| 类别 | 问题 | 解决方向 |
|------|------|---------|
| API 映射 | torch.cuda → torch.npu | 使用 skills_tool 查询对应 NPU API |
| 精度 | FP32 → FP16/BF16 | 检查 AMP 配置 |
| 分布式 | NCCL → HCCL | backend 参数修改 |
| 内存 | cudaMemcpy | 使用 npu.memcpy 系列 |
| 自定义算子 | CUDA Kernel | AscendC/AscendCL 重写 |
| 第三方库 | CUDA 特有库 | 寻找 NPU 替代方案 |

### 审查流程

1. **API 清单提取**：使用 AnalyzeTool 提取所有 CUDA API
2. **逐条映射**：对照知识库规则，确认 HIGH/MEDIUM/LOW/UNKNOWN
3. **UNKNOWN 处理**：使用 LLM 推理，并标注需人工 review
4. **集成测试**：在 NPU 上验证修改后的代码
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="simple-vector-triton-gpu-to-npu",
                description="将简单Vector类型Triton算子从GPU迁移到昇腾NPU",
                keywords=["Triton", "GPU", "NPU", "算子", "迁移", "Vector"],
                category="开发",
                confidence="MEDIUM",
                content="""## Vector 类型 Triton 算子 GPU → NPU 迁移

### 迁移步骤

```python
# GPU Triton 算子（Python）
import triton
import triton.language as tl

@triton.jit
def vector_add_kernel(x_ptr, y_ptr, output_ptr, n_elements, BLOCK_SIZE: tl.constexpr):
    pid = tl.program_id(axis=0)
    block_start = pid * BLOCK_SIZE
    offsets = block_start + tl.arange(0, BLOCK_SIZE)
    mask = offsets < n_elements
    x = tl.load(x_ptr + offsets, mask=mask)
    y = tl.load(y_ptr + offsets, mask=mask)
    output = x + y
    tl.store(output_ptr + offsets, output, mask=mask)

# 迁移到 AscendC TIK 方式
# 使用昇腾 DSL 重写上述计算
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),

            # ========== 迁移调优类技能 ==========
            Skill(
                name="tuning-precision-amp",
                description="混合精度训练调优：PyTorch AMP 到 torch.npu.amp 迁移、Loss Scale 配置、精度验证",
                keywords=["amp", "mixed precision", "loss scale", "fp16", "bf16", "autocast", "gradscaler", "精度调优", "混合精度", "迁移调优"],
                category="调优",
                confidence="HIGH",
                content="""## AMP 混合精度调优

### CUDA → NPU 迁移

```python
# 迁移前（CUDA）
from torch.cuda.amp import autocast, GradScaler
scaler = GradScaler()

# 迁移后（NPU）
from torch.npu.amp import autocast, GradScaler
scaler = GradScaler()

# 使用示例
with autocast():
    outputs = model(inputs)
loss = criterion(outputs, targets)
scaler.scale(loss).backward()
scaler.step(optimizer)
scaler.update()
```

### Loss Scale 配置

```python
# 动态 Loss Scale（推荐，自动调整）
scaler = GradScaler(init_scale=1024.0, growth_factor=2.0, backoff_factor=0.5, growth_interval=2000)

# 固定 Loss Scale
scaler = GradScaler(init_scale=128.0)

# 环境变量配置
export ASCEND_CLI_MIN_LOSS_SCALE=1.0
export ASCEND_CLI_MAX_LOSS_SCALE=65536.0
```

### 精度验证

```python
# 训练后对比：CUDA FP32 vs NPU AMP
import numpy as np
cuda_outputs = cuda_model(input)
npu_outputs = npu_model(input)
diff = np.abs(cuda_outputs - npu_outputs).max()
relative_error = diff / np.abs(cuda_outputs).max()
print(f"最大绝对误差: {diff:.6f}")
print(f"最大相对误差: {relative_error*100:.4f}%")
# 误差 < 1% 通常可接受
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="tuning-performance",
                description="性能调优：torch.compile JIT 编译、NPU Graph 模式、内存优化、profiling 分析",
                keywords=["performance", "profiling", "graph", "compile", "optimize", "throughput", "性能调优", "JIT", "编译优化"],
                category="调优",
                confidence="HIGH",
                content="""## 性能调优

### torch.compile JIT 编译

```python
import torch

# 基础 JIT 编译
model = torch.compile(model, mode="reduce-overhead")

# 推荐配置（平衡编译时间和性能）
model = torch.compile(
    model,
    mode="max-autotune",     # 自动搜索最优 kernel 配置
    fullgraph=True,            # 确保整图编译，无 fallback
    dynamic=True              # 动态 shape 支持
)

# 验证编译后性能
import time
for i in range(10):
    _ = model(input)  # warmup

start = time.time()
for i in range(100):
    _ = model(input)
print(f"编译后延迟: {(time.time()-start)/100*1000:.2f}ms")
```

### NPU Graph 模式

```python
import torch.npu.graph as npu_graph

# 创建 NPU Graph（减少调度开销）
npu_graph.set_enable_graph(True)
# 运行训练步骤
npu_graph.capture_begin()
# ... 训练代码 ...
npu_graph.capture_end()
npu_graph.replay()
npu_graph.set_enable_graph(False)
```

### 内存优化

```bash
# 环境变量优化
export PYTORCH_NPU_ALLOCATOR_CONFIG=expandable_segments:True,max_split_size_mb:128
export HCCL_P2P_NCHANNEL_NUM=4
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="tuning-distributed",
                description="分布式训练调优：NCCL 到 HCCL 迁移、多卡训练配置、集合通信优化",
                keywords=["distributed", "hccl", "nccl", "multinode", "parallel", "allreduce", "分布式调优", "集合通信", "多卡训练"],
                category="调优",
                confidence="HIGH",
                content="""## 分布式训练调优

### NCCL → HCCL 迁移

```python
# 迁移前
torch.distributed.init_process_group(backend="nccl")
torch.cuda.set_device(rank)

# 迁移后
torch.distributed.init_process_group(backend="hccl")
torch.npu.set_device(rank)
```

### 8卡训练配置

```bash
# TP=4, PP=2, DP=1（总并行度=8）
torchrun \\
    --nnodes=1 \\
    --nproc_per_node=8 \\
    --nohup python train.py \\
    --tensor-model-parallel-size 4 \\
    --pipeline-model-parallel-size 2 \\
    --world_size 8 \\
    --rank 0 \\
    --master_addr localhost \\
    --master_port 29500
```

### HCCL 通信优化

```bash
# HCCL 环形通信（适合大模型）
export HCCL_ALGO=Ring

# HCCL 连通性检测
bash hccl_test -f allreduce_8p -b 32M -i 10
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
            Skill(
                name="tuning-convergence",
                description="收敛性调优：训练收敛验证、精度对比、梯度检查点、动态形状处理",
                keywords=["convergence", "收敛", "精度验证", "gradient checkpoint", "dynamic shape", "loss对比"],
                category="调优",
                confidence="MEDIUM",
                content="""## 收敛性调优

### 梯度检查点（Gradient Checkpointing）

```python
# 减少显存同时保持收敛性
from torch.utils.checkpoint import checkpoint

# 将 Transformer 层拆分为多个 checkpoint 区段
class TransformerLayer(nn.Module):
    def forward(self, x):
        return checkpoint(
            self._forward_fn, x,
            use_reentrant=False  # 昇腾 NPU 推荐 use_reentrant=False
        )

# 内存节省约 30-40%，步时间增加约 20%
```

### Loss 对比验证

```python
# 对比参考基线（GPU/CPU FP32）vs NPU AMP 收敛曲线
import matplotlib.pyplot as plt

gpu_losses = [...]
npu_losses = [...]

plt.plot(gpu_losses, label='GPU FP32 baseline')
plt.plot(npu_losses, label='NPU AMP')
plt.xlabel('Step')
plt.ylabel('Loss')
plt.legend()
plt.savefig('convergence_comparison.png')
```

### 动态 shape 处理

```bash
# 启用动态 shape 支持
export PYTORCH_NPU_ALLOCATOR_CONFIG=expandable_segments:True
export ASCEND_DYNAMIC_SHAPE_ENABLE=1

# 注意：动态 shape 可能略微影响性能，建议固定 batch 时关闭
```
""",
                reference_urls=["https://github.com/ascend-ai-coding/awesome-ascend-skills?tab=readme-ov-file"]
            ),
        ]

        self.skills.extend(builtin_skills)

    def search_skills(self, query: str, threshold: float = 0.1) -> List[SkillMatch]:
        """
        搜索匹配的技能

        Args:
            query: 用户查询
            threshold: 匹配阈值，低于此值的不会返回

        Returns:
            匹配的技能列表，按相关度排序
        """
        matches = []

        for skill in self.skills:
            score = skill.match_score(query)

            if score >= threshold:
                # 找出匹配的关键词
                query_lower = query.lower()
                matched_kws = [kw for kw in skill.keywords if kw.lower() in query_lower]

                matches.append(SkillMatch(
                    skill=skill,
                    match_score=score,
                    matched_keywords=matched_kws,
                    suggested_action=self._get_suggested_action(skill, query)
                ))

        # 按匹配分数排序
        matches.sort(key=lambda x: x.match_score, reverse=True)
        return matches

    def _get_suggested_action(self, skill: Skill, query: str) -> str:
        """根据技能和查询生成建议操作"""
        query_lower = query.lower()

        # 根据不同场景生成建议
        if "迁移" in query_lower or "适配" in query_lower:
            return f"使用 {skill.name} 技能进行代码迁移和适配"
        elif "安装" in query_lower or "环境" in query_lower:
            return f"使用 {skill.name} 技能进行环境配置"
        elif "测试" in query_lower or "评估" in query_lower:
            return f"使用 {skill.name} 技能进行测试和评估"
        elif "推理" in query_lower or "部署" in query_lower:
            return f"使用 {skill.name} 技能进行推理部署"
        elif "优化" in query_lower or "性能" in query_lower:
            return f"使用 {skill.name} 技能进行性能优化"
        else:
            return f"使用 {skill.name} 技能: {skill.description}"

    def get_skill_by_name(self, name: str) -> Optional[Skill]:
        """根据名称获取技能"""
        for skill in self.skills:
            if skill.name.lower() == name.lower():
                return skill
        return None

    def get_skills_by_category(self, category: str) -> List[Skill]:
        """根据类别获取技能"""
        return [s for s in self.skills if s.category == category]

    def add_skill(self, skill: Skill):
        """添加新技能"""
        # 检查是否已存在
        existing = self.get_skill_by_name(skill.name)
        if existing:
            # 更新现有技能
            existing.description = skill.description
            existing.keywords = skill.keywords
            existing.content = skill.content
        else:
            self.skills.append(skill)

    def get_all_skills(self) -> List[Skill]:
        """获取所有技能"""
        return self.skills

    def get_skill_stats(self) -> Dict:
        """获取技能统计"""
        categories = {}
        for skill in self.skills:
            cat = skill.category or "未分类"
            categories[cat] = categories.get(cat, 0) + 1

        return {
            "total": len(self.skills),
            "by_category": categories,
            "total_keywords": sum(len(s.keywords) for s in self.skills)
        }


# 全局技能引擎实例
_skills_engine: Optional[SkillsEngine] = None


def get_skills_engine() -> SkillsEngine:
    """获取技能引擎实例"""
    global _skills_engine
    if _skills_engine is None:
        _skills_engine = SkillsEngine()
    return _skills_engine
