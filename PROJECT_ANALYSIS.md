# 昇腾 PyTorch 迁移助手 项目详细解析

> 项目路径: `E:\work\Agents\ascend_pytorch_migration_assistant`
> 分析日期: 2026-03-27
> 项目版本: 1.3.0

---

## 一、项目概述

**昇腾 PyTorch 迁移助手 (Ascend PyTorch Migration Assistant)** 是一个将 PyTorch CUDA 代码迁移到华为昇腾 NPU 平台的专业工具，基于昇腾官方 PyTorch 扩展文档 (Ascend Extension for PyTorch 7.3.0)。

**核心原则**: Accuracy First — 不确定的内容绝不自动迁移，宁可标记待人工 review，也不输出错误信息。

---

## 二、解决方案详细设计

### 2.1 核心架构

```
ascend_pytorch_migration_assistant/
├── 0_home.py                  # Streamlit 主入口（主页/Agent首页）
├── run.py                     # 快速启动脚本
├── cli.py                     # CLI 命令行工具
├── setup_project.py           # 项目初始化脚本
├── demo_skills_trigger.py     # 技能触发演示
├── requirements.txt           # 依赖清单
│
├── pages/                     # Streamlit 多页面（共9页，已汉化）
│   ├── 1_快速开始.py
│   ├── 2_项目分析.py
│   ├── 3_代码迁移.py
│   ├── 4_知识库.py
│   ├── 5_迁移报告.py
│   ├── 6_设置.py
│   ├── 7_技能库.py
│   ├── 8_迁移调优.py
│   └── 9_使用指南.py
│
├── core/                      # 核心业务逻辑
│   ├── analyzer/              # 代码分析器 (AST + 正则双检测)
│   │   └── python_analyzer.py  # PyTorchAnalyzer 类
│   ├── migration/             # 迁移引擎
│   │   └── migration_engine.py # MigrationEngine 类
│   ├── skills/                # 技能库引擎
│   │   └── skills_engine.py   # SkillsEngine 类
│   └── tuning/                # 调优模块 (v1.2.0 新增)
│       ├── tuning_agent.py    # 调优编排器
│       ├── precision_tuner.py # 精度调优
│       ├── performance_tuner.py # 性能调优
│       └── distributed_tuner.py # 分布式调优
│
├── knowledge_base/            # 知识库
│   ├── __init__.py            # 核心类: MigrationRule, ConfidenceLevel, Source
│   ├── api_rules/             # API 迁移规则 (YAML)
│   │   ├── cuda_device_api.yaml      # DEVICE_001~008
│   │   ├── cuda_memory_api.yaml      # MEMORY_001~006
│   │   ├── cuda_stream_api.yaml      # STREAM_001~003
│   │   ├── cuda_amp_api.yaml         # AMP_001~003
│   │   └── cuda_distributed_api.yaml # DIST_001~005
│   └── tuning_rules/          # 调优规则
│       └── tuning_rules.yaml
│
├── docs_updater/              # 官方文档更新器
│   └── fetcher.py             # AscendDocsFetcher, DocsUpdateScheduler
│
├── test_samples/              # 测试样本
│   ├── README.md
│   └── sample_cuda_training.py
│
└── config/                    # 配置目录
```

### 2.2 核心模块详解

#### (1) 分析器 (`core/analyzer/python_analyzer.py`)

| 项目 | 说明 |
|------|------|
| 核心类 | `PyTorchAnalyzer` |
| 检测方法 | AST + 正则双检测机制 |
| 主要方法 | `analyze_file()`, `analyze_project()`, `_detect_cuda_apis()`, `_find_matching_rule()` |
| 输出数据类 | `APICall`, `FileAnalysisResult`, `ProjectAnalysisResult` |

**检测流程**:
1. 使用 AST 解析 Python 源代码
2. 使用正则表达式辅助检测 CUDA API 模式
3. 匹配知识库中的迁移规则
4. 汇总分析结果

#### (2) 迁移引擎 (`core/migration/migration_engine.py`)

