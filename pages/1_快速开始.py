# -*- coding: utf-8 -*-
"""快速开始页面"""
import streamlit as st
from pathlib import Path

st.markdown('<p class="main-header">快速开始</p>', unsafe_allow_html=True)

# ===== Sidebar =====
with st.sidebar:
    st.markdown("## 导航")
    st.markdown("""
    - **智能助手** - 主聊天界面
    - **项目分析** - 分析 CUDA 代码
    - **代码迁移** - 执行迁移
    - **知识库** - 查看迁移规则
    - **迁移报告** - 查看分析报告
    - **迁移调优** - 精度/性能调优
    - **技能库** - NPU 开发技能
    - **设置** - 配置知识库
    """)
    st.markdown("---")
    st.markdown("### 状态")
    st.markdown("""
    <div style="background:#f0f8ff;padding:0.75rem;border-radius:8px;border-left:4px solid #1E88E5;">
    <strong>状态:</strong> 就绪<br>
    <strong>版本:</strong> v1.3.0
    </div>
    """, unsafe_allow_html=True)

# ===== Main Content =====
col_intro1, col_intro2 = st.columns([3, 1])
with col_intro1:
    st.markdown("""
    ## 欢迎使用昇腾 PyTorch 迁移助手

    将 **PyTorch CUDA** 代码转换为 **昇腾 NPU** 平台，基于昇腾官方文档提供精准的 API 映射。
    """)
with col_intro2:
    st.markdown("""
    <div style="background:#f0f8ff;padding:1rem;border-radius:8px;text-align:center;">
        <div style="font-size:0.8rem;color:#888;">系统状态</div>
        <div style="font-size:1.2rem;font-weight:bold;color:#28a745;">● 就绪</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Quick start cards
row1_col1, row1_col2 = st.columns(2)
with row1_col1:
    st.markdown("""
    <div style="background:#f8fff8;border:1px solid #c3e6cb;border-radius:8px;padding:1.25rem;height:140px;">
        <h3 style="color:#28a745;margin:0 0 0.5rem 0;">1. 项目分析</h3>
        <p style="color:#555;font-size:0.9rem;margin:0;">
        扫描 PyTorch 项目，检测 CUDA API 使用情况，评估迁移复杂度。
        </p>
    </div>
    """, unsafe_allow_html=True)
with row1_col2:
    st.markdown("""
    <div style="background:#fff8f0;border:1px solid #ffe5b4;border-radius:8px;padding:1.25rem;height:140px;">
        <h3 style="color:#e67e22;margin:0 0 0.5rem 0;">2. 代码迁移</h3>
        <p style="color:#555;font-size:0.9rem;margin:0;">
        基于官方规则的安全代码替换，支持预览差异模式。
        </p>
    </div>
    """, unsafe_allow_html=True)

row2_col1, row2_col2 = st.columns(2)
with row2_col1:
    st.markdown("""
    <div style="background:#f0f8ff;border:1px solid #b8daff;border-radius:8px;padding:1.25rem;height:140px;">
        <h3 style="color:#1E88E5;margin:0 0 0.5rem 0;">3. 知识库</h3>
        <p style="color:#555;font-size:0.9rem;margin:0;">
        浏览所有迁移规则、可信度等级和官方文档。
        </p>
    </div>
    """, unsafe_allow_html=True)
with row2_col2:
    st.markdown("""
    <div style="background:#fff8ff;border:1px solid #e0c3fc;border-radius:8px;padding:1.25rem;height:140px;">
        <h3 style="color:#8e44ad;margin:0 0 0.5rem 0;">4. 迁移调优</h3>
        <p style="color:#555;font-size:0.9rem;margin:0;">
        AMP 混合精度、性能优化和分布式训练调优。
        </p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")
st.markdown("### 快速开始分析")

project_path = st.text_input(
    "项目路径",
    value=st.session_state.get('project_path', ''),
    placeholder="例如: C:/Users/project/pytorch_model",
    help="输入 PyTorch CUDA 项目文件夹路径",
)

col_start, _ = st.columns([1, 3])
with col_start:
    if st.button("开始分析", type="primary", use_container_width=True):
        if project_path and Path(project_path).exists():
            st.session_state['project_path'] = project_path
            if 'analysis_result' in st.session_state:
                del st.session_state['analysis_result']
            st.rerun()
        elif project_path:
            st.error("项目路径不存在")
        else:
            st.error("请输入有效的项目路径")

st.markdown("---")
st.markdown("### 核心功能")
feat_col1, feat_col2 = st.columns(2)
with feat_col1:
    st.markdown("""
    | 功能 | 说明 |
    |---------|-------------|
    | **准确优先** | 每条规则均有官方来源，不确定内容不自动迁移 |
    | **智能检测** | AST + 正则双重检测 CUDA API |
    | **可信度系统** | HIGH/MEDIUM/LOW 级别自动确定处理方式 |
    """)
with feat_col2:
    st.markdown("""
    | 功能 | 说明 |
    |---------|-------------|
    | **预览差异** | 应用变更前预览修改内容 |
    | **迁移报告** | 自动生成 Markdown 格式报告 |
    | **文档同步** | 每 3 天自动检查昇腾官方文档更新 |
    """)
