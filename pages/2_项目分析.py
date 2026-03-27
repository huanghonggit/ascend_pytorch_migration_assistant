# -*- coding: utf-8 -*-
"""项目分析页面"""
import streamlit as st
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

st.markdown('<p class="main-header">项目分析</p>', unsafe_allow_html=True)

# ===== Sidebar =====
with st.sidebar:
    st.markdown("## 导航")
    st.markdown("""
    - **智能助手** - 主聊天界面
    - **项目分析** - 当前页面
    - **代码迁移** - 执行迁移
    - **知识库** - 查看迁移规则
    - **迁移报告** - 查看分析报告
    - **迁移调优** - 精度/性能调优
    - **技能库** - NPU 开发技能
    - **设置** - 配置知识库
    """)

# Project path input
col_path, col_btn = st.columns([4, 1])
project_path = st.session_state.get('project_path', '')

with col_path:
    path_input = st.text_input(
        "项目路径",
        value=project_path,
        placeholder="输入 PyTorch 项目文件夹路径",
    )
    if path_input != project_path:
        st.session_state['project_path'] = path_input
        if 'analysis_result' in st.session_state:
            del st.session_state['analysis_result']

with col_btn:
    st.markdown("&nbsp;")
    run_analysis = st.button("开始分析", type="primary", use_container_width=True)

# Run analysis only when button is clicked
current_path = st.session_state.get('project_path', '')
if run_analysis and current_path:
    if not Path(current_path).exists():
        st.error("项目路径不存在")
    else:
        with st.spinner("正在分析项目..."):
            from core.analyzer.python_analyzer import PyTorchAnalyzer
            analyzer = PyTorchAnalyzer()
            result = analyzer.analyze_project(current_path)
            st.session_state['analysis_result'] = result
            st.rerun()

# Show results if available
result = st.session_state.get('analysis_result')
if result:
    auto_cnt = result.auto_migratable_count
    manual_cnt = result.requires_manual_count

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class="metric-card"><div class="metric-value">{len(result.files)}</div><div class="metric-label">Python 文件</div></div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class="metric-card"><div class="metric-value">{result.total_cuda_apis}</div><div class="metric-label">CUDA API 调用</div></div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class="metric-card"><div class="metric-value" style="color:#28a745">{auto_cnt}</div><div class="metric-label">可自动迁移</div></div>
        """, unsafe_allow_html=True)
    with m4:
        st.markdown(f"""
        <div class="metric-card"><div class="metric-value" style="color:#dc3545">{manual_cnt}</div><div class="metric-label">需人工审核</div></div>
        """, unsafe_allow_html=True)

    colors = {"low": "#28a745", "medium": "#ffc107", "high": "#dc3545"}
    color = colors.get(result.complexity_score, "#6c757d")
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:1rem;background:#f8f9fa;padding:0.75rem 1rem;border-radius:8px;margin-top:0.5rem;">
        <span><strong>复杂度:</strong></span>
        <span style="color:{color};font-weight:bold;">{result.complexity_score.upper()}</span>
        <span style="color:#888;">|</span>
        <span><strong>预估工作量:</strong> {result.estimated_effort}</span>
        <span style="color:#888;">|</span>
        <span style="color:#1E88E5;">前往「代码迁移」执行迁移</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### 文件详情")

    cuda_files = [f for f in result.files if f.cuda_api_calls]

    if cuda_files:
        tabs = st.tabs([f"{Path(f.file_path).name} ({len(f.cuda_api_calls)})" for f in cuda_files])
        for tab, file_result in zip(tabs, cuda_files):
            with tab:
                st.markdown(f"**路径:** `{file_result.file_path}`")
                conf_counts = {}
                for api in file_result.cuda_api_calls:
                    conf = (api.matched_rule.confidence.value if api.matched_rule else "UNKNOWN")
                    conf_counts[conf] = conf_counts.get(conf, 0) + 1
                st.markdown(f"**可信度分布:** {conf_counts}")
                st.markdown("#### API 详情")
                for api in file_result.cuda_api_calls:
                    conf = api.matched_rule.confidence.value if api.matched_rule else "UNKNOWN"
                    conf_emoji = {"HIGH": "HIGH", "MEDIUM": "MEDIUM", "LOW": "LOW", "UNKNOWN": "UNKNOWN"}.get(conf, "UNKNOWN")
                    target = api.matched_rule.target_api if api.matched_rule else "需要人工处理"
                    st.markdown(f"- `{api.api_name}` → `{target}` [{conf_emoji}] (第 {api.line_number} 行)")
    else:
        st.info("未检测到 CUDA API 使用")

    clean_files = [f for f in result.files if not f.cuda_api_calls]
    if clean_files:
        with st.expander(f"{len(clean_files)} 个文件无 CUDA 依赖"):
            for f in clean_files:
                st.markdown(f"- `{Path(f.file_path).name}`")
elif current_path:
    st.info("点击「开始分析」扫描项目")
else:
    st.info("在上方输入项目路径并点击「开始分析」")
