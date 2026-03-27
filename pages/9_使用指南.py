# -*- coding: utf-8 -*-
"""使用指南页面"""
import streamlit as st

st.markdown('<p class="main-header">使用指南</p>', unsafe_allow_html=True)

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

# ===== Main Content =====

st.markdown("""
## 昇腾 PyTorch 迁移助手使用指南

本工具帮助将 PyTorch CUDA 代码迁移到昇腾 NPU 平台，提供精准的 API 映射和迁移建议。
""")

st.markdown("---")

row1_col1, row1_col2 = st.columns(2)
with row1_col1:
    st.markdown("""
    ### 1. 项目分析

    输入 PyTorch 项目路径，系统自动扫描所有 Python 文件，检测 CUDA API 使用情况，
    并评估迁移复杂度。

    **使用方法：** 在「项目分析」页面输入项目路径，点击「开始分析」。
    """)

with row1_col2:
    st.markdown("""
    ### 2. 代码迁移

    基于分析结果，对每个文件进行 CUDA → NPU 代码迁移。
    支持预览模式，可查看每项变更后再决定是否应用。

    **使用方法：** 在「代码迁移」页面选择文件，预览变更，确认无误后取消勾选「仅预览」执行迁移。
    """)

row2_col1, row2_col2 = st.columns(2)
with row2_col1:
    st.markdown("""
    ### 3. 迁移调优

    迁移完成后，对代码进行 AMP 混合精度、性能优化和分布式训练三个维度的调优评估。

    **使用方法：** 在「迁移调优」页面查看调优评分和优化建议。
    """)

with row2_col2:
    st.markdown("""
    ### 4. 迁移报告

    查看完整的迁移分析报告，包括文件统计、API 统计、可信度分布等。

    **使用方法：** 在「迁移报告」页面概览统计数据，下载 Markdown 格式报告。
    """)

st.markdown("---")

st.markdown("### 核心原则")

st.markdown("""
**准确优先** —— 每条迁移规则均来源于昇腾官方文档，附有可信度等级标注。

| 可信度 | 含义 | 处理方式 |
|--------|------|---------|
| **HIGH** | 官方确认的等价映射 | 自动应用 |
| **MEDIUM** | 官方标注需注意的行为差异 | 需人工确认后应用 |
| **LOW** | 行为可能存在差异 | 仅提供建议，需人工审核 |
""")

st.markdown("---")

st.markdown("### 常用快捷操作")

st.markdown("""
在「智能助手」页面，可以直接用自然语言描述需求，例如：

- `帮我分析 test_samples 目录`
- `torch.cuda.amp 如何迁移到 NPU？`
- `帮我调优 test_samples 的性能`
- `查询所有关于 AMP 的迁移规则`
- `为什么推荐使用 HCCL 而不是 NCCL？`
""")

st.markdown("---")
st.markdown("### 版本信息")
st.markdown("""
**昇腾 PyTorch 迁移助手** v1.3.0

参考文档:
- [昇腾 PyTorch 适配指南](https://www.hiascend.com/developer/software/ai-frameworks/pytorch)
- [昇腾 PyTorch 扩展 7.3.0](https://www.hiascend.com/document/detail/zh/Pytorch/730/productoverview/docs/zh/overview/product_overview.html)
- [awesome-ascend-skills](https://github.com/ascend-ai-coding/awesome-ascend-skills)
""")
