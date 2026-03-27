# -*- coding: utf-8 -*-
"""技能库页面"""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from core.skills import get_skills_engine

st.markdown('<p class="main-header">昇腾技能库</p>', unsafe_allow_html=True)
st.markdown("集成来自 [awesome-ascend-skills](https://github.com/ascend-ai-coding/awesome-ascend-skills) 的 NPU 开发技能")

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
    - **技能库** - 当前页面
    - **设置** - 配置知识库
    """)

skills_engine = get_skills_engine()

stats = skills_engine.get_skill_stats()
s1, s2, s3 = st.columns(3)
with s1: st.metric("技能总数", stats["total"])
with s2: st.metric("关键词总数", stats["total_keywords"])
with s3: st.metric("分类数", len(stats["by_category"]))

st.markdown("---")

tab_search, tab_list, tab_add = st.tabs(["搜索", "列表", "添加"])

with tab_search:
    query = st.text_input(
        "搜索技能",
        placeholder="例如: PyTorch 迁移, NPU 设备, HCCL 测试...",
    )

    if query:
        matches = skills_engine.search_skills(query)
        if matches:
            st.markdown(f"**{len(matches)} 个匹配的技能:**")
            for match in matches:
                skill = match.skill
                score_label = "高" if match.match_score > 0.5 else "中" if match.match_score > 0.2 else "低"
                st.markdown(f"""
                <div style="background:#f0f8ff;border-radius:8px;padding:1rem;margin-bottom:0.75rem;border-left:4px solid #1E88E5;">
                    <div style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.3rem;">
                        <strong>{skill.name}</strong>
                        <code style="background:#e9ecef;padding:2px 8px;border-radius:10px;font-size:0.8rem;">{score_label}</code>
                        <code style="background:#e9ecef;padding:2px 8px;border-radius:10px;font-size:0.8rem;">{skill.category}</code>
                    </div>
                    <div style="color:#555;font-size:0.9rem;">{skill.description}</div>
                    <div style="margin-top:0.4rem;"><strong>匹配度:</strong> {match.match_score:.0%} | <strong>关键词:</strong> {', '.join(match.matched_keywords) if match.matched_keywords else '无'}</div>
                </div>
                """, unsafe_allow_html=True)
                with st.expander("详情"):
                    st.markdown(f"**建议操作:** {match.suggested_action}")
                    if skill.reference_urls:
                        st.markdown("**参考文档:**")
                        for url in skill.reference_urls:
                            st.markdown(f"- [{url}]({url})")
        else:
            st.info("未找到匹配的技能，请尝试其他关键词")

with tab_list:
    categories = list(stats["by_category"].keys())
    cat_filter = st.selectbox("按分类筛选", ["全部"] + categories)

    if cat_filter == "全部":
        for cat in categories:
            cat_skills = skills_engine.get_skills_by_category(cat)
            if cat_skills:
                with st.expander(f"**{cat}** ({len(cat_skills)})"):
                    for s in cat_skills:
                        st.markdown(f"- **{s.name}**: {s.description[:80]}...")
    else:
        skills = skills_engine.get_skills_by_category(cat_filter)
        for s in skills:
            with st.expander(f"**{s.name}**"):
                st.markdown(f"**分类:** {s.category}")
                st.markdown(f"**描述:** {s.description}")
                st.markdown(f"**关键词:** `{', '.join(s.keywords)}`")
                if s.reference_urls:
                    st.markdown("**文档:**")
                    for url in s.reference_urls:
                        st.markdown(f"- [{url}]({url})")

with tab_add:
    st.markdown("添加自定义技能（仅当前会话有效）")
    with st.form("add_skill_form"):
        col_a1, col_a2 = st.columns(2)
        with col_a1:
            name = st.text_input("技能名称", placeholder="例如: my-custom-skill")
        with col_a2:
            category = st.selectbox("分类", ["Development", "Operations", "Testing", "Analysis"])

        description = st.text_area(
            "描述（至少 20 个字符）",
            placeholder="描述该技能的功能和使用场景...",
            height=80,
        )
        keywords = st.text_input("关键词（逗号分隔）", placeholder="kw1, kw2, kw3")

        submitted = st.form_submit_button("添加技能", use_container_width=True)
        if submitted:
            if name and len(description) >= 20 and keywords:
                from core.skills import Skill
                kw_list = [kw.strip() for kw in keywords.split(",")]
                new_skill = Skill(
                    name=name,
                    description=description,
                    keywords=kw_list,
                    category=category,
                    confidence="LOW",
                )
                skills_engine.add_skill(new_skill)
                st.success(f"技能 '{name}' 添加成功")
            else:
                st.error("请填写所有字段，描述至少 20 个字符")