| 项目 | 说明 |
|------|------|
| 核心类 | `MigrationEngine` |
| 核心原则 | 不确定内容永不自动迁移 |
| 主要方法 | `migrate_file()`, `_apply_rule()`, `preview_migration()`, `generate_migration_report()` |
| 输出数据类 | `MigrationChange`, `FileMigrationResult`, `ProjectMigrationResult` |

**特殊处理逻辑**:
- `torch.cuda.empty_cache()` 迁移时自动添加 `torch.npu.synchronize()` 前置调用
- NCCL → HCCL 自动替换
- 支持 dry_run 预览模式

#### (3) 知识库 (`knowledge_base/`)

**核心类** (`knowledge_base/__init__.py`):

```python
class ConfidenceLevel(Enum):
    HIGH    # 自动应用
    MEDIUM  # 带警告应用
    LOW     # 需人工 review
    UNKNOWN # 标记待确认

class SourceType(Enum):
    OFFICIAL_DOCS      # 官方文档
    OFFICIAL_API_REF   # 官方 API 参考
    COMMUNITY          # 社区经验
    VERIFIED_BY_TEST   # 测试验证
    INFERRED           # 推断

@dataclass
class MigrationRule:
    id: str
    name: str
    source_pattern: str    # 源 CUDA API 模式
    target_api: str        # 目标 NPU API
    confidence: ConfidenceLevel
    source: Source         # 来源信息
```

**YAML 规则文件**:

| 文件 | 规则范围 | 数量 |
|------|----------|------|
| `cuda_device_api.yaml` | 设备管理 | DEVICE_001~008 (8条) |
| `cuda_memory_api.yaml` | 内存管理 | MEMORY_001~006 (6条) |
| `cuda_stream_api.yaml` | 流管理 | STREAM_001~003 (3条) |
| `cuda_amp_api.yaml` | AMP 混合精度 | AMP_001~003 (3条) |
| `cuda_distributed_api.yaml` | 分布式训练 | DIST_001~005 (5条) |
| `tuning_rules.yaml` | 调优规则 | TUNE_* (7条) |

#### (4) 技能库引擎 (`core/skills/skills_engine.py`)

| 项目 | 说明 |
|------|------|
| 核心类 | `SkillsEngine` |
| 功能 | 关键词触发式技能推荐，整合 awesome-ascend-skills |
| 支持平台 | Claude Code, OpenCode, Cursor, Trae, Codex |
| 主要方法 | `search_skills()`, `match_score()` |
| 全局单例 | `get_skills_engine()` |
| 内置技能 | 20+ 个，覆盖 MindSpeed LLM/调优/开发/测试/运维 |

**技能分类（20+ 内置技能）**:

| 类别 | 技能列表 |
|------|----------|
| 运维类 | npu-smi, ascend-docker |
| 测试类 | hccl-test, ais-bench, training-mfu-calculator, profiling-analysis |
| 开发类 | torch_npu, atc-model-converter, msmodelslim, vllm-ascend, ascendc, ascend-opplugin |
| MindSpeed LLM | mindspeed-llm-pipeline, mindspeed-llm-env-setup, mindspeed-llm-data-prep, mindspeed-llm-weight-prep, mindspeed-llm-training |
| Diffusers | diffusers-ascend-env-setup, diffusers-ascend-pipeline |
| GPU 适配 | npu-adapter-reviewer, simple-vector-triton-gpu-to-npu |
| 调优类 | tuning-precision-amp, tuning-performance, tuning-distributed, tuning-convergence |

**Agent 工具集（6个，v1.3.0）**:

| 工具类 | 名称 | 功能 |
|--------|------|------|
| AnalyzeTool | `analyze_project` | 项目分析（AST+正则双检测） |
| MigrateTool | `migrate_code` | 代码迁移（预览/执行） |
| TuningTool | `tuning_analysis` | 调优分析（精度/性能/分布式） |
| KnowledgeTool | `query_knowledge_base` | 知识库规则查询 |
| SkillsTool | `query_skills` | 技能库关键词触发查询 |
| MindSpeedTool | `mindspeed_llm_help` | MindSpeed LLM 专项帮助 |

