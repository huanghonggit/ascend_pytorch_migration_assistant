# -*- coding: utf-8 -*-
"""
Ascend PyTorch Migration Assistant - Agent Homepage
基于 LLM Agent 的智能迁移助手主页面
所有接口通过 Agent 统一调度
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
_project_root = Path(__file__).parent.resolve()
sys.path.insert(0, str(_project_root))

from core.agent import Agent, get_agent
from core.agent.tools.skills_tool import SkillsTool, MindSpeedTool

st.set_page_config(
    page_title="昇腾 PyTorch 迁移助手",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Global CSS
st.markdown("""
<style>
    .gradient-title {
        font-size: 4rem;
        font-weight: 950;
        text-align: center;
        background: linear-gradient(135deg, #1565C0 0%, #0D47A1 30%, #00838F 60%, #1565C0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: 12px;
        padding: 1.5rem 0 0.8rem 0;
        line-height: 1.05;
    }
    .section-header {
        font-size: 2rem;
        font-weight: 800;
        color: #1565C0;
        margin: 1.5rem 0 1rem 0;
        padding-left: 0.75rem;
        border-left: 5px solid #1565C0;
        letter-spacing: 1px;
    }
    .agent-status {
        background: #f0f8ff;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #1E88E5;
    }
    .message-user {
        background: #e3f2fd;
        padding: 10px 15px;
        border-radius: 15px 15px 0 15px;
        margin: 5px 0;
    }
    .message-assistant {
        background: #f5f5f5;
        padding: 10px 15px;
        border-radius: 15px 15px 15px 0;
        margin: 5px 0;
    }
    .thinking-box {
        background: #fff3e0;
        border: 1px solid #ffcc80;
        border-radius: 8px;
        padding: 10px;
        margin: 10px 0;
        font-size: 0.9rem;
    }
    /* 隐藏默认Streamlit菜单和footer */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* ===== 技能卡片样式 ===== */
    .skill-category-title {
        font-size: 1.1rem;
        font-weight: 700;
        margin: 0.5rem 0 0.3rem 0;
        padding-left: 0.5rem;
        border-left: 3px solid #1E88E5;
    }
    .skill-card {
        background: #fafafa;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.5rem;
        cursor: pointer;
        transition: all 0.2s;
    }
    .skill-card:hover {
        background: #e8f4ff;
        border-color: #1E88E5;
        box-shadow: 0 2px 8px rgba(30,136,229,0.15);
    }
    .skill-name {
        font-weight: 700;
        font-size: 0.95rem;
        color: #1565C0;
        margin-bottom: 0.2rem;
    }
    .skill-desc {
        font-size: 0.82rem;
        color: #666;
        line-height: 1.4;
    }
    .skill-tags {
        margin-top: 0.3rem;
    }
    .skill-tag {
        display: inline-block;
        background: #e3f2fd;
        color: #1565C0;
        font-size: 0.7rem;
        padding: 1px 6px;
        border-radius: 8px;
        margin: 1px 2px;
    }
    .mindspeed-card {
        background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
        border: 1px solid #ffcc80;
    }
    .mindspeed-card:hover {
        background: linear-gradient(135deg, #ffe0b2 0%, #ffcc80 100%);
        border-color: #e65100;
    }
    .mindspeed-card .skill-name { color: #e65100; }
    .tuning-card {
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
        border: 1px solid #a5d6a7;
    }
    .tuning-card:hover {
        background: linear-gradient(135deg, #c8e6c9 0%, #a5d6a7 100%);
        border-color: #2e7d32;
    }
    .tuning-card .skill-name { color: #2e7d32; }
    .dev-card {
        background: linear-gradient(135deg, #f3e5f5 0%, #e1bee7 100%);
        border: 1px solid #ce93d8;
    }
    .dev-card:hover {
        background: linear-gradient(135deg, #e1bee7 0%, #ce93d8 100%);
        border-color: #7b1fa2;
    }
    .dev-card .skill-name { color: #7b1fa2; }
    .ops-card {
        background: linear-gradient(135deg, #e0f7fa 0%, #b2ebf2 100%);
        border: 1px solid #80deea;
    }
    .ops-card:hover {
        background: linear-gradient(135deg, #b2ebf2 0%, #80deea 100%);
        border-color: #00838f;
    }
    .ops-card .skill-name { color: #00838f; }
    .test-card {
        background: linear-gradient(135deg, #fff8e1 0%, #ffecb3 100%);
        border: 1px solid #ffd54f;
    }
    .test-card:hover {
        background: linear-gradient(135deg, #ffecb3 0%, #ffd54f 100%);
        border-color: #f9a825;
    }
    .test-card .skill-name { color: #f57f17; }
</style>
""", unsafe_allow_html=True)

# Page header - 居中醒目标题
st.html('''
<p style="
    font-size: 4rem;
    font-weight: 950;
    text-align: center;
    background: linear-gradient(135deg, #1565C0 0%, #0D47A1 30%, #00838F 60%, #1565C0 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: 14px;
    padding: 1.5rem 0 0.5rem 0;
    line-height: 1.1;
    margin: 0;
">🤖 昇腾迁移智能助手</p>
''')
st.markdown('<p style="text-align:center;font-size:1.05rem;color:#666;margin-bottom:1.5rem;">基于 LLM Agent 的昇腾 PyTorch 迁移智能助手，支持自然语言交互、代码分析、迁移建议和调优评估。</p>', unsafe_allow_html=True)

# Initialize session state
if "agent" not in st.session_state:
    st.session_state.agent = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "tools_results" not in st.session_state:
    st.session_state.tools_results = {}


def init_agent():
    """使用当前侧边栏配置初始化 Agent"""
    with st.spinner("初始化 Agent..."):
        try:
            st.session_state.agent = get_agent(
                api_key=st.session_state.cfg_api_key or None,
                base_url=st.session_state.cfg_base_url or None,
                model=st.session_state.cfg_model or None,
                provider=st.session_state.cfg_provider or "minimax",
            )
            return True
        except Exception as e:
            st.error(f"Agent 初始化失败: {e}")
            return False


def display_messages():
    """Display chat messages"""
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f"""
            <div class="message-user">
            <strong>👤 你:</strong><br>
            {msg['content']}
            </div>
            """, unsafe_allow_html=True)
        elif msg["role"] == "assistant":
            if msg.get("thinking"):
                with st.expander("🤔 AI 思考过程", expanded=False):
                    st.markdown(f"```\n{msg['thinking']}\n```")

            st.markdown(f"""
            <div class="message-assistant">
            <strong>🤖 Agent:</strong><br>
            {msg['content']}
            </div>
            """, unsafe_allow_html=True)

            if msg.get("tool_calls"):
                with st.expander("🔧 工具调用结果", expanded=True):
                    for tool_result in msg["tool_calls"]:
                        st.markdown(f"**{tool_result['name']}:**")
                        st.code(tool_result["result"][:500] + "..." if len(tool_result["result"]) > 500 else tool_result["result"])


def send_message_to_agent(message_text):
    """发送消息给 Agent，使用流式输出"""
    st.session_state.messages.append({
        "role": "user",
        "content": message_text
    })

    try:
        full_response = ""
        for chunk in st.session_state.agent.chat_stream(message_text):
            if chunk:
                full_response += chunk

        st.session_state.messages.append({
            "role": "assistant",
            "content": full_response,
            "thinking": "",
            "tool_calls": []
        })

        st.rerun()

    except Exception as e:
        st.error(f"请求失败: {e}")
        import traceback
        traceback.print_exc()


def _infer_mindspeed_action(skill_name: str) -> str:
    """从技能名称推断 MindSpeed action"""
    name = skill_name.lower()
    if "环境" in skill_name or "搭建" in skill_name:
        return "env_setup"
    if "数据" in skill_name or "预处理" in skill_name:
        return "data_prep"
    if "权重" in skill_name or "转换" in skill_name or "LoRA" in skill_name:
        return "weight_prep"
    if "训练" in skill_name or "SFT" in skill_name or "LoRA" in skill_name:
        return "training"
    return "overview"


def send_skill_query_direct(skill_name: str, skill_query: str, category: str):
    """
    直接调用工具，跳过 LLM ReAct 循环。
    技能卡专用快速路径。
    """
    st.session_state.messages.append({
        "role": "user",
        "content": skill_query
    })

    try:
        # MindSpeed 系列 → MindSpeedTool
        if category == "🚀 MindSpeed LLM 系列":
            tool = MindSpeedTool()
            action = _infer_mindspeed_action(skill_name)
            result = tool.execute(action=action, specific_topic=None)
        else:
            # 其他类别 → SkillsTool
            tool = SkillsTool()
            # 从 category 推断 SkillsTool 的 category 参数
            cat_map = {
                "🎯 迁移调优系列": "调优",
                "🔧 开发工具系列": "开发",
                "🧪 测试验证系列": "测试",
                "🛠️ 运维支持系列": "运维",
            }
            tool_category = cat_map.get(category, None)
            result = tool.execute(query=skill_query, category=tool_category)

        if result.success:
            st.session_state.messages.append({
                "role": "assistant",
                "content": result.content,
                "thinking": "",
                "tool_calls": []
            })
        else:
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"❌ 查询失败: {result.error}",
                "thinking": "",
                "tool_calls": []
            })

        st.rerun()

    except Exception as e:
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"⚠️ 执行出错: {str(e)}",
            "thinking": "",
            "tool_calls": []
        })
        st.rerun()


# ===== Sidebar =====
with st.sidebar:
    st.markdown("## 🤖 Agent 状态")

    # ---- 模型配置 ----
    st.markdown("### ⚙️ 模型配置")

    # 初始化配置 session_state（只执行一次）
    if "cfg_api_key" not in st.session_state:
        st.session_state.cfg_api_key = ""
    if "cfg_base_url" not in st.session_state:
        st.session_state.cfg_base_url = "https://api.minimaxi.com/anthropic"
    if "cfg_model" not in st.session_state:
        st.session_state.cfg_model = "MiniMax-M2.7"
    if "cfg_provider" not in st.session_state:
        st.session_state.cfg_provider = "minimax"

    # Provider 选择
    provider_options = {
        "minimax": "MiniMax (api.minimaxi.com)",
        "ollama": "Ollama (localhost:11434)",
        "openai": "OpenAI Compatible",
    }
    provider_labels = list(provider_options.values())
    provider_keys = list(provider_options.keys())

    current_provider_label = provider_options.get(st.session_state.cfg_provider, st.session_state.cfg_provider)
    current_idx = provider_keys.index(st.session_state.cfg_provider) if st.session_state.cfg_provider in provider_keys else 0

    sel_label = st.selectbox(
        "Provider",
        options=provider_labels,
        index=current_idx,
        label_visibility="collapsed",
        key="cfg_provider_select",
    )
    st.session_state.cfg_provider = provider_keys[provider_labels.index(sel_label)]

    # 根据 provider 显示不同默认 URL
    default_urls = {
        "minimax": "https://api.minimaxi.com/anthropic",
        "ollama": "http://localhost:11434",
        "openai": "https://api.openai.com/v1",
    }
    default_models = {
        "minimax": "MiniMax-M2.7",
        "ollama": "qwen2.5-coder:14b",
        "openai": "gpt-4",
    }

    # Base URL
    cfg_base_url = st.text_input(
        "API Base URL",
        value=st.session_state.cfg_base_url or default_urls[st.session_state.cfg_provider],
        placeholder="https://api.minimaxi.com/anthropic",
        label_visibility="collapsed",
        key="cfg_base_url_input",
    )

    # Model Name
    cfg_model = st.text_input(
        "模型名称",
        value=st.session_state.cfg_model or default_models[st.session_state.cfg_provider],
        placeholder="MiniMax-M2.7",
        label_visibility="collapsed",
        key="cfg_model_input",
    )

    # API Key（密码模式）
    cfg_api_key = st.text_input(
        "API 密钥",
        value=st.session_state.cfg_api_key,
        placeholder="sk-cp-...",
        type="password",
        label_visibility="collapsed",
        key="cfg_api_key_input",
    )

    # 同步回 session_state
    st.session_state.cfg_base_url = cfg_base_url
    st.session_state.cfg_model = cfg_model
    st.session_state.cfg_api_key = cfg_api_key

    # 一键使用默认配置
    if st.button("🔄 使用默认配置", use_container_width=True):
        st.session_state.cfg_provider = "minimax"
        st.session_state.cfg_base_url = "https://api.minimaxi.com/anthropic"
        st.session_state.cfg_model = "MiniMax-M2.7"
        st.session_state.cfg_api_key = ""
        st.rerun()

    # 保存并初始化
    col_save, col_reinit = st.columns(2)
    with col_save:
        if st.button("💾 保存配置", use_container_width=True):
            st.toast("配置已保存")
    with col_reinit:
        if st.button("🚀 初始化", use_container_width=True):
            st.session_state.agent = None
            if init_agent():
                st.success("Agent 初始化成功!")
                st.rerun()
            else:
                st.error("Agent 初始化失败，请检查配置")

    st.markdown("---")

    # ---- 快速模式开关 ----
    if "quick_mode" not in st.session_state:
        st.session_state.quick_mode = True

    st.session_state.quick_mode = st.toggle(
        "⚡ 快速模式",
        value=st.session_state.quick_mode,
        help="开启后，技能卡直接调用工具（无需 LLM 推理，响应更快）"
    )
    if st.session_state.quick_mode:
        st.caption("✅ 快速模式：技能卡秒回，无需等待 LLM")
    else:
        st.caption("🔄 智能模式：技能卡经 LLM 增强回答")

    st.markdown("---")

    # 当前状态
    if st.session_state.agent:
        provider_display = st.session_state.cfg_provider
        model_display = st.session_state.cfg_model or "MiniMax-M2.7"
        st.markdown(f"""
        <div class="agent-status">
        <strong>状态:</strong> ✅ 就绪<br>
        <strong>Provider:</strong> {provider_display}<br>
        <strong>模型:</strong> {model_display}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="agent-status">
        <strong>状态:</strong> ⏳ 未初始化<br>
        配置好参数后点击「初始化」
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### ⚡ 快捷操作")

    if st.button("🗑️ 清空对话", use_container_width=True):
        st.session_state.messages = []
        st.session_state.tools_results = {}
        st.rerun()

    if st.button("📊 查看状态", use_container_width=True):
        if st.session_state.agent:
            st.info(f"消息数: {len(st.session_state.messages)}")
            st.info(f"工具调用: {sum(len(m.get('tool_calls', [])) for m in st.session_state.messages)}")

    st.markdown("---")
    st.caption("智能助手 v1.3.0")

# =============================================================================
# ===== SECTION 1: 聊天区域（置顶，发送后立即可见）==============================
# =============================================================================
st.markdown('<p class="section-header">💬 与 Agent 对话</p>', unsafe_allow_html=True)

# 初始化时自动初始化 Agent
if not st.session_state.agent:
    init_agent()

display_messages()

st.markdown("---")

user_input = st.chat_input("输入你的问题，或直接点击下方技能卡片发起查询：")

if user_input:
    if not st.session_state.agent:
        if not init_agent():
            st.error("Agent 初始化失败，请检查配置")
            st.stop()
    send_message_to_agent(user_input)

st.markdown("---")


# =============================================================================
# ===== SECTION 2: 技能中心（参考文档）=========================================
# =============================================================================
st.markdown('<p class="section-header">🧭 技能中心</p>', unsafe_allow_html=True)
st.markdown("---")

SKILL_CATEGORIES = {
    "🚀 MindSpeed LLM 系列": {
        "style": "mindspeed-card",
        "skills": [
            {
                "name": "MindSpeed LLM 概览",
                "desc": "MindSpeed-LLM 端到端流水线：环境搭建→数据预处理→权重转换→训练→评估→导出",
                "keywords": ["mindspeed", "LLM", "大模型", "全流程"],
                "query": "详细介绍 MindSpeed-LLM 框架在昇腾 NPU 上的完整使用流程，包括环境搭建、数据预处理、权重转换、训练和评估。"
            },
            {
                "name": "MindSpeed 环境搭建",
                "desc": "CANN + torch_npu + MindSpeed + Megatron-LM 安装配置指南",
                "keywords": ["mindspeed", "环境", "安装", "CANN", "Megatron"],
                "query": "如何在昇腾 NPU 上搭建 MindSpeed-LLM 开发环境？请提供 CANN、torch_npu、MindSpeed 和 Megatron-LM 的详细安装配置步骤。"
            },
            {
                "name": "MindSpeed 数据预处理",
                "desc": "Alpaca/ShareGPT/预训练数据格式转换、分词打包全流程",
                "keywords": ["mindspeed", "数据", "预处理", "Alpaca", "分词"],
                "query": "使用 MindSpeed 进行 LLM 训练时，如何进行数据预处理？请说明 Alpaca/ShareGPT 格式转换和分词打包的步骤。"
            },
            {
                "name": "MindSpeed 权重转换",
                "desc": "HF↔Megatron 格式转换、LoRA 权重合并、TP/PP 切分策略",
                "keywords": ["mindspeed", "权重", "LoRA", "TP", "PP"],
                "query": "MindSpeed 中如何进行模型权重格式转换（HF↔Megatron）？LoRA 权重如何合并？TP/PP 切分如何配置？"
            },
            {
                "name": "MindSpeed 训练启动",
                "desc": "预训练/SFT/LoRA/QLoRA 分布式训练启动命令与配置详解",
                "keywords": ["mindspeed", "SFT", "LoRA", "QLoRA", "分布式", "预训练"],
                "query": "如何使用 MindSpeed 在昇腾 NPU 上启动 LLM 训练？请详细介绍预训练、SFT、LoRA、QLoRA 的启动命令和配置参数。"
            },
        ]
    },
    "🎯 迁移调优系列": {
        "style": "tuning-card",
        "skills": [
            {
                "name": "AMP 混合精度调优",
                "desc": "PyTorch AMP → torch.npu.amp 迁移，Loss Scale 配置，精度验证方法",
                "keywords": ["amp", "mixed precision", "loss scale", "fp16", "bf16"],
                "query": "PyTorch 混合精度训练（AMP）如何迁移到昇腾 NPU？请详细说明 torch.cuda.amp 到 torch.npu.amp 的迁移步骤、Loss Scale 配置和精度验证方法。"
            },
            {
                "name": "性能调优",
                "desc": "torch.compile JIT 编译、NPU Graph 模式、内存优化、Profiling 分析",
                "keywords": ["performance", "JIT", "compile", "profiling", "Graph"],
                "query": "昇腾 NPU 上如何进行 PyTorch 性能调优？请介绍 torch.compile JIT 编译、NPU Graph 模式和 Profiling 分析的方法。"
            },
            {
                "name": "分布式训练调优",
                "desc": "NCCL → HCCL 迁移、多卡训练配置、集合通信优化策略",
                "keywords": ["distributed", "hccl", "nccl", "多卡", "集合通信"],
                "query": "昇腾 NPU 上如何配置分布式训练？请详细说明 NCCL 到 HCCL 的迁移、多卡训练配置和集合通信优化策略。"
            },
            {
                "name": "收敛性调优",
                "desc": "训练收敛验证、精度对比、梯度检查点、动态形状处理",
                "keywords": ["convergence", "收敛", "梯度检查点", "dynamic shape"],
                "query": "昇腾 NPU 上如何验证分布式训练收敛性和精度？请介绍梯度检查点、动态形状处理和 loss 对比的方法。"
            },
        ]
    },
    "🔧 开发工具系列": {
        "style": "dev-card",
        "skills": [
            {
                "name": "PyTorch 迁移指南",
                "desc": "PyTorch CUDA → NPU 迁移完整指南、环境检查、部署指引",
                "keywords": ["torch_npu", "PyTorch", "迁移", "NPU", "cuda"],
                "query": "PyTorch 代码如何迁移到昇腾 NPU？请详细介绍 torch_npu 的环境检查和完整迁移流程。"
            },
            {
                "name": "ATC 模型转换",
                "desc": "ONNX 转 .om 格式、OM 推理、精度对比、YOLO 端到端部署",
                "keywords": ["atc", "模型转换", "ONNX", "om", "YOLO", "推理"],
                "query": "如何使用 ATC 工具将 ONNX 模型转换为昇腾 .om 格式？请详细介绍模型转换和推理部署的完整流程。"
            },
            {
                "name": "vLLM 推理引擎",
                "desc": "vLLM 在昇腾 NPU 上的部署：离线批推理、OpenAI 兼容 API、分布式推理",
                "keywords": ["vllm", "推理", "LLM", "OpenAI API", "分布式"],
                "query": "如何在昇腾 NPU 上使用 vLLM 部署 LLM 推理服务？请介绍离线批推理和 OpenAI 兼容 API 的配置方法。"
            },
        ]
    },
    "🧪 测试验证系列": {
        "style": "test-card",
        "skills": [
            {
                "name": "HCCL 通信测试",
                "desc": "HCCL 集合通信性能测试：带宽测试、AllReduce/AllGather 基准测试",
                "keywords": ["hccl", "集合通信", "AllReduce", "带宽"],
                "query": "如何在昇腾 NPU 上进行 HCCL 集合通信性能测试？请介绍带宽测试和 AllReduce/AllGather 基准测试的方法。"
            },
            {
                "name": "ais-bench 评估工具",
                "desc": "AI 模型精度评估（MMLU/GSM8K/MMMU 等基准）和性能压测",
                "keywords": ["ais-bench", "评估", "基准测试", "MMLU", "性能压测"],
                "query": "如何使用 ais-bench 工具对昇腾 NPU 上的 AI 模型进行精度评估和性能压测？请介绍 MMLU/GSM8K 等基准测试的使用方法。"
            },
            {
                "name": "MFU 算力计算",
                "desc": "Dense/MoE 模型 FLOPs 计算、Ascend NPU 硬件峰值参考、性能分析",
                "keywords": ["MFU", "FLOPs", "算力", "吞吐量", "硬件峰值"],
                "query": "如何计算昇腾 NPU 上的模型算力利用率（MFU）？请介绍 FLOPs 计算和硬件峰值性能分析的方法。"
            },
        ]
    },
    "🛠️ 运维支持系列": {
        "style": "ops-card",
        "skills": [
            {
                "name": "NPU 设备管理",
                "desc": "NPU 设备状态查询、温度/功耗监控、固件升级、故障诊断",
                "keywords": ["npu-smi", "NPU状态", "温度监控", "功耗", "固件"],
                "query": "如何使用 npu-smi 查询昇腾 NPU 设备状态？请介绍温度监控、功耗查看和故障诊断的方法。"
            },
            {
                "name": "Docker 容器配置",
                "desc": "Docker 容器中 NPU 设备映射、卷挂载，开发环境隔离配置",
                "keywords": ["docker", "容器", "NPU映射", "设备挂载"],
                "query": "如何在 Docker 容器中正确配置昇腾 NPU 设备映射？请介绍容器环境隔离和开发环境配置的最佳实践。"
            },
        ]
    },
}

for category_name, category_data in SKILL_CATEGORIES.items():
    style = category_data["style"]
    skills = category_data["skills"]

    st.markdown(f'<div class="skill-category-title">{category_name}</div>', unsafe_allow_html=True)

    cols = st.columns(2)
    for i, skill in enumerate(skills):
        with cols[i % 2]:
            card_html = f"""
            <div class="skill-card {style}">
                <div class="skill-name">{skill['name']}</div>
                <div class="skill-desc">{skill['desc']}</div>
                <div class="skill-tags">
                    {"".join([f'<span class="skill-tag">{kw}</span>' for kw in skill['keywords'][:4]])}
                </div>
            </div>
            """
            st.markdown(card_html, unsafe_allow_html=True)

            col_btn1, col_btn2 = st.columns([1, 2])
            with col_btn1:
                if st.button(f"🚀 发起", key=f"skill_{style}_{i}", use_container_width=True):
                    if st.session_state.quick_mode:
                        # 快速模式：直接调用工具，无 LLM 延迟
                        send_skill_query_direct(skill["name"], skill["query"], category_name)
                    else:
                        # 智能模式：走完整 LLM ReAct 循环
                        if not st.session_state.agent:
                            if not init_agent():
                                st.error("Agent 初始化失败")
                                st.stop()
                        send_message_to_agent(skill["query"])
            with col_btn2:
                with st.expander("💬 修改后发送"):
                    custom_q = st.text_area(
                        "修改查询内容：",
                        value=skill["query"],
                        key=f"q_{style}_{i}",
                        label_visibility="collapsed",
                        height=60
                    )
                    if st.button(f"✅ 发送", key=f"send_{style}_{i}", use_container_width=True):
                        # 自定义内容统一走智能模式（LLM 增强）
                        if not st.session_state.agent:
                            if not init_agent():
                                st.error("Agent 初始化失败")
                                st.stop()
                        send_message_to_agent(custom_q)

    st.markdown("---")

st.caption("Powered by MiniMax API | 智能助手 v1.3.0")
