# -*- coding: utf-8 -*-
"""迁移报告页面"""
import streamlit as st
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

st.markdown('<p class="main-header">迁移报告</p>', unsafe_allow_html=True)

# ===== Sidebar =====
with st.sidebar:
    st.markdown("## 导航")
    st.markdown("""
    - **智能助手** - 主聊天界面
    - **项目分析** - 分析 CUDA 代码
    - **代码迁移** - 执行迁移
    - **知识库** - 查看迁移规则
    - **迁移报告** - 当前页面
    - **迁移调优** - 精度/性能调优
    - **技能库** - NPU 开发技能
    - **设置** - 配置知识库
    """)

if not st.session_state.get('analysis_result'):
    st.warning("请先分析项目（使用侧边栏「项目分析」页面）")
    st.info("导航：点击左侧边栏中的「项目分析」完成分析后，再访问此页面")
    st.stop()

result = st.session_state['analysis_result']

r1, r2, r3, r4, r5, r6 = st.columns(6)
with r1: st.metric("文件数", len(result.files))
with r2: st.metric("CUDA API", result.total_cuda_apis)
with r3: st.metric("自动迁移", result.auto_migratable_count)
with r4: st.metric("人工审核", result.requires_manual_count)
with r5: st.metric("复杂度", result.complexity_score.upper())
with r6: st.metric("预估工作量", result.estimated_effort)

st.markdown("---")

tab_summary, tab_files, tab_markdown = st.tabs(["概览", "文件详情", "下载"])

with tab_summary:
    colors = {"low": "#28a745", "medium": "#ffc107", "high": "#dc3545"}
    color = colors.get(result.complexity_score, "#6c757d")
    st.markdown(f"""
    | 指标 | 值 |
    |--------|-------|
    | 分析的 Python 文件 | {len(result.files)} |
    | CUDA API 调用总数 | {result.total_cuda_apis} |
    | 可自动迁移 | {result.auto_migratable_count} |
    | 需人工审核 | {result.requires_manual_count} |
    | 迁移复杂度 | <span style="color:{color};font-weight:bold">{result.complexity_score.upper()}</span> |
    | 预估工作量 | {result.estimated_effort} |
    """, unsafe_allow_html=True)

with tab_files:
    for f in result.files:
        status = "[clean]" if not f.cuda_api_calls else f"[{len(f.cuda_api_calls)} APIs]"
        conf_map = {}
        for api in f.cuda_api_calls:
            c = (api.matched_rule.confidence.value if api.matched_rule else "UNKNOWN")
            conf_map[c] = conf_map.get(c, 0) + 1
        conf_str = " | ".join(f"{k}:{v}" for k, v in conf_map.items())
        st.markdown(f"- {status} `{Path(f.file_path).name}` {conf_str}")

with tab_markdown:
    from core.migration.migration_engine import MigrationEngine
    engine = MigrationEngine()
    report = engine.generate_migration_report(result, [])
    st.markdown("#### Markdown 报告")
    st.markdown(report)
    st.download_button(
        label="下载报告",
        data=report,
        file_name="ascend_migration_report.md",
        mime="text/markdown",
    )