#### (5) 调优模块 (`core/tuning/`) — v1.2.0 新增

##### 精度调优 (`precision_tuner.py`)

| 项目 | 说明 |
|------|------|
| 核心类 | `PrecisionTuner` |
| 检测范围 | PyTorch AMP, Apex AMP, NPU AMP |
| 关键模式 | `torch.cuda.amp` → `torch.npu.amp` |
| 主要方法 | `detect_amp_mode()`, `analyze_file()`, `apply_amp_migration()`, `get_loss_scale_config()` |

**AMP 迁移规则**:

| 规则ID | 源 CUDA | 目标 NPU |
|--------|---------|----------|
| AMP_001 | `torch.cuda.amp.autocast` | `torch.npu.amp.autocast` |
| AMP_002 | `torch.cuda.amp.GradScaler` | `torch.npu.amp.GradScaler` |

##### 性能调优 (`performance_tuner.py`)

| 项目 | 说明 |
|------|------|
| 核心类 | `PerformanceTuner` |
| 优化等级 | O0 (无优化) / O1 (基础) / O2 (Graph+JIT) / O3 (激进) |
| 主要方法 | `analyze_file()`, `calculate_performance_score()`, `generate_profiling_guide()` |

**问题检测分级**:

| 问题类型 | 严重程度 |
|----------|----------|
| `device_sync` (设备同步) | critical |
| `batch_size = 1` | critical |
| `sync_point` (同步点) | warning |
| `non_blocking` 禁用 | warning |
| `data_type` 问题 | warning |
| `no_compile` | info |
| `empty_cache` | info |

##### 分布式调优 (`distributed_tuner.py`)

| 项目 | 说明 |
|------|------|
| 核心类 | `DistributedTuner` |
| 核心迁移 | NCCL → HCCL |
| 主要方法 | `detect_distributed()`, `detect_backend()`, `analyze_file()`, `apply_migration()`, `generate_launch_script()`, `generate_hccl_config()` |

**分布式 API 映射**:

| 规则ID | 源 CUDA | 目标 NPU | 置信度 |
|--------|---------|----------|--------|
| DIST_001 | `backend='nccl'` | `backend='hccl'` | HIGH |
| DIST_002 | `torch.cuda.nccl` | `torch.npu.hccl` | HIGH |
| DIST_003 | `DistributedDataParallel` | `torch_npu.distributed.ParallelReduceDDP` | MEDIUM |
| DIST_004 | `torch.distributed.all_reduce` | 兼容 (HCCL 底层) | HIGH |
| DIST_005 | `torch.distributed.all_gather` | 兼容 (HCCL 底层) | HIGH |

##### 调优编排器 (`tuning_agent.py`)

| 项目 | 说明 |
|------|------|
| 核心类 | `TuningAgent` |
| 主要方法 | `analyze_project()`, `_calculate_overall_score()`, `_identify_quick_wins()`, `get_skill_suggestions()`, `generate_tuning_report_markdown()` |
| 输出 | `TuningReport` |

**评分体系**:
- 整体评分: 0-100
- 分类评分: Precision Score / Performance Score / Distributed Score
- Quick Wins: 自动识别易实现、高收益的优化项

---

## 三、API 迁移规则汇总

### 3.1 设备管理 API

| 规则ID | CUDA | NPU | 置信度 |
|--------|------|-----|--------|
| DEVICE_001 | `torch.cuda.is_available()` | `torch.npu.is_available()` | HIGH |
| DEVICE_002 | `torch.cuda.device_count()` | `torch.npu.device_count()` | HIGH |
| DEVICE_003 | `torch.cuda.current_device()` | `torch.npu.current_device()` | HIGH |
| DEVICE_004 | `torch.cuda.set_device()` | `torch.npu.set_device()` | HIGH |
| DEVICE_005 | `.cuda()` 方法 | `.npu()` 方法 | HIGH |
| DEVICE_006 | `to('cuda')` | `to('npu')` | HIGH |
| DEVICE_007 | `torch.cuda.get_device_name()` | `torch.npu.get_device_name()` | HIGH |
| DEVICE_008 | `torch.cuda.get_device_properties()` | `torch.npu.get_device_properties()` | HIGH |

