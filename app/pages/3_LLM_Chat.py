# -*- coding: utf-8 -*-
"""
Streamlit Page - LLM AI Assistant
基于 MiniMax API 的 AI 助手页面
"""

import streamlit as st
import sys
import os
from pathlib import Path

# Add project root to path - handle both direct run and Streamlit context
_project_root = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(_project_root))

from core.llm_client import get_llm_client, reset_llm_client

st.set_page_config(
    page_title="LLM AI 助手",
    page_icon="🤖",
    layout="wide"
)

# Page title
st.markdown("# 🤖 LLM AI 助手")
st.markdown("基于 MiniMax API 的智能代码迁移助手")
st.markdown("---")

# Initialize session state
if "llm_client" not in st.session_state:
    st.session_state.llm_client = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "connection_tested" not in st.session_state:
    st.session_state.connection_tested = False
if "init_error" not in st.session_state:
    st.session_state.init_error = None


def get_client():
    """Get or create LLM client"""
    if st.session_state.llm_client is None:
        with st.spinner("初始化 LLM 客户端..."):
            try:
                st.session_state.llm_client = get_llm_client()
                st.session_state.connection_tested = False
                st.session_state.init_error = None
                return True
            except Exception as e:
                st.session_state.init_error = str(e)
                st.error(f"初始化失败: {e}")
                return False
    return True


def test_connection():
    """Test API connection"""
    if st.session_state.init_error:
        return {"success": False, "error": st.session_state.init_error}

    if st.session_state.llm_client is None:
        if not get_client():
            return None

    with st.spinner("测试 API 连接..."):
        try:
            result = st.session_state.llm_client.test_connection()
            return result
        except Exception as e:
            return {"success": False, "error": str(e)}


# Sidebar - Settings & Status
with st.sidebar:
    st.markdown("## ⚙️ 设置")

    # Model info
    st.markdown("### 模型信息")
    st.info("**模型:** MiniMax-M2.7\n\n**API:** api.minimaxi.com")

    st.markdown("---")

    # Connection test button
    if st.button("🔄 测试连接", use_container_width=True):
        result = test_connection()
        if result:
            if result["success"]:
                st.success("✓ 连接成功!")
                st.session_state.connection_tested = True
            else:
                st.error(f"✗ 连接失败: {result.get('error', 'Unknown error')}")
                st.session_state.connection_tested = False

    # Reset client button
    if st.button("🔃 重置客户端", use_container_width=True):
        reset_llm_client()
        st.session_state.llm_client = None
        st.session_state.connection_tested = False
        st.rerun()

    st.markdown("---")

    # Clear chat history
    if st.button("🗑️ 清空聊天记录", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

    st.markdown("---")
    st.caption("LLM AI 助手 v1.0")

# Main content - Two tabs
tab1, tab2 = st.tabs(["💬 聊天", "🔍 代码分析"])

# Tab 1: Chat
with tab1:
    st.markdown("### 💬 智能对话")

    # Display chat history
    chat_container = st.container()
    with chat_container:
        for i, msg in enumerate(st.session_state.chat_history):
            if msg["role"] == "user":
                st.markdown(f"""
                <div style="background:#e3f2fd;padding:10px;border-radius:10px;margin:10px 0;">
                <strong>👤 你:</strong>
                <p style="margin:5px 0;">{msg['content']}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style="background:#f5f5f5;padding:10px;border-radius:10px;margin:10px 0;">
                <strong>🤖 AI:</strong>
                <p style="margin:5px 0;white-space:pre-wrap;">{msg['content']}</p>
                </div>
                """, unsafe_allow_html=True)

    # Chat input
    user_input = st.text_area("输入消息:", height=100, placeholder="输入你的问题...")

    col1, col2 = st.columns([1, 4])
    with col1:
        send_button = st.button("发送", type="primary", use_container_width=True)

    if send_button and user_input:
        if not get_client():
            st.error("请先确保 LLM 客户端已正确初始化")
        else:
            # Add user message to history
            st.session_state.chat_history.append({
                "role": "user",
                "content": user_input
            })

            with st.spinner("AI 正在思考..."):
                try:
                    response = st.session_state.llm_client.chat(
                        messages=[{"role": msg["role"], "content": msg["content"]}
                                 for msg in st.session_state.chat_history[-10:]]
                    )

                    # Add AI response to history
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": response
                    })
                    st.rerun()

                except Exception as e:
                    st.error(f"请求失败: {e}")

# Tab 2: Code Analysis
with tab2:
    st.markdown("### 🔍 代码分析")

    # Task selection
    task_type = st.selectbox(
        "分析任务:",
        options=["migration", "review", "optimize"],
        format_func=lambda x: {
            "migration": "📝 代码迁移分析",
            "review": "🔎 代码审查",
            "optimize": "⚡ 性能优化"
        }.get(x, x),
        help="选择代码分析任务类型"
    )

    # Code input
    code_input = st.text_area(
        "输入 PyTorch CUDA 代码:",
        height=200,
        placeholder="""示例代码:
import torch
torch.cuda.set_device(0)
torch.cuda.empty_cache()
device = torch.device('cuda')
"""
    )

    # Analyze button
    if st.button("🔍 分析代码", type="primary", use_container_width=True):
        if not code_input:
            st.warning("请输入代码")
        elif not get_client():
            st.error("LLM 客户端未初始化")
        else:
            with st.spinner("AI 正在分析代码..."):
                try:
                    result = st.session_state.llm_client.analyze_code(
                        code=code_input,
                        task=task_type
                    )

                    st.markdown("### 📊 分析结果")
                    st.markdown("""
                    <style>
                    .result-box {
                        background: #f8f9fa;
                        border: 1px solid #e9ecef;
                        border-radius: 8px;
                        padding: 15px;
                        margin: 10px 0;
                    }
                    </style>
                    """, unsafe_allow_html=True)

                    st.markdown(f"""
                    <div class="result-box">
                    <pre style="white-space:pre-wrap;word-wrap:break-word;">{result}</pre>
                    </div>
                    """, unsafe_allow_html=True)

                except Exception as e:
                    st.error(f"分析失败: {e}")

# Show usage tips at bottom
st.markdown("---")
st.markdown("""
### 💡 使用提示

| 功能 | 说明 |
|------|------|
| **智能对话** | 可以询问任何关于 PyTorch 到昇腾 NPU 迁移的问题 |
| **代码迁移** | 输入 CUDA 代码，AI 会分析并给出 NPU 迁移建议 |
| **代码审查** | AI 审查代码的 NPU 适配性，识别潜在问题 |
| **性能优化** | AI 分析性能瓶颈并给出优化建议 |

---
*Powered by MiniMax API (MiniMax-M2.7)*
""")
