# -*- coding: utf-8 -*-
"""迁移调优页面"""
import streamlit as st
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

st.markdown('<p class="main-header">迁移调优</p>', unsafe_allow_html=True)

# ===== Sidebar =====
with st.sidebar:
    st.markdown("## 导航")
    st.markdown("""
    - **智能助手** - 主聊天界面
    - **项目分析** - 分析 CUDA 代码
    - **代码迁移** - 执行迁移
    - **知识库** - 查看迁移规则
    - **迁移报告** - 查看分析报告
    - **迁移调优** - 当前页面
    - **技能库** - NPU 开发技能
    - **设置** - 配置知识库
    """)

if not st.session_state.get('analysis_result'):
    st.warning("请先完成项目分析（使用侧边栏「项目分析」页面）")
    st.info("导航：点击左侧边栏中的「项目分析」完成分析后，再访问此页面")
    st.stop()

from core.tuning import TuningAgent
from core.skills.skills_engine import get_skills_engine

project_path = st.session_state.get('project_path', '')
if not project_path:
    st.error("请先设置项目路径")
    st.stop()

# 初始化调优 Agent
tuning_agent = TuningAgent()
skills_engine = get_skills_engine()

# 调优分析
with st.spinner("正在进行迁移调优分析..."):
    tuning_report = tuning_agent.analyze_project(project_path)

# 整体评分
st.markdown("---")
score = tuning_report.overall_score
score_color = "#28a745" if score >= 70 else "#ffc107" if score >= 50 else "#dc3545"
st.markdown(f"""
<div style="display:flex;align-items:center;gap:1rem;background:#f8f9fa;padding:1rem 1.5rem;border-radius:8px;margin-bottom:1rem;">
    <span style="font-size:3rem;font-weight:bold;color:{score_color};">{score:.0f}</span>
    <div>
        <div style="font-size:1.1rem;font-weight:bold;">调优评分</div>
        <div style="color:#888;">{tuning_report.summary.get('score_label', '')} · 基于 {tuning_report.summary.get('total_files_analyzed', 0)} 个文件</div>
    </div>
</div>
""", unsafe_allow_html=True)

# 快速见效优化
if tuning_report.quick_wins:
    st.markdown("### ⚡ 快速见效优化")
    for qw in tuning_report.quick_wins:
        impact_color = {"low": "#28a745", "medium": "#ffc107", "high": "#dc3545"}.get(qw.get("risk", "low"), "#6c757d")
        st.markdown(f"""
        <div style="background:#fff;border-left:4px solid {impact_color};border-radius:6px;padding:1rem;margin-bottom:0.75rem;">
            <div style="font-weight:bold;margin-bottom:0.3rem;">{qw['title']}</div>
            <div style="color:#555;font-size:0.9rem;margin-bottom:0.3rem;">{qw['description']}</div>
            <div><span style="background:#e9ecef;padding:2px 8px;border-radius:10px;font-size:0.8rem;">预期收益: {qw['expected_gain']}</span> <span style="background:#fff3cd;padding:2px 8px;border-radius:10px;font-size:0.8rem;">难度: {qw['difficulty']}</span></div>
        </div>
        """, unsafe_allow_html=True)

# 优先级行动
if tuning_report.summary.get('priority_actions'):
    st.markdown("### 🚨 优先级行动")
    for action in tuning_report.summary['priority_actions']:
        st.markdown(f"- {action}")

st.markdown("---")

# 三个调优标签页
tab_prec, tab_perf, tab_dist = st.tabs(["🎯 精度调优", "🚀 性能调优", "🔗 分布式调优"])