### 3.2 内存管理 API

| 规则ID | CUDA | NPU | 置信度 |
|--------|------|-----|--------|
| MEMORY_001 | `torch.cuda.empty_cache()` | `torch.npu.synchronize(); torch.npu.empty_cache()` | HIGH |
| MEMORY_002 | `torch.cuda.memory_allocated()` | `torch.npu.memory_allocated()` | HIGH |
| MEMORY_003 | `torch.cuda.memory_reserved()` | `torch.npu.memory_reserved()` | HIGH |
| MEMORY_004 | `torch.cuda.FloatTensor` | `torch.npu.FloatTensor` | HIGH |
| MEMORY_005 | `torch.cuda.HalfTensor` | `torch.npu.HalfTensor` | HIGH |
| MEMORY_006 | `torch.cuda.IntTensor` | `torch.npu.IntTensor` | HIGH |

### 3.3 流管理 API

| 规则ID | CUDA | NPU | 置信度 |
|--------|------|-----|--------|
| STREAM_001 | `torch.cuda.Stream` | `torch.npu.Stream` | MEDIUM |
| STREAM_002 | `torch.cuda.stream()` | `torch.npu.stream()` | MEDIUM |
| STREAM_003 | `torch.cuda.synchronize()` | `torch.npu.synchronize()` | HIGH |

---

## 四、部署与应用指导

### 4.1 环境要求

| 组件 | 版本要求 |
|------|----------|
| Python | >= 3.8 |
| streamlit | >= 1.28.0 |
| pyyaml | >= 6.0 |
| astor | >= 0.8.1 |

### 4.2 依赖清单 (`requirements.txt`)

```
streamlit>=1.28.0
streamlit-extras>=0.3.0
pyyaml>=6.0
python-dateutil>=2.8.0
astor>=0.8.1
requests>=2.31.0
pytest>=7.4.0
st-pages>=0.4.0
```

### 4.3 安装步骤

```bash
# 进入项目目录
cd E:\work\Agents\ascend_pytorch_migration_assistant

# 安装依赖
pip install -r requirements.txt

# (可选) 使用虚拟环境
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 4.4 启动方式

#### 方式一: Web UI (推荐)

```bash
# 直接启动（入口文件为 0_home.py，侧边栏显示"主页"）
streamlit run 0_home.py

# 或使用虚拟环境
.venv\Scripts\python.exe -m streamlit run 0_home.py
```
访问 http://localhost:8501

#### 方式二: 快速启动脚本

```bash
python run.py
```

#### 方式三: CLI 命令行

```bash
# 搜索技能
python cli.py search "NPU训练"

# 列出所有技能
python cli.py list

# 查看技能详情
python cli.py info torch_npu

# 关键词触发技能推荐
python cli.py trigger "NPU设备查询"
```

#### 方式四: 技能触发演示

```bash
python demo_skills_trigger.py
```

### 4.5 典型工作流程

```
┌──────────────────────────────────────────────────────────────────┐
│                                                                  │
│  1. [首页] 输入待迁移项目路径                                      │
│                         ↓                                        │
│  2. 点击"开始分析" → AST + 正则双检测 CUDA API 使用情况            │
│                         ↓                                        │
│  3. [Analysis 页面] 查看 API 统计、复杂度评估、迁移工作量估算       │
│                         ↓                                        │
│  4. [Migration 页面] 预览变更 → 确认后执行迁移                     │
│                         ↓                                        │
│  5. 生成 Migration Report (Markdown 格式)                         │
│                         ↓                                        │
│  6. [Tuning 页面] 精度/性能/分布式调优 → 生成调优报告               │
│                         ↓                                        │
│  7. [Skills 页面] 获取相关技能推荐 (环境配置、测试、部署等)         │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

