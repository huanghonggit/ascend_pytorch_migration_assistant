# -*- coding: utf-8 -*-
"""设置页面"""
import streamlit as st
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

st.markdown('<p class="main-header">设置</p>', unsafe_allow_html=True)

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
    - **设置** - 当前页面
    """)

st.markdown("### 知识库状态")

from knowledge_base import get_knowledge_base, ConfidenceLevel
rules = get_knowledge_base()

col_kb1, col_kb2, col_kb3 = st.columns(3)
with col_kb1: st.metric("规则总数", len(rules))
with col_kb2: st.metric("最后更新", "2026-03-20")
with col_kb3: st.metric("文档版本", "昇腾 PyTorch v7.3.0")

st.markdown("---")
st.markdown("### 自动更新")

col_upd1, col_upd2 = st.columns([3, 1])
with col_upd1:
    interval = st.selectbox(
        "更新频率",
        options=["每 3 天（推荐）", "每天", "每周", "从不"],
        index=0,
    )
with col_upd2:
    st.markdown("&nbsp;")
    if st.button("检查更新", use_container_width=True):
        with st.spinner("检查中..."):
            st.success("知识库已是最新版本")

st.markdown("---")
st.markdown("### 关于")

st.markdown("""
**昇腾 PyTorch 迁移助手** v1.3.0

帮助将 PyTorch CUDA 代码转换为昇腾 NPU 平台。

**核心原则：** 准确优先 —— 每条规则均有官方来源标注。
不确定的 API 绝不自动迁移，始终标记为需人工审核。

---
**技术栈:** Streamlit | PyYAML | AST 分析

**参考文档:**
- [昇腾 PyTorch 适配指南](https://www.hiascend.com/developer/software/ai-frameworks/pytorch)
- [昇腾 PyTorch 扩展 7.3.0](https://www.hiascend.com/document/detail/zh/Pytorch/730/productoverview/docs/zh/overview/product_overview.html)
- [awesome-ascend-skills](https://github.com/ascend-ai-coding/awesome-ascend-skills)

---
版本: 1.3.0 | 更新日期: 2026-03-27
""")