# ========== 精度调优 ==========
with tab_prec:
    st.markdown("#### 精度调优 - AMP 混合精度迁移")

    if tuning_report.precision_results:
        for result in tuning_report.precision_results:
            st.markdown(f"**文件:** `{result.file_path}`")

            # AMP 模式检测
            if result.amp_mode:
                mode_map = {
                    "PYTORCH_AMP": ("检测到 PyTorch CUDA AMP", "#ffc107"),
                    "APEX_AMP": ("检测到 Apex AMP（需迁移）", "#dc3545"),
                    "TORCH_NPU_AMP": ("NPU AMP 已配置", "#28a745"),
                }
                mode_info = mode_map.get(result.amp_mode.value, ("未知模式", "#6c757d"))
                st.markdown(f"<span style='background:{mode_info[1]};padding:3px 10px;border-radius:10px;color:white;font-size:0.85rem;'>{mode_info[0]}</span>", unsafe_allow_html=True)

            # 问题列表
            if result.issues:
                st.markdown("**发现的问题:**")
                for issue in result.issues:
                    sev_color = {"high": "#dc3545", "medium": "#ffc107", "low": "#28a745"}.get(issue.get("severity", "low"), "#6c757d")
                    st.markdown(f"- <span style='color:{sev_color};font-weight:bold;'>[{issue.get('severity', '').upper()}]</span> {issue.get('suggestion', issue.get('type', ''))}", unsafe_allow_html=True)

            # 建议
            if result.suggestions:
                with st.expander("调优建议"):
                    for suggestion in result.suggestions:
                        st.markdown(f"- {suggestion}")

            # 代码模板
            if result.code_snippets:
                with st.expander("推荐代码模板"):
                    for snippet in result.code_snippets:
                        st.markdown(f"**{snippet['name']}**")
                        st.markdown(f"*{snippet['description']}*")
                        st.code(snippet['code'], language="python")
                        st.markdown("---")

            st.markdown("---")
    else:
        st.info("未在项目中检测到 AMP 相关代码，建议启用 NPU AMP 混合精度训练以提升性能")

    # 技能库推荐
    st.markdown("#### 相关技能")
    skill_matches = skills_engine.search_skills("amp 混合精度 迁移")
    if skill_matches:
        for match in skill_matches[:3]:
            st.markdown(f"""
            <div style="background:#f0f8ff;border-radius:8px;padding:0.75rem;margin-bottom:0.5rem;border-left:4px solid #1E88E5;">
                <strong>{match.skill.name}</strong>
                <div style="color:#555;font-size:0.85rem;">{match.skill.description}</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("使用技能库搜索 amp/mixed precision 获取更多帮助")

# ========== 性能调优 ==========
with tab_perf:
    st.markdown("#### 性能调优 - NPU 性能优化")

    if tuning_report.performance_results:
        for result in tuning_report.performance_results:
            st.markdown(f"**文件:** `{result.file_path}`")

            # 优化级别
            level_map = {
                "O0": ("无优化", "#dc3545"),
                "O1": ("基础优化", "#ffc107"),
                "O2": ("启用 Graph/JIT", "#28a745"),
                "O3": ("激进优化", "#1E88E5"),
            }
            level_info = level_map.get(result.optimization_level.value, ("未知", "#6c757d"))
            st.markdown(f"<span style='background:{level_info[1]};padding:3px 10px;border-radius:10px;color:white;font-size:0.85rem;'>{level_info[0]}</span> <span style='color:#888;'>优化级别</span>", unsafe_allow_html=True)

            # 性能问题
            if result.issues:
                st.markdown("**发现的问题:**")
                for issue in result.issues:
                    sev_color = {"critical": "#dc3545", "warning": "#ffc107", "info": "#28a745"}.get(issue.severity, "#6c757d")
                    st.markdown(f"- <span style='color:{sev_color};font-weight:bold;'>[{issue.severity.upper()}]</span> {issue.description}")
                    st.markdown(f"  - 建议: {issue.suggestion}")
                    if issue.expected_gain:
                        st.markdown(f"  - 预期收益: <span style='color:#28a745;'>{issue.expected_gain}</span>", unsafe_allow_html=True)

            # 推荐建议
            if result.recommendations:
                with st.expander("性能优化建议"):
                    for rec in result.recommendations[:5]:
                        st.markdown(f"- {rec}")

            st.markdown("---")

        # 优化代码模板
        with st.expander("性能优化代码模板"):
            st.code(result.optimized_code_template or """# 请先分析文件获取优化建议""", language="python")

        # Profiling 指南
        with st.expander("性能分析指南"):
            st.markdown(skills_engine.search_skills("profiling 性能分析")[0].skill.description if skills_engine.search_skills("profiling 性能分析") else "使用 npu_profiler 进行性能分析")
    else:
        st.info("未在项目中检测到明显的性能问题")

    # 技能库推荐
    st.markdown("#### 相关技能")
    perf_skills = skills_engine.search_skills("profiling 性能优化")
    if perf_skills:
        for match in perf_skills[:3]:
            st.markdown(f"""
            <div style="background:#f0f8ff;border-radius:8px;padding:0.75rem;margin-bottom:0.5rem;border-left:4px solid #1E88E5;">
                <strong>{match.skill.name}</strong>
                <div style="color:#555;font-size:0.85rem;">{match.skill.description}</div>
            </div>
            """, unsafe_allow_html=True)

# ========== 分布式调优 ==========
with tab_dist:
    st.markdown("#### 分布式调优 - NCCL 到 HCCL 迁移")

    if tuning_report.distributed_results:
        for result in tuning_report.distributed_results:
            st.markdown(f"**文件:** `{result.file_path}`")

            if result.is_distributed:
                st.markdown("✅ 检测到分布式训练配置")

            # 后端检测
            if result.backend:
                backend_map = {
                    "nccl": ("NCCL（需迁移到 HCCL）", "#dc3545"),
                    "hccl": ("HCCL（正确配置）", "#28a745"),
                    "gloo": ("Gloo（CPU 后端，性能较低）", "#ffc107"),
                }
                bk_info = backend_map.get(result.backend.value, ("未知", "#6c757d"))
                st.markdown(f"<span style='background:{bk_info[1]};padding:3px 10px;border-radius:10px;color:white;font-size:0.85rem;'>{bk_info[0]}</span>", unsafe_allow_html=True)

            # 问题
            if result.issues:
                st.markdown("**发现的问题:**")
                for issue in result.issues:
                    sev_color = {"critical": "#dc3545", "warning": "#ffc107", "info": "#28a745"}.get(issue.severity, "#6c757d")
                    st.markdown(f"- <span style='color:{sev_color};font-weight:bold;'>[{issue.severity.upper()}]</span> {issue.description}")
                    st.markdown(f"  - 建议: {issue.suggestion}")

            # 建议
            if result.suggestions:
                with st.expander("分布式训练建议"):
                    for suggestion in result.suggestions:
                        st.markdown(f"- {suggestion}")

            # HCCL 配置
            if result.backend and result.backend.value == "hccl":
                with st.expander("HCCL 启动脚本模板"):
                    st.code(result.optimized_config.get("recommended_env_vars", {}).__str__() or "NPU HCCL 配置", language="bash")

            st.markdown("---")
    else:
        st.info("未检测到分布式训练配置。如需多卡训练，请添加分布式训练代码")

    # 技能库推荐
    st.markdown("#### 相关技能")
    dist_skills = skills_engine.search_skills("hccl distributed 多卡训练")
    if dist_skills:
        for match in dist_skills[:3]:
            st.markdown(f"""
            <div style="background:#f0f8ff;border-radius:8px;padding:0.75rem;margin-bottom:0.5rem;border-left:4px solid #1E88E5;">
                <strong>{match.skill.name}</strong>
                <div style="color:#555;font-size:0.85rem;">{match.skill.description}</div>
            </div>
            """, unsafe_allow_html=True)

# 导出调优报告
st.markdown("---")
st.markdown("### 导出调优报告")
report_md = tuning_agent.generate_tuning_report_markdown(tuning_report)
st.download_button(
    label="下载调优报告",
    data=report_md,
    file_name="ascend_tuning_report.md",
    mime="text/markdown",
)