### 4.6 测试验证

```bash
# 进入测试样本目录
cd test_samples

# 查看测试样本代码
cat sample_cuda_training.py

# 测试分析功能 (可参考 test_samples/README.md)
```

---

## 五、调优模块使用指南

### 5.1 调优评分体系

| 评分项 | 范围 | 说明 |
|--------|------|------|
| Overall Score | 0-100 | 整体调优评分 |
| Precision Score | 0-100 | 精度调优评分 |
| Performance Score | 0-100 | 性能调优评分 |
| Distributed Score | 0-100 | 分布式调优评分 |

### 5.2 Quick Wins (快速收益)

系统自动识别以下易实现、高收益的优化项:

| 优化项 | 说明 | 预期收益 |
|--------|------|----------|
| AMP 混合精度 | 启用 FP16/BF16 混合精度 | 2-3x 性能提升 |
| torch.compile | JIT 编译优化 | 1.2-1.5x 性能提升 |
| non_blocking | 异步数据传输 | 隐藏数据传输开销 |
| 批量大小调整 | 优化 batch_size | 提升 GPU/NPU 利用率 |
| NPU Graph | 图编译优化 | 减少调度开销 |

### 5.3 调优报告输出

生成 Markdown 格式报告，包含:

```markdown
# 调优报告

## 整体评分: XX/100

## 分类评分
- 精度调优: XX/100
- 性能调优: XX/100
- 分布式调优: XX/100

## 问题列表
### 严重 (Critical)
- device_sync: xxx
- batch_size = 1: xxx

### 警告 (Warning)
- sync_point: xxx
- non_blocking disabled: xxx

## Quick Wins
1. [高] 启用 AMP 混合精度
2. [高] 开启 torch.compile

## 优化建议
- 代码模板
- 配置建议
```

---

## 六、文档同步机制

### 6.1 AscendDocsFetcher

| 方法 | 说明 |
|------|------|
| `fetch_with_etag()` | HTTP ETag 缓存支持，避免重复下载 |
| `compute_content_hash()` | SHA256 内容哈希检测变更 |
| `check_for_updates()` | 检查文档是否有更新 |

### 6.2 DocsUpdateScheduler

| 配置项 | 值 |
|--------|---|
| 更新间隔 | 每 3 天 |
| `should_update()` | 检查是否到达更新时间 |
| `run_update()` | 执行更新并生成 Changelog |

### 6.3 手动更新

```python
from docs_updater.fetcher import manual_update

manual_update()
```

---

## 七、关键数据类汇总

| 模块 | 数据类 | 用途 |
|------|--------|------|
| `analyzer` | `APICall` | 代码中检测到的 API 调用 |
| `analyzer` | `FileAnalysisResult` | 单文件分析结果 |
| `analyzer` | `ProjectAnalysisResult` | 项目级分析结果 |
| `migration` | `MigrationChange` | 单条迁移变更 |
| `migration` | `FileMigrationResult` | 单文件迁移结果 |
| `migration` | `ProjectMigrationResult` | 项目级迁移结果 |
| `skills` | `Skill` | 技能定义 |
| `skills` | `SkillMatch` | 技能匹配结果 (含评分) |
| `tuning` | `TuningReport` | 完整调优报告 |
| `tuning` | `TuningSuggestion` | 单条调优建议 |
| `knowledge_base` | `MigrationRule` | 迁移规则定义 |
| `knowledge_base` | `WarningItem` | 警告项 (含检查说明) |
| `knowledge_base` | `UnknownAPIItem` | 未知 API (含建议) |

---

## 八、参考链接

### 官方文档
- Ascend Extension for PyTorch 7.3.0
- 昇腾官方文档

### 相关项目
- awesome-ascend-skills (技能库来源)

---

*文档由 Claude Code 自动生成*
