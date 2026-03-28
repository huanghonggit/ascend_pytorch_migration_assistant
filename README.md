# 昇腾 PyTorch 迁移助手

> 基于昇腾官方文档（Ascend Extension for PyTorch 7.3.0）的 PyTorch CUDA 到 Ascend NPU 代码迁移工具，支持迁移调优全流程。
>
> **当前版本: 1.3.0** | 更新日期: 2026-03-27

---

## 目录

- [核心原则](#核心原则)
- [功能特性](#功能特性)
- [快速开始](#快速开始)
- [解决方案详细设计](#解决方案详细设计)
- [LLM Agent 架构](#llm-agent-架构)
- [部署指南](#部署指南)
- [应用指导](#应用指导)
- [API 迁移规则参考](#api-迁移规则参考)
- [技能库参考](#技能库参考)
- [常见问题](#常见问题)

---

## 核心原则

**准确性优先**：宁可不确定也不输出错误信息
- 每条迁移规则都有明确的官方来源标注
- 不确定的 API 标记为需人工审查，绝不自动猜测
- 所有规则可追溯到昇腾官方文档

---

## 功能特性

### AI Agent（v1.3.0 新增技能中心）

- **自然语言交互**：用中文描述需求，Agent 自动执行分析/迁移/调优
- **智能推理**：对未知 API 用 LLM 推理迁移方案
- **RAG 增强**：昇腾官方文档向量化，检索增强生成
- **多轮对话**：支持追问，自动记忆上下文
- **技能中心（v1.3.0）**：首页集成 5 大类别、16 个可点击技能卡片，涵盖 MindSpeed LLM / 调优 / 开发 / 测试 / 运维，可直接发起 Agent 查询

### 基础迁移

- **项目分析**：自动检测 PyTorch 代码中的 CUDA API 使用（AST + 正则双重检测）
- **智能迁移**：基于官方规则的安全代码迁移，支持预览差异模式
- **知识库**：查看所有迁移规则及置信度说明，支持搜索筛选
- **技能库**：集成 awesome-ascend-skills 关键词触发功能，支持搜索/分类/添加
- **不确定性处理**：未知 API 明确标记，不自动迁移
- **迁移报告**：生成完整的迁移报告和验证清单，支持 Markdown 下载

### 迁移调优

- **精度调优**：AMP 混合精度迁移（torch.cuda.amp → torch.npu.amp）、Loss Scale 配置、精度验证
- **性能调优**：torch.compile JIT 编译、NPU Graph 模式、内存优化建议
- **分布式调优**：NCCL → HCCL 后端迁移、多卡训练配置、HCCL 启动脚本生成
- **调优评分**：自动评估项目调优状态，识别快速见效优化

---

## 快速开始

### Demo 视频

[点击观看 Demo 演示](docs/demo.mp4)

### 环境要求

| 组件 | 版本要求 |
|------|----------|
| Python | >= 3.10 |
| 昇腾 NPU 运行环境 | 可选（仅运行验证需要） |
| MiniMax API Key | 用于 Agent 交互（必选） |

### 安装步骤

```bash
# 1. 克隆项目
git clone <repository_url>
cd ascend_pytorch_migration_assistant

# 2. 创建虚拟环境（推荐）
python -m venv .venv

# 3. 激活虚拟环境
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

# 4. 安装依赖
pip install -r requirements.txt
```

### 配置 LLM API

LLM Agent 支持多种 Provider，配置优先级：**环境变量 > 代码默认值**。

#### 方式一：环境变量（推荐）

```bash
# MiniMax API（默认）
set ANTHROPIC_AUTH_TOKEN=your_api_key_here
set ANTHROPIC_BASE_URL=https://api.minimaxi.com/anthropic
set ANTHROPIC_MODEL=MiniMax-M2.7

# 或使用 OpenAI 兼容
set OPENAI_API_KEY=your_api_key_here
set OPENAI_BASE_URL=https://api.openai.com/v1
```

#### 方式二：配置文件

编辑 `config/llm_config.py`：

```python
LLM_CONFIG = {
    "base_url": "https://api.minimaxi.com/anthropic/v1",
    "api_key": "your_api_key_here",
    "model": "MiniMax-M2.7",
    "max_tokens": 4096,
    "temperature": 0.7,
    "timeout": 120,
}
```

#### 支持的 LLM Provider

| Provider | Base URL | 模型 |
|----------|----------|-----|
| MiniMax M2.7（默认） | `https://api.minimaxi.com/anthropic` | MiniMax-M2.7 |
| Ollama（本地） | `http://localhost:11434` | qwen2.5-coder:14b 等 |
| OpenAI 兼容 | `https://api.openai.com/v1` | GPT-4 等 |

### 启动应用

```bash
# 方式一：快速启动脚本（推荐）
python run.py

# 方式二：直接运行
streamlit run 0_home.py --browser.gatherUsageStats false

# 方式三：指定端口
streamlit run 0_home.py --server.port 8501 --browser.gatherUsageStats false
```

访问 `http://localhost:8501`，浏览器打开应用。

### 页面结构说明

启动后侧边栏包含以下页面（按顺序）：

| 页面 | 文件名 | 说明 |
|------|--------|------|
| 主页 | `0_home.py` | Agent 首页，含技能中心（5大类16个可点击卡片）和对话窗口 |
| 快速开始 | `1_快速开始.py` | 项目介绍、快速入口 |
| 项目分析 | `2_项目分析.py` | AST+正则双检测 CUDA API |
| 代码迁移 | `3_代码迁移.py` | 预览并执行代码迁移 |
| 知识库 | `4_知识库.py` | 浏览/搜索迁移规则 |
| 迁移报告 | `5_迁移报告.py` | 迁移结果总览与报告下载 |
| 设置 | `6_设置.py` | API 配置、知识库管理 |
| 技能库 | `7_技能库.py` | 搜索/浏览/添加昇腾技能 |
| 迁移调优 | `8_迁移调优.py` | 精度/性能/分布式三维调优 |
| 使用指南 | `9_使用指南.py` | 工具使用说明 |

### 使用流程

1. **主页（首页）**：点击「初始化 Agent」，通过技能卡片或自然语言交互
2. **分析页面**：查看 CUDA API 使用统计、文件详情、可信度分布
3. **迁移页面**：预览代码变更，选择文件执行迁移
4. **知识库页面**：浏览所有迁移规则，支持按分类/可信度筛选
5. **调优页面**：精度/性能/分布式三维调优，获取评分和建议
6. **报告页面**：查看迁移摘要，下载 Markdown 报告
7. **技能库页面**：搜索和浏览昇腾开发技能，支持关键词触发
8. **使用指南页面**：查看工具使用说明和工作流程

---

## 解决方案详细设计

### 系统架构

```
┌──────────────────────────────────────────────────────────────────┐
│                        Streamlit Web UI                           │
│  ┌─────┐  ┌─────────┐  ┌──────────┐  ┌─────────┐  ┌─────────┐  │
│  │主页 │  │项目分析│  │代码迁移 │  │知识库  │  │迁移报告│  │
│  │0_   │  │        │  │         │  │        │  │         │  │
│  │主页 │  └────┬────┘  └────┬─────┘  └────┬────┘  └────┬────┘  │
│  │    │       │           │             │            │         │
│  │技能│  ┌────┴────────────┴─────────────┴────────────┴─────┐   │
│  │中心│  │          OrchestrationAgent (LLM Agent)          │   │
│  │    │  │  ┌────────────────────────────────────────────┐ │   │
│  │对话│  │  │  LLM Provider (MiniMax / Ollama / OpenAI)   │ │   │
│  │窗口│  │  └────────────────────────────────────────────┘ │   │
│  └────┘  │  ┌────────────────────────────────────────────┐ │   │
│          │  │  Tools Registry (6 Tools)                  │ │   │
│          │  │  Analyze / Migrate / Tuning / Knowledge /   │ │   │
│          │  │  Skills / MindSpeed                        │ │   │
│          │  └────────────────────────────────────────────┘ │   │
│          │  ┌────────────────────────────────────────────┐ │   │
│          │  │  ReAct Loop (Reason + Act)                  │ │   │
│          │  └────────────────────────────────────────────┘ │   │
│          └──────────────────────────┬───────────────────────┘   │
│                                     │                             │
│  ┌─────────────────────────────────┼───────────────────────┐   │
│  │                                 │                        │   │
│ ┌▼─────┐    ┌──────▼──────┐    ┌───▼───────┐              │
│ │Analyzer│    │  Migration  │    │   Tuning  │              │
│ │AST+RE │    │   Engine   │    │   Agent   │              │
│ └───────┘    └─────────────┘    └───────────┘              │
│                                    │                        │
│            ┌──────────────────────┼──────────────────┐    │
│            │                      │                   │    │
│      ┌─────▼─────┐    ┌────────▼────┐    ┌────────▼─────┐  │
│      │ Knowledge  │    │   Rules    │    │   Skills     │  │
│      │   Base    │    │   (YAML)   │    │   Engine     │  │
│      └───────────┘    └────────────┘    └──────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

### 核心模块

#### 1. 代码分析器 (`core/analyzer/python_analyzer.py`)

**PyTorchAnalyzer** 类采用 AST + 正则双重检测：

- **AST 检测**：通过 Python 抽象语法树分析函数调用，如 `torch.cuda.is_available()`
- **正则检测**：补充 AST 无法覆盖的字符串模式，如 `.cuda()` 方法调用、`'cuda'` 设备字面量
- **第三方依赖检测**：识别 `deepspeed`、`accelerate`、`xformers`、`apex` 等库的 CUDA 使用

```python
from core.analyzer.python_analyzer import PyTorchAnalyzer

analyzer = PyTorchAnalyzer()
result = analyzer.analyze_project("/path/to/project")
print(f"检测到 {len(result.cuda_api_calls)} 个 CUDA API 调用")
```

#### 2. 迁移引擎 (`core/migration/migration_engine.py`)

**MigrationEngine** 负责代码转换：

- **dry_run 模式**：预览变更，不写入文件
- **变更记录**：精确到行号的原始代码与迁移后代码对照
- **HCCL 处理**：自动补充 `torch.npu.synchronize()` 避免集合通信死锁

```python
from core.migration.migration_engine import MigrationEngine

engine = MigrationEngine()
result = engine.migrate_file(
    file_path="train.py",
    rules=knowledge_base,
    dry_run=True  # True=预览, False=直接迁移
)
```

#### 3. 调优 Agent (`core/tuning/`)

三维调优体系：

| 维度 | 负责人 | 优化内容 |
|------|--------|----------|
| 精度 | PrecisionTuner | AMP 迁移、Loss Scale、精度验证 |
| 性能 | PerformanceTuner | JIT 编译、NPU Graph、内存优化 |
| 分布式 | DistributedTuner | HCCL 迁移、多卡配置、通信优化 |

评分算法：`score = w1*precision + w2*performance + w3*distributed`

#### 4. LLM Agent (`core/agent/llm_agent.py`)

**OrchestrationAgent** 是核心调度器，集成规则引擎 + LLM + RAG：

- **ReAct 循环**：LLM 决定是否调用工具 → 执行工具 → 结果反馈 → 重复
- **最大历史**：40 轮对话
- **6 个工具注册**：AnalyzeTool / MigrateTool / TuningTool / KnowledgeTool / SkillsTool / MindSpeedTool

```python
from core.agent import get_agent

agent = get_agent()
response = agent.chat("如何用 MindSpeed 进行 LLM 微调？")
```

### 技能中心（v1.3.0 新增）

位于首页（主页）的技能中心包含 **5 大类别、16 个可点击技能卡片**：

| 类别 | 卡片数 | 说明 |
|------|--------|------|
| 🚀 MindSpeed LLM 系列 | 5 | MindSpeed-LLM 全流程：概览/环境搭建/数据预处理/权重转换/训练启动 |
| 🎯 迁移调优系列 | 4 | AMP混合精度/性能调优/分布式调优/收敛性调优 |
| 🔧 开发工具系列 | 3 | PyTorch迁移/ATC模型转换/vLLM推理引擎 |
| 🧪 测试验证系列 | 3 | HCCL通信测试/ais-bench评估/MFU算力计算 |
| 🛠️ 运维支持系列 | 2 | NPU设备管理/Docker容器配置 |

每个卡片支持：
- **🚀 发起**：直接发送预设查询给 Agent
- **💬 修改后发送**：展开文本框编辑查询内容后再发送

### 知识库设计

#### 规则结构 (`knowledge_base/`)

```yaml
# 示例规则 (cuda_device_api.yaml)
- id: DEVICE_001
  name: torch.cuda.is_available() 迁移
  source_pattern: torch\.cuda\.is_available\(\)
  target_api: torch.npu.is_available()
  confidence: HIGH  # HIGH/MEDIUM/LOW/UNKNOWN
  source: OFFICIAL_DOCS
  note: 完全兼容，直接替换
```

#### 置信度等级

| 等级 | 行为 |
|------|------|
| HIGH | 自动应用，官方验证完全兼容 |
| MEDIUM | 应用并显示警告，可能存在行为差异 |
| LOW | 仅显示建议，需人工审查确认 |
| UNKNOWN | 无法确定，显示"请人工确认" |

---

## LLM Agent 架构

### 组件关系

```
OrchestrationAgent
├── LLM Provider (MiniMax/Ollama/OpenAI)
│   ├── chat() - 基本对话
│   ├── chat_with_tools() - 工具调用
│   └── embeddings() - 向量化
│
├── Tools Registry (6 Tools)
│   ├── AnalyzeTool.analyze_project()
│   ├── MigrateTool.migrate_code()
│   ├── TuningTool.tuning_analysis()
│   ├── KnowledgeTool.query_knowledge_base()
│   ├── SkillsTool.query_skills()           ← v1.3.0
│   └── MindSpeedTool.mindspeed_llm_help()  ← v1.3.0
│
├── RAG Retriever
│   ├── DocRetriever - 文档检索
│   ├── VectorStore - 向量存储 (FAISS)
│   └── DocumentChunker - 文档分块
│
└── Conversation History (max 40 turns)
```

### 工具 Schema

| 工具名称 | 功能 | 关键参数 |
|---------|------|---------|
| `analyze_project` | 分析 PyTorch 项目的 CUDA API | `project_path` |
| `migrate_code` | 执行代码迁移 | `file_path`, `dry_run` |
| `tuning_analysis` | 迁移调优分析 | `project_path`, `category` |
| `query_knowledge_base` | 查询迁移规则 | `query`, `category`, `confidence` |
| `query_skills` | 查询昇腾技能 | `query`, `category` |
| `mindspeed_llm_help` | MindSpeed LLM 专项帮助 | `action`, `specific_topic` |

### ReAct 执行流程

```
1. User Message → LLM
2. LLM 判断：需要调用工具？
   ├─ 否 → 返回文本回答
   └─ 是 → 返回 tool_use
3. 执行工具 → 获取结果
4. 结果 → LLM（JSON 序列化）
5. 重复 2-4 直到结束（最多 10 轮迭代）
```

---

## 部署指南

### 本地开发部署

```bash
# 1. 克隆代码
git clone <repo_url>
cd ascend_pytorch_migration_assistant

# 2. 创建并激活虚拟环境
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/macOS

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置环境变量（MiniMax API）
set ANTHROPIC_AUTH_TOKEN=your_key

# 5. 启动（入口文件为 0_home.py）
python run.py
# 或
streamlit run 0_home.py --browser.gatherUsageStats false
```

### 服务器部署

#### 使用 nohup 后台运行

```bash
# 启动服务
nohup .venv/bin/python -m streamlit run 0_home.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.headless true \
  --browser.gatherUsageStats false \
  > app.log 2>&1 &

# 查看进程
ps aux | grep streamlit

# 查看日志
tail -f app.log
```

#### 使用 systemd 服务

```ini
# /etc/systemd/system/ascend-migration.service
[Unit]
Description=Ascend PyTorch Migration Assistant
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/ascend_pytorch_migration_assistant
ExecStart=/path/to/.venv/bin/python -m streamlit run 0_home.py --server.port 8501 --server.address 0.0.0.0
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable ascend-migration
sudo systemctl start ascend-migration
```

### Docker 部署

```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt .

COPY . .

ENV ANTHROPIC_AUTH_TOKEN=your_token
ENV ANTHROPIC_BASE_URL=https://api.minimaxi.com/anthropic

EXPOSE 8501

CMD ["python", "-m", "streamlit", "run", "0_home.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
```

```bash
# 构建镜像
docker build -t ascend-migration-assistant .

# 运行容器
docker run -d -p 8501:8501 \
  -e ANTHROPIC_AUTH_TOKEN=your_token \
  ascend-migration-assistant
```

---

## 应用指导

### 场景一：通过技能中心使用（推荐）

1. 打开「主页」，滚动到「技能中心」
2. 选择对应类别（MindSpeed LLM / 调优 / 开发 / 测试 / 运维）
3. 点击卡片下方的「🚀 发起」按钮
4. Agent 自动加载预设查询并回复
5. 可展开「💬 修改后发送」编辑查询内容

### 场景二：单个文件快速迁移

1. 打开「分析」页面
2. 输入文件路径
3. 查看检测到的 CUDA API
4. 打开「迁移」页面，预览变更
5. 确认无误后执行迁移

### 场景三：整项目批量迁移

1. 打开「分析」页面，输入项目根目录
2. 查看分析报告，了解整体工作量
3. 在「迁移」页面选择 dry_run 模式预览
4. 确认后批量执行迁移
5. 在「报告」页面下载迁移清单

### 场景四：调优评估

1. 迁移完成后，进入「迁移调优」页面
2. 输入项目路径
3. 查看三维评分（精度/性能/分布式）
4. 根据建议进行针对性优化

### 场景五：知识库查询

1. 进入「知识库」页面
2. 搜索特定 API，如 "empty_cache"
3. 查看迁移规则、置信度、官方来源
4. 如有疑问，联系人工审查

---

## API 迁移规则参考

### 设备管理 (DEVICE_001~008)

| 规则ID | CUDA API | NPU API | 置信度 |
|--------|----------|---------|--------|
| DEVICE_001 | `torch.cuda.is_available()` | `torch.npu.is_available()` | HIGH |
| DEVICE_002 | `torch.cuda.device_count()` | `torch.npu.device_count()` | HIGH |
| DEVICE_003 | `torch.cuda.current_device()` | `torch.npu.current_device()` | HIGH |
| DEVICE_004 | `torch.cuda.set_device(n)` | `torch.npu.set_device(n)` | HIGH |
| DEVICE_005 | `.cuda()` 方法 | `.npu()` 方法 | HIGH |
| DEVICE_006 | `to('cuda')` | `to('npu')` | HIGH |
| DEVICE_007 | `torch.cuda.get_device_name()` | `torch.npu.get_device_name()` | HIGH |
| DEVICE_008 | `torch.cuda.get_device_properties()` | `torch.npu.get_device_properties()` | HIGH |

### 内存管理 (MEMORY_001~006)

| 规则ID | CUDA API | NPU API | 置信度 |
|--------|----------|---------|--------|
| MEMORY_001 | `torch.cuda.empty_cache()` | `torch.npu.synchronize(); torch.npu.empty_cache()` | HIGH |
| MEMORY_002 | `torch.cuda.memory_allocated()` | `torch.npu.memory_allocated()` | HIGH |
| MEMORY_003 | `torch.cuda.memory_reserved()` | `torch.npu.memory_reserved()` | HIGH |
| MEMORY_004 | `torch.cuda.FloatTensor` | `torch.npu.FloatTensor` | HIGH |
| MEMORY_005 | `torch.cuda.HalfTensor` | `torch.npu.HalfTensor` | HIGH |
| MEMORY_006 | `torch.cuda.IntTensor` | `torch.npu.IntTensor` | HIGH |

### AMP 混合精度 (AMP_001~003)

| 规则ID | CUDA API | NPU API | 置信度 |
|--------|----------|---------|--------|
| AMP_001 | `torch.cuda.amp.autocast` | `torch.npu.amp.autocast` | HIGH |
| AMP_002 | `torch.cuda.amp.GradScaler` | `torch.npu.amp.GradScaler` | HIGH |
| AMP_003 | Apex AMP | 需重写为 NPU 原生 AMP | LOW |

### 分布式训练 (DIST_001~005)

| 规则ID | CUDA 配置 | NPU 配置 | 置信度 |
|--------|----------|----------|--------|
| DIST_001 | `backend='nccl'` | `backend='hccl'` | HIGH |
| DIST_002 | `torch.cuda.nccl` | `torch.npu.hccl` | HIGH |
| DIST_003 | `DistributedDataParallel` | `torch_npu.distributed.ParallelReduceDDP` | MEDIUM |
| DIST_004 | `torch.distributed.all_reduce` | 兼容（HCCL 底层） | HIGH |
| DIST_005 | `torch.distributed.all_gather` | 兼容（HCCL 底层） | HIGH |

---

## 技能库参考

基于 [awesome-ascend-skills](https://github.com/ascend-ai-coding/awesome-ascend-skills)，共 20+ 内置技能。

### MindSpeed LLM 系列

| 技能ID | 用途 | 关键词 |
|--------|------|--------|
| `mindspeed-llm-pipeline` | MindSpeed-LLM 端到端流水线 | mindspeed, LLM, 全流程 |
| `mindspeed-llm-env-setup` | 环境搭建（CANN/torch_npu/MindSpeed） | mindspeed, 环境, CANN |
| `mindspeed-llm-data-prep` | 数据预处理（Alpaca/ShareGPT） | mindspeed, 数据, 分词 |
| `mindspeed-llm-weight-prep` | 权重转换（HF↔Megatron/LoRA） | mindspeed, 权重, LoRA |
| `mindspeed-llm-training` | 训练启动（SFT/LoRA/QLoRA） | mindspeed, SFT, LoRA |

### 开发技能

| 技能ID | 用途 |
|--------|------|
| `torch_npu` | PyTorch 昇腾扩展环境配置 |
| `atc-model-converter` | ATC 模型转换（ONNX→.om） |
| `msmodelslim` | 模型量化（W4A8/W8A8） |
| `vllm-ascend` | vLLM 推理引擎 |
| `ascendc` | AscendC 算子开发 |
| `ascend-opplugin` | op-plugin 自定义算子接入 |

### 运维技能

| 技能ID | 用途 |
|--------|------|
| `npu-smi` | NPU 设备状态查询/温度监控/固件升级 |
| `ascend-docker` | Docker 容器 NPU 设备映射配置 |

### 测试技能

| 技能ID | 用途 |
|--------|------|
| `hccl-test` | HCCL 集合通信性能测试 |
| `ais-bench` | AI 模型精度评估（MMLU/GSM8K） |
| `training-mfu-calculator` | MFU 算力利用率计算 |
| `profiling-analysis` | Profiling 性能瓶颈分析 |

### 调优技能

| 技能ID | 用途 |
|--------|------|
| `tuning-precision-amp` | AMP 混合精度调优 |
| `tuning-performance` | 性能 profiling 分析 |
| `tuning-distributed` | 分布式通信优化 |
| `tuning-convergence` | 收敛性验证 |

---

## 常见问题

### Q: 迁移后代码报错怎么办？

1. 检查「知识库」页面，确认 API 置信度是否为 HIGH
2. MEDIUM/LOW 规则的 API 需要人工审查
3. UNKNOWN 规则请参考官方文档或联系技术支持

### Q: 如何添加自定义迁移规则？

编辑 `knowledge_base/api_rules/` 下的 YAML 文件：

```yaml
- id: CUSTOM_001
  name: 自定义规则
  source_pattern: torch\.custom\.api\(\)
  target_api: torch.npu.custom.api()
  confidence: LOW  # 首次使用建议设 LOW
  source: COMMUNITY
  note: 需测试验证
```

### Q: Agent 回复不符合预期？

1. 检查 LLM API 是否可用：
   ```bash
   python -c "from core.agent import get_agent; print(get_agent().is_llm_available())"
   ```
2. 尝试在「设置」页面切换 Provider
3. 查看日志确认具体错误信息

### Q: 知识库如何更新？

运行文档更新器：

```bash
python -m docs_updater.fetcher
```

或在「设置」页面点击「更新知识库」。

---

## 参考文档

- [昇腾 PyTorch 适配文档](https://www.hiascend.com/developer/software/ai-frameworks/pytorch)
- [Ascend Extension for PyTorch 7.3.0](https://www.hiascend.com/document/detail/zh/Pytorch/730/productoverview/docs/zh/overview/product_overview.html)
- [PyTorch 训练模型迁移调优指南](https://www.hiascend.com/document/detail/zh/Pytorch/730/ptmoddevg/trainingmigrguide/PT_LMTMOG_0002.html)
- [awesome-ascend-skills](https://github.com/ascend-ai-coding/awesome-ascend-skills)

---

## 免责声明

本工具基于昇腾官方文档开发，迁移结果仅供参考。建议在生产使用前进行充分测试。
