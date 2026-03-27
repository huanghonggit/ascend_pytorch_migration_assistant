# -*- coding: utf-8 -*-
"""知识库页面"""
import streamlit as st
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from knowledge_base import get_knowledge_base, ConfidenceLevel

st.markdown('<p class="main-header">迁移规则知识库</p>', unsafe_allow_html=True)

# ===== Sidebar =====
with st.sidebar:
    st.markdown("## 导航")
    st.markdown("""
    - **智能助手** - 主聊天界面
    - **项目分析** - 分析 CUDA 代码
    - **代码迁移** - 执行迁移
    - **知识库** - 当前页面
    - **迁移报告** - 查看分析报告
    - **迁移调优** - 精度/性能调优
    - **技能库** - NPU 开发技能
    - **设置** - 配置知识库
    """)

rules = get_knowledge_base()

high = sum(1 for r in rules if r.confidence == ConfidenceLevel.HIGH)
medium = sum(1 for r in rules if r.confidence == ConfidenceLevel.MEDIUM)
low = sum(1 for r in rules if r.confidence == ConfidenceLevel.LOW)

s1, s2, s3, s4 = st.columns(4)
with s1:
    st.markdown(f"""
    <div class="metric-card"><div class="metric-value" style="color:#28a745">{high}</div><div class="metric-label">HIGH（自动应用）</div></div>
    """, unsafe_allow_html=True)
with s2:
    st.markdown(f"""
    <div class="metric-card"><div class="metric-value" style="color:#ffc107">{medium}</div><div class="metric-label">MEDIUM（需确认）</div></div>
    """, unsafe_allow_html=True)
with s3:
    st.markdown(f"""
    <div class="metric-card"><div class="metric-value" style="color:#dc3545">{low}</div><div class="metric-label">LOW（需审核）</div></div>
    """, unsafe_allow_html=True)
with s4:
    st.markdown(f"""
    <div class="metric-card"><div class="metric-value">{len(rules)}</div><div class="metric-label">规则总数</div></div>
    """, unsafe_allow_html=True)

st.markdown("---")

col_search, col_conf, col_cat = st.columns([3, 1, 1])
with col_search:
    search_text = st.text_input("搜索规则", placeholder="搜索 API 名称或描述...")

with col_conf:
    conf_filter = st.selectbox("可信度", ["全部", "HIGH", "MEDIUM", "LOW"])

with col_cat:
    cat_options = ["全部", "device", "memory", "stream", "amp", "distributed"]
    cat_filter = st.selectbox("分类", cat_options)

filtered = rules
if search_text:
    q = search_text.lower()
    filtered = [r for r in filtered
                if q in r.name.lower() or q in r.source_pattern.lower()
                or q in (r.target_api or "").lower()
                or q in (r.behavioral_notes or "").lower()]
if conf_filter != "全部":
    filtered = [r for r in filtered if r.confidence.value == conf_filter]
if cat_filter != "全部":
    filtered = [r for r in filtered if r.category == cat_filter]

st.markdown(f"显示 **{len(filtered)}** 条规则")

conf_colors = {
    "HIGH": ("#eaf4ea", "#28a745"),
    "MEDIUM": ("#fffbea", "#ffc107"),
    "LOW": ("#ffeef0", "#dc3545"),
}

for rule in filtered:
    conf = rule.confidence.value
    bg, border = conf_colors.get(conf, ("#f8f9fa", "#dee2e6"))

    st.markdown(f"""
    <div style="background:{bg};border-left:4px solid {border};border-radius:6px;padding:1rem;margin-bottom:0.75rem;">
        <div style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.4rem;">
            <strong style="font-size:1.05rem;">{rule.name}</strong>
            <code style="background:rgba(0,0,0,0.08);padding:2px 8px;border-radius:10px;font-size:0.8rem;">{rule.category}</code>
            <code style="background:rgba(0,0,0,0.08);padding:2px 8px;border-radius:10px;font-size:0.8rem;">{conf}</code>
        </div>
        <div style="display:flex;gap:1.5rem;font-size:0.9rem;margin-bottom:0.5rem;">
            <span>[FROM] <code>{rule.source_pattern}</code></span>
            <span>[TO] <code>{rule.target_api or 'N/A'}</code></span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("详情"):
        col_d1, col_d2 = st.columns([1, 1])
        with col_d1:
            st.markdown(f"**ID:** `{rule.id}`")
            if rule.behavioral_notes:
                st.markdown(f"**说明:** {rule.behavioral_notes}")
        with col_d2:
            if rule.source.url:
                st.markdown(f"**来源:** [{rule.source.url}]({rule.source.url})")
            if rule.source.document_version:
                st.markdown(f"**文档版本:** {rule.source.document_version}")
            if rule.source.verified_date:
                st.markdown(f"**验证日期:** {rule.source.verified_date}")

        if rule.verification_checklist:
            st.markdown("**验证清单:**")
            for item in rule.verification_checklist:
                st.markdown(f"- [ ] {item}")
