# -*- coding: utf-8 -*-
"""代码迁移页面"""
import streamlit as st
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

st.markdown('<p class="main-header">代码迁移</p>', unsafe_allow_html=True)

# ===== Sidebar =====
with st.sidebar:
    st.markdown("## 导航")
    st.markdown("""
    - **智能助手** - 主聊天界面
    - **项目分析** - 分析 CUDA 代码
    - **代码迁移** - 当前页面
    - **知识库** - 查看迁移规则
    - **迁移报告** - 查看分析报告
    - **迁移调优** - 精度/性能调优
    - **技能库** - NPU 开发技能
    - **设置** - 配置知识库
    """)

if not st.session_state.get('analysis_result'):
    st.warning("请先分析项目（使用侧边栏「项目分析」页面）")
    st.info("导航：点击左侧边栏中的「项目分析」完成分析后，再访问此页面")
    st.stop()

analysis_result = st.session_state['analysis_result']
files_with_cuda = [f for f in analysis_result.files if f.cuda_api_calls]

if not files_with_cuda:
    st.info("所分析项目中未检测到 CUDA API")
    st.stop()

selected = st.selectbox(
    "选择文件",
    options=[f.file_path for f in files_with_cuda],
    format_func=lambda x: f"{Path(x).name} ({len(next(fr.cuda_api_calls for fr in files_with_cuda if fr.file_path == x))} 次使用)",
)

dry_run = st.checkbox("仅预览（不修改文件）", value=True)

file_analysis = next(f for f in files_with_cuda if f.file_path == selected)

try:
    with open(selected, 'r', encoding='utf-8') as f:
        original_code = f.read()
except Exception:
    original_code = "# Cannot read file"

st.markdown("#### 迁移预览")

with st.expander("原始代码"):
    st.code(original_code, language="python")

from core.migration.migration_engine import MigrationEngine
engine = MigrationEngine()
migrate_result = engine.migrate_file(selected, file_analysis, dry_run=True)

if migrate_result.changes:
    st.markdown(f"**{len(migrate_result.changes)} 项变更待应用:**")
    for change in migrate_result.changes:
        conf = change.confidence.value
        color = {"HIGH": "#28a745", "MEDIUM": "#ffc107", "LOW": "#dc3545"}.get(conf, "#6c757d")
        st.markdown(f"- `[{conf}]` **{change.rule_name}** (第 {change.line_number} 行)")
        st.code(f"- {change.original_code}\n+ {change.migrated_code}", language="python")
else:
    st.info("该文件中无可迁移变更")

if migrate_result.warnings:
    with st.expander(f"{len(migrate_result.warnings)} 个警告"):
        for w in migrate_result.warnings:
            st.markdown(f"**{w.title}**: {w.description}")
            st.markdown(f"检查项: {w.check_instructions}")

if migrate_result.unknown_apis:
    with st.expander(f"{len(migrate_result.unknown_apis)} 个 API 需要人工处理"):
        for u in migrate_result.unknown_apis:
            st.markdown(f"- `{u.original_api}` - {u.suggestion}")

st.markdown("---")

if not dry_run:
    real_result = engine.migrate_file(selected, file_analysis, dry_run=False)
    if real_result.success:
        st.success(f"迁移完成！文件已保存: `{selected}`")
        c1, c2, c3 = st.columns(3)
        with c1: st.metric("已应用", len(real_result.changes))
        with c2: st.metric("警告", len(real_result.warnings))
        with c3: st.metric("未知 API", len(real_result.unknown_apis))
    else:
        st.error(f"迁移失败: {real_result.error_message}")
else:
    st.info("取消勾选「仅预览」以执行迁移")
