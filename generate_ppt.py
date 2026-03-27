# -*- coding: utf-8 -*-
"""
Ascend PyTorch Migration Assistant - PowerPoint Generator
Generates a comprehensive PPT presentation about PyTorch CUDA to Ascend NPU migration.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# Color scheme
PRIMARY_BLUE = RGBColor(30, 84, 197)
DARK_BLUE = RGBColor(20, 60, 140)
GREEN = RGBColor(0, 150, 100)
ORANGE = RGBColor(200, 100, 50)
PURPLE = RGBColor(100, 100, 160)
WHITE = RGBColor(255, 255, 255)
LIGHT_BLUE = RGBColor(220, 235, 250)
DARK_GRAY = RGBColor(50, 50, 50)
LIGHT_GRAY = RGBColor(240, 240, 240)


def add_text_box(slide, left, top, width, height, text, font_size=14,
                 bold=False, color=DARK_GRAY, align=PP_ALIGN.LEFT,
                 font_name="Microsoft YaHei"):
    """Add a text box to the slide."""
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = color
    p.font.name = font_name
    p.alignment = align
    return txBox


def add_blue_header_bar(slide, prs):
    """Add a blue header bar at the top of the slide."""
    width = prs.slide_width
    header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        width, Inches(0.8)
    )
    header.fill.solid()
    header.fill.fore_color.rgb = PRIMARY_BLUE
    header.line.fill.background()


def add_section_divider(slide, section_num, title, prs):
    """Add a section divider slide."""
    width = prs.slide_width
    height = prs.slide_height

    # Full slide dark blue background
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        width, height
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = DARK_BLUE
    bg.line.fill.background()

    # Section number
    add_text_box(slide, 0.8, 2.5, 2, 1, section_num,
                 font_size=60, bold=True, color=WHITE,
                 align=PP_ALIGN.LEFT)

    # Section title
    add_text_box(slide, 0.8, 3.5, 8, 1, title,
                 font_size=36, bold=True, color=WHITE,
                 align=PP_ALIGN.LEFT)


def add_two_column_content(slide, left_title, left_items, right_title, right_items,
                           prs, header_color=PRIMARY_BLUE):
    """Add a two-column content slide with headers."""
    add_blue_header_bar(slide, prs)

    # Left column title
    left_title_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.3), Inches(1.0),
        Inches(4.5), Inches(0.5)
    )
    left_title_box.fill.solid()
    left_title_box.fill.fore_color.rgb = header_color
    left_title_box.line.fill.background()
    tf = left_title_box.text_frame
    tf.paragraphs[0].text = left_title
    tf.paragraphs[0].font.size = Pt(16)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Right column title
    right_title_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(5.2), Inches(1.0),
        Inches(4.5), Inches(0.5)
    )
    right_title_box.fill.solid()
    right_title_box.fill.fore_color.rgb = header_color
    right_title_box.line.fill.background()
    tf = right_title_box.text_frame
    tf.paragraphs[0].text = right_title
    tf.paragraphs[0].font.size = Pt(16)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Left column items
    y_pos = 1.7
    for item in left_items:
        add_text_box(slide, 0.5, y_pos, 4.3, 0.4, f"  {item}",
                     font_size=12, color=DARK_GRAY)
        y_pos += 0.5

    # Right column items
    y_pos = 1.7
    for item in right_items:
        add_text_box(slide, 5.4, y_pos, 4.3, 0.4, f"  {item}",
                     font_size=12, color=DARK_GRAY)
        y_pos += 0.5


def create_presentation():
    """Create the PowerPoint presentation."""
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # ==================== Slide 1: Title Slide ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Full slide background
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        Inches(10), Inches(7.5)
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = PRIMARY_BLUE
    bg.line.fill.background()

    # Title
    add_text_box(slide, 0.5, 2.5, 9, 1.5,
                 "昇腾 PyTorch 迁移助手",
                 font_size=54, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER)

    # Subtitle
    add_text_box(slide, 0.5, 4.2, 9, 0.8,
                 "PyTorch CUDA 到 Ascend NPU 智能迁移解决方案 | v1.3.0",
                 font_size=20, bold=False, color=WHITE,
                 align=PP_ALIGN.CENTER)

    # Decorative line
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(3), Inches(4.0),
        Inches(4), Inches(0.05)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = WHITE
    line.line.fill.background()

    # ==================== Slide 2: Table of Contents ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "目录 CONTENTS",
                 font_size=24, bold=True, color=WHITE)

    toc_items = [
        ("01", "业务背景介绍", "背景、挑战与定位"),
        ("02", "解决方案概要设计", "设计原则与架构"),
        ("03", "核心功能展示", "迁移能力与交互"),
        ("04", "技术架构详解", "ReAct流程与策略"),
        ("05", "部署与应用指南", "部署模式与工作流"),
        ("06", "应用效果", "效果与适用场景"),
    ]

    y_pos = 1.2
    for num, title, desc in toc_items:
        # Number box
        num_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.5), Inches(y_pos),
            Inches(0.7), Inches(0.6)
        )
        num_box.fill.solid()
        num_box.fill.fore_color.rgb = PRIMARY_BLUE
        num_box.line.fill.background()
        tf = num_box.text_frame
        tf.paragraphs[0].text = num
        tf.paragraphs[0].font.size = Pt(18)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Title and description
        add_text_box(slide, 1.4, y_pos, 4, 0.35, title,
                     font_size=16, bold=True, color=DARK_GRAY)
        add_text_box(slide, 1.4, y_pos + 0.35, 4, 0.3, desc,
                     font_size=11, color=DARK_GRAY)

        y_pos += 1.0

    # ==================== Slide 3: Section Divider - 01 ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_section_divider(slide, "01", "业务背景介绍", prs)

    # ==================== Slide 4: Business Background ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "业务背景",
                 font_size=24, bold=True, color=WHITE)

    background_content = [
        "昇腾NPU生态快速发展，需要将大量PyTorch CUDA训练代码迁移到Ascend NPU平台",
        "传统人工迁移方式效率低下，需要专业人员逐行修改代码",
        "CUDA与NPU API差异大，迁移规则复杂且分散",
        "缺乏自动化工具支持，迁移成本高、周期长",
        "社区对PyTorch NPU迁移工具有强烈需求"
    ]

    y_pos = 1.2
    for i, item in enumerate(background_content):
        # Content box with alternating background
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.5), Inches(y_pos),
            Inches(9), Inches(0.7)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT_BLUE if i % 2 == 0 else WHITE
        box.line.color.rgb = PRIMARY_BLUE

        add_text_box(slide, 0.7, y_pos + 0.15, 8.6, 0.4,
                     f"{i + 1}. {item}",
                     font_size=14, color=DARK_GRAY)
        y_pos += 0.9

    # ==================== Slide 5: Challenges ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "面临的挑战",
                 font_size=24, bold=True, color=WHITE)

    challenges = [
        ("API差异大", "CUDA API与NPU API在函数签名、参数含义上存在差异"),
        ("依赖关系复杂", "代码中的device、stream、memory等操作相互依赖"),
        ("语义理解难", "部分API行为不完全一致，需要理解业务语义"),
        ("知识分散", "迁移规则分散在官方文档、社区讨论中"),
        ("测试验证难", "需要对比迁移前后的计算结果一致性"),
    ]

    y_pos = 1.1
    for title, desc in challenges:
        # Challenge title box
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.5), Inches(y_pos),
            Inches(2), Inches(0.5)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = ORANGE
        box.line.fill.background()
        tf = box.text_frame
        tf.paragraphs[0].text = title
        tf.paragraphs[0].font.size = Pt(12)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Description
        add_text_box(slide, 2.7, y_pos + 0.1, 6.8, 0.4, desc,
                     font_size=12, color=DARK_GRAY)
        y_pos += 0.75

    # ==================== Slide 6: Solution Positioning ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "解决方案定位",
                 font_size=24, bold=True, color=WHITE)

    positioning_content = [
        ("目标", "为PyTorch CUDA代码提供自动化、智能化迁移到Ascend NPU的解决方案"),
        ("范围", "覆盖PyTorch训练场景的常见CUDA API迁移需求"),
        ("方式", "基于LLM Agent的智能分析、规则匹配与代码转换"),
        ("价值", "降低迁移门槛，提升迁移效率，保证迁移质量"),
    ]

    y_pos = 1.2
    for title, desc in positioning_content:
        # Title box
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.5), Inches(y_pos),
            Inches(1.5), Inches(0.6)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = PRIMARY_BLUE
        box.line.fill.background()
        tf = box.text_frame
        tf.paragraphs[0].text = title
        tf.paragraphs[0].font.size = Pt(14)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Description
        add_text_box(slide, 2.2, y_pos + 0.1, 7.3, 0.4, desc,
                     font_size=13, color=DARK_GRAY)
        y_pos += 0.85

    # ==================== Slide 7: Section Divider - 02 ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_section_divider(slide, "02", "解决方案概要设计", prs)

    # ==================== Slide 8: Design Principles ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "设计原则",
                 font_size=24, bold=True, color=WHITE)

    principles = [
        ("智能化优先", "充分利用LLM能力进行语义理解和上下文分析"),
        ("规则驱动", "沉淀专家知识为可维护的规则库，保证准确性"),
        ("可解释性", "每条迁移建议都有依据，支持用户审核确认"),
        ("渐进式迁移", "支持分模块迁移，降低风险，便于调试"),
        ("本地优先", "支持离线使用，保护用户代码隐私安全"),
    ]

    y_pos = 1.1
    for i, (title, desc) in enumerate(principles):
        # Number circle
        circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(0.5), Inches(y_pos),
            Inches(0.5), Inches(0.5)
        )
        circle.fill.solid()
        circle.fill.fore_color.rgb = PRIMARY_BLUE
        circle.line.fill.background()
        tf = circle.text_frame
        tf.paragraphs[0].text = str(i + 1)
        tf.paragraphs[0].font.size = Pt(16)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Title
        add_text_box(slide, 1.2, y_pos, 2.5, 0.35, title,
                     font_size=14, bold=True, color=PRIMARY_BLUE)

        # Description
        add_text_box(slide, 1.2, y_pos + 0.35, 8.3, 0.35, desc,
                     font_size=12, color=DARK_GRAY)

        y_pos += 0.9

    # ==================== Slide 9: Core Capabilities Two-Column ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "核心能力",
                 font_size=24, bold=True, color=WHITE)

    add_two_column_content(
        slide,
        "智能分析能力",
        [
            "代码静态分析：解析AST获取代码结构",
            "API识别检测：自动识别CUDA API调用",
            "上下文感知：考虑模块级、文件级上下文",
            "冲突检测：识别潜在的迁移冲突",
        ],
        "迁移转换能力",
        [
            "API自动映射：CUDA到NPU API转换",
            "参数适配调整：处理参数差异和默认值",
            "导入语句修改：torch.npu替换torch.cuda",
            "结果校验对比：验证迁移正确性",
        ],
        prs,
        header_color=PRIMARY_BLUE
    )

    # ==================== Slide 10: System Architecture Diagram ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "系统架构图",
                 font_size=24, bold=True, color=WHITE)

    # Layer 4: User Interface
    layer4_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(1.1),
        Inches(9), Inches(0.8)
    )
    layer4_box.fill.solid()
    layer4_box.fill.fore_color.rgb = PRIMARY_BLUE
    layer4_box.line.fill.background()
    tf = layer4_box.text_frame
    tf.paragraphs[0].text = "用户界面层 (Web UI / CLI)"
    tf.paragraphs[0].font.size = Pt(16)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Arrow down
    arrow1 = slide.shapes.add_shape(
        MSO_SHAPE.DOWN_ARROW,
        Inches(4.7), Inches(1.95),
        Inches(0.6), Inches(0.4)
    )
    arrow1.fill.solid()
    arrow1.fill.fore_color.rgb = DARK_GRAY
    arrow1.line.fill.background()

    # Layer 3: LLM Agent
    layer3_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(2.4),
        Inches(9), Inches(0.8)
    )
    layer3_box.fill.solid()
    layer3_box.fill.fore_color.rgb = GREEN
    layer3_box.line.fill.background()
    tf = layer3_box.text_frame
    tf.paragraphs[0].text = "LLM Agent 层 (ReAct / Tool Call)"
    tf.paragraphs[0].font.size = Pt(16)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Arrow down
    arrow2 = slide.shapes.add_shape(
        MSO_SHAPE.DOWN_ARROW,
        Inches(4.7), Inches(3.25),
        Inches(0.6), Inches(0.4)
    )
    arrow2.fill.solid()
    arrow2.fill.fore_color.rgb = DARK_GRAY
    arrow2.line.fill.background()

    # Layer 2: Tools
    layer2_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(3.7),
        Inches(9), Inches(0.8)
    )
    layer2_box.fill.solid()
    layer2_box.fill.fore_color.rgb = ORANGE
    layer2_box.line.fill.background()
    tf = layer2_box.text_frame
    tf.paragraphs[0].text = "工具层 (代码分析 / 规则匹配 / 代码生成)"
    tf.paragraphs[0].font.size = Pt(16)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Arrow down
    arrow3 = slide.shapes.add_shape(
        MSO_SHAPE.DOWN_ARROW,
        Inches(4.7), Inches(4.55),
        Inches(0.6), Inches(0.4)
    )
    arrow3.fill.solid()
    arrow3.fill.fore_color.rgb = DARK_GRAY
    arrow3.line.fill.background()

    # Layer 1: Core Modules
    layer1_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(5.0),
        Inches(9), Inches(0.8)
    )
    layer1_box.fill.solid()
    layer1_box.fill.fore_color.rgb = PURPLE
    layer1_box.line.fill.background()
    tf = layer1_box.text_frame
    tf.paragraphs[0].text = "核心模块层 (知识库 / 规则引擎 / 迁移引擎)"
    tf.paragraphs[0].font.size = Pt(16)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Legend
    legend_y = 6.2
    legend_items = [
        (PRIMARY_BLUE, "用户接口"),
        (GREEN, "Agent层"),
        (ORANGE, "工具层"),
        (PURPLE, "核心模块"),
    ]
    for i, (color, label) in enumerate(legend_items):
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.5 + i * 2.4), Inches(legend_y),
            Inches(0.3), Inches(0.25)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = color
        box.line.fill.background()
        add_text_box(slide, 0.85 + i * 2.4, legend_y - 0.05, 2, 0.3,
                     label, font_size=10, color=DARK_GRAY)

    # ==================== Slide 11: Rules Table ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "迁移规则概览",
                 font_size=24, bold=True, color=WHITE)

    # Table
    rows, cols = 6, 4
    table = slide.shapes.add_table(rows, cols, Inches(0.5), Inches(1.1),
                                   Inches(9), Inches(5.5)).table

    # Set column widths
    table.columns[0].width = Inches(2.5)
    table.columns[1].width = Inches(2.5)
    table.columns[2].width = Inches(2.0)
    table.columns[3].width = Inches(2.0)

    # Header row
    headers = ["规则类别", "说明", "覆盖度", "优先级"]
    for i, header in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = header
        cell.fill.solid()
        cell.fill.fore_color.rgb = PRIMARY_BLUE
        p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

    # Data rows
    data = [
        ("CUDA Memory API", "显存分配/拷贝/管理", "95%", "高"),
        ("CUDA Stream API", "流式编程/同步原语", "90%", "高"),
        ("CUDA AMP API", "自动混合精度", "85%", "中"),
        ("CUDA Dist API", "分布式训练", "80%", "中"),
        ("其他 API", "其他CUDA扩展", "70%", "低"),
    ]

    for row_idx, row_data in enumerate(data):
        for col_idx, value in enumerate(row_data):
            cell = table.cell(row_idx + 1, col_idx)
            cell.text = value
            # Alternating row colors
            if row_idx % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = LIGHT_BLUE
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(11)
            p.font.color.rgb = DARK_GRAY
            p.alignment = PP_ALIGN.CENTER

    # ==================== Slide 12: Section Divider - 03 ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_section_divider(slide, "03", "核心功能展示", prs)

    # ==================== Slide 13: Feature Overview Two-Column ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "功能概览",
                 font_size=24, bold=True, color=WHITE)

    add_two_column_content(
        slide,
        "智能分析功能",
        [
            "代码静态分析：解析AST获取代码结构",
            "依赖关系分析：识别CUDA API调用链",
            "上下文提取：获取模块、函数级上下文",
            "相似代码检索：基于语义查找参考案例",
        ],
        "迁移转换功能",
        [
            "API自动映射：CUDA到NPU API转换",
            "参数适配调整：处理参数差异和默认值",
            "导入语句修改：torch.npu替换torch.cuda",
            "结果校验对比：验证迁移正确性",
        ],
        prs,
        header_color=GREEN
    )

    # ==================== Slide 14: LLM Agent Interaction ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "LLM Agent 交互流程",
                 font_size=24, bold=True, color=WHITE)

    steps = [
        ("1. 输入", "用户提交PyTorch CUDA代码"),
        ("2. 分析", "Agent解析代码结构，识别CUDA API"),
        ("3. 规划", "制定迁移策略和步骤"),
        ("4. 执行", "调用工具执行迁移，生成NPU代码"),
        ("5. 验证", "检查迁移结果，给出修改建议"),
        ("6. 输出", "返回迁移后代码及变更说明"),
    ]

    # Flow diagram
    for i, (step, desc) in enumerate(steps):
        x_pos = 0.3 + (i % 3) * 3.2
        y_pos = 1.2 + (i // 3) * 2.0

        # Step box
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos), Inches(y_pos),
            Inches(2.8), Inches(0.6)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = GREEN
        box.line.fill.background()
        tf = box.text_frame
        tf.paragraphs[0].text = step
        tf.paragraphs[0].font.size = Pt(13)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Description
        add_text_box(slide, x_pos, y_pos + 0.7, 2.8, 0.8, desc,
                     font_size=11, color=DARK_GRAY, align=PP_ALIGN.CENTER)

        # Arrow (except last)
        if i < 5:
            if i == 2:
                # Down arrow for first row to second row
                arrow = slide.shapes.add_shape(
                    MSO_SHAPE.DOWN_ARROW,
                    Inches(x_pos + 1.2), Inches(y_pos + 1.6),
                    Inches(0.4), Inches(0.3)
                )
            else:
                # Right arrow
                arrow = slide.shapes.add_shape(
                    MSO_SHAPE.RIGHT_ARROW,
                    Inches(x_pos + 2.85), Inches(y_pos + 0.2),
                    Inches(0.3), Inches(0.25)
                )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = PRIMARY_BLUE
            arrow.line.fill.background()

    # ==================== Slide 15: Three-Dimensional Tuning ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "三维调优能力",
                 font_size=24, bold=True, color=WHITE)

    dimensions = [
        ("精度维度", "保证迁移后计算精度与原代码一致",
         ["数值精度对比分析", "误差范围检测", "精度损失告警"]),
        ("性能维度", "优化迁移后代码在NPU上的性能",
         ["内存布局优化", "算子融合建议", "并行度调整"]),
        ("兼容性维度", "确保代码在不同NPU环境兼容",
         ["环境检测适配", "版本兼容性处理", "API差异兼容"]),
    ]

    for i, (title, subtitle, items) in enumerate(dimensions):
        x_pos = 0.4 + i * 3.15

        # Main box
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos), Inches(1.1),
            Inches(3.0), Inches(5.5)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT_BLUE if i % 2 == 0 else WHITE
        box.line.color.rgb = PRIMARY_BLUE

        # Title
        title_box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos + 0.1), Inches(1.2),
            Inches(2.8), Inches(0.5)
        )
        title_box.fill.solid()
        title_box.fill.fore_color.rgb = [PRIMARY_BLUE, GREEN, ORANGE][i]
        title_box.line.fill.background()
        tf = title_box.text_frame
        tf.paragraphs[0].text = title
        tf.paragraphs[0].font.size = Pt(14)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Subtitle
        add_text_box(slide, x_pos + 0.1, 1.85, 2.8, 0.8,
                     subtitle, font_size=10, color=DARK_GRAY, align=PP_ALIGN.CENTER)

        # Items
        y_pos = 2.7
        for item in items:
            add_text_box(slide, x_pos + 0.2, y_pos, 2.6, 0.5,
                         f"  {item}", font_size=11, color=DARK_GRAY)
            y_pos += 0.7

    # ==================== Slide 16: Section Divider - 04 ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_section_divider(slide, "04", "技术架构详解", prs)

    # ==================== Slide 17: Tech Stack Table ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "技术栈一览",
                 font_size=24, bold=True, color=WHITE)

    # Table
    rows, cols = 6, 3
    table = slide.shapes.add_table(rows, cols, Inches(0.5), Inches(1.1),
                                   Inches(9), Inches(5.5)).table

    table.columns[0].width = Inches(3)
    table.columns[1].width = Inches(3)
    table.columns[2].width = Inches(3)

    headers = ["层级", "技术组件", "说明"]
    for i, header in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = header
        cell.fill.solid()
        cell.fill.fore_color.rgb = PRIMARY_BLUE
        p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

    data = [
        ("前端界面", "Streamlit Web UI", "交互式Web应用"),
        ("命令行", "CLI Tool", "命令行批量处理"),
        ("LLM集成", "OpenAI / 本地LLM", "语义理解和代码生成"),
        ("代码分析", "AST / PyTree", "静态代码结构分析"),
        ("规则存储", "YAML / JSON", "迁移规则持久化"),
    ]

    for row_idx, row_data in enumerate(data):
        for col_idx, value in enumerate(row_data):
            cell = table.cell(row_idx + 1, col_idx)
            cell.text = value
            if row_idx % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = LIGHT_BLUE
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(11)
            p.font.color.rgb = DARK_GRAY
            p.alignment = PP_ALIGN.CENTER

    # ==================== Slide 18: ReAct Execution Flow ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "ReAct 执行流程",
                 font_size=24, bold=True, color=WHITE)

    # Flow visualization
    flow_steps = [
        ("Thought", "思考下一步行动", PRIMARY_BLUE),
        ("Action", "执行工具操作", GREEN),
        ("Observation", "观察执行结果", ORANGE),
        ("Thought", "基于结果思考", PRIMARY_BLUE),
        ("Action", "调用下一工具", GREEN),
    ]

    for i, (step, desc, color) in enumerate(flow_steps):
        x_pos = 0.4 + i * 1.9

        # Step box
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos), Inches(1.5),
            Inches(1.7), Inches(0.7)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = color
        box.line.fill.background()
        tf = box.text_frame
        tf.paragraphs[0].text = step
        tf.paragraphs[0].font.size = Pt(12)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Description
        add_text_box(slide, x_pos, 2.3, 1.7, 0.5,
                     desc, font_size=10, color=DARK_GRAY, align=PP_ALIGN.CENTER)

        # Arrow
        if i < len(flow_steps) - 1:
            arrow = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW,
                Inches(x_pos + 1.75), Inches(1.7),
                Inches(0.15), Inches(0.2)
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = DARK_GRAY
            arrow.line.fill.background()

    # Description boxes below
    desc_items = [
        ("Thought阶段", "分析代码上下文，决定需要调用的工具"),
        ("Action阶段", "执行代码分析、规则匹配等工具操作"),
        ("Observation阶段", "获取工具返回结果，更新执行状态"),
        ("循环执行", "重复Thought->Action->Observation直到完成"),
    ]

    y_pos = 3.2
    for title, desc in desc_items:
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.4), Inches(y_pos),
            Inches(2.2), Inches(0.5)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = PRIMARY_BLUE
        box.line.fill.background()
        tf = box.text_frame
        tf.paragraphs[0].text = title
        tf.paragraphs[0].font.size = Pt(11)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        add_text_box(slide, 2.8, y_pos + 0.1, 6.8, 0.35,
                     desc, font_size=11, color=DARK_GRAY)
        y_pos += 0.75

    # ==================== Slide 19: Confidence Level Strategy ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "置信度分级策略",
                 font_size=24, bold=True, color=WHITE)

    levels = [
        ("高置信度 (>90%)", GREEN, [
            "精确API映射（一对一替换）",
            "标准参数转换（类型/范围检查）",
            "知识库中已验证的规则",
        ]),
        ("中置信度 (60%-90%)", ORANGE, [
            "语义相似API映射",
            "需要参数调整的转换",
            "上下文依赖的迁移",
        ]),
        ("低置信度 (<60%)", RGBColor(180, 80, 80), [
            "复杂语义转换",
            "需要人工判断的迁移",
            "缺乏明确规则的场景",
        ]),
    ]

    y_pos = 1.2
    for title, color, items in levels:
        # Level indicator
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.4), Inches(y_pos),
            Inches(2.5), Inches(0.5)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = color
        box.line.fill.background()
        tf = box.text_frame
        tf.paragraphs[0].text = title
        tf.paragraphs[0].font.size = Pt(12)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Items
        x_offset = 3.1
        for item in items:
            add_text_box(slide, x_offset, y_pos + 0.1, 2.2, 0.4,
                         f"  {item}", font_size=10, color=DARK_GRAY)
            x_offset += 2.3

        y_pos += 0.9

    # Strategy note
    strategy_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.4), Inches(4.5),
        Inches(9.2), Inches(1.5)
    )
    strategy_box.fill.solid()
    strategy_box.fill.fore_color.rgb = LIGHT_BLUE
    strategy_box.line.color.rgb = PRIMARY_BLUE

    add_text_box(slide, 0.6, 4.6, 8.8, 0.4,
                 "处理策略", font_size=13, bold=True, color=PRIMARY_BLUE)
    add_text_box(slide, 0.6, 5.0, 8.8, 0.9,
                 "高置信度：自动执行迁移\n"
                 "中置信度：提示用户确认后执行\n"
                 "低置信度：仅提供建议，人工决策",
                 font_size=11, color=DARK_GRAY)

    # ==================== Slide 20: Section Divider - 05 ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_section_divider(slide, "05", "部署与应用指南", prs)

    # ==================== Slide 21: Deployment Modes Two-Column ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "部署模式",
                 font_size=24, bold=True, color=WHITE)

    add_two_column_content(
        slide,
        "本地部署模式",
        [
            "完整安装：pip install 全功能版本",
            "知识库同步：自动下载最新规则库",
            "离线使用：无需网络连接LLM服务",
            "隐私保护：代码不离开本地环境",
        ],
        "云端部署模式",
        [
            "API服务：提供RESTful接口",
            "LLM集成：对接云端大模型服务",
            "集群部署：支持大规模并发任务",
            "集中管理：统一管理迁移历史",
        ],
        prs,
        header_color=PRIMARY_BLUE
    )

    # ==================== Slide 22: Typical Workflow ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "典型工作流程",
                 font_size=24, bold=True, color=WHITE)

    workflow_steps = [
        ("1. 准备代码", "准备待迁移的PyTorch CUDA代码"),
        ("2. 配置环境", "安装依赖，配置LLM API"),
        ("3. 执行迁移", "运行迁移命令，自动分析并转换"),
        ("4. 审核结果", "查看迁移报告，审核修改建议"),
        ("5. 测试验证", "在NPU环境测试迁移后代码"),
        ("6. 优化迭代", "根据测试结果调整和优化"),
    ]

    for i, (step, desc) in enumerate(workflow_steps):
        row = i // 3
        col = i % 3
        x_pos = 0.4 + col * 3.2
        y_pos = 1.2 + row * 2.5

        # Step number
        circle = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(x_pos), Inches(y_pos),
            Inches(0.6), Inches(0.6)
        )
        circle.fill.solid()
        circle.fill.fore_color.rgb = PRIMARY_BLUE
        circle.line.fill.background()
        tf = circle.text_frame
        tf.paragraphs[0].text = str(i + 1)
        tf.paragraphs[0].font.size = Pt(18)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Step title
        add_text_box(slide, x_pos + 0.7, y_pos + 0.1, 2.4, 0.4,
                     step, font_size=13, bold=True, color=PRIMARY_BLUE)

        # Description
        add_text_box(slide, x_pos + 0.7, y_pos + 0.5, 2.4, 0.8,
                     desc, font_size=10, color=DARK_GRAY)

        # Arrow (not for last in row or last item)
        if i < len(workflow_steps) - 1:
            if col < 2:
                arrow = slide.shapes.add_shape(
                    MSO_SHAPE.RIGHT_ARROW,
                    Inches(x_pos + 3.0), Inches(y_pos + 0.15),
                    Inches(0.2), Inches(0.25)
                )
            else:
                arrow = slide.shapes.add_shape(
                    MSO_SHAPE.DOWN_ARROW,
                    Inches(x_pos + 0.1), Inches(y_pos + 1.7),
                    Inches(0.4), Inches(0.25)
                )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = PRIMARY_BLUE
            arrow.line.fill.background()

    # ==================== Slide 23: LLM API Configuration Guide ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "LLM API 配置指南",
                 font_size=24, bold=True, color=WHITE)

    config_items = [
        ("OpenAI API", "配置 API Key，支持 GPT-4/3.5 系列模型"),
        ("本地LLM", "对接 Ollama / vLLM，本地部署模型"),
        ("昇腾LLM", "对接华为昇腾AI云服务"),
        ("API配置", "config.yaml 中配置 endpoint、model、api_key"),
    ]

    y_pos = 1.2
    for i, (title, desc) in enumerate(config_items):
        # Title box
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.4), Inches(y_pos),
            Inches(2.5), Inches(0.6)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = GREEN
        box.line.fill.background()
        tf = box.text_frame
        tf.paragraphs[0].text = title
        tf.paragraphs[0].font.size = Pt(13)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Description
        add_text_box(slide, 3.1, y_pos + 0.15, 6.5, 0.4,
                     desc, font_size=12, color=DARK_GRAY)

        y_pos += 0.85

    # Code example box
    code_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.4), Inches(4.7),
        Inches(9.2), Inches(1.8)
    )
    code_box.fill.solid()
    code_box.fill.fore_color.rgb = RGBColor(40, 44, 52)  # Dark background
    code_box.line.fill.background()

    code_content = (
        "# config.yaml\n"
        "llm:\n"
        "  provider: openai  # openai / local / ascend\n"
        "  model: gpt-4\n"
        "  api_key: your-api-key\n"
        "  temperature: 0.1"
    )
    add_text_box(slide, 0.6, 4.85, 8.8, 1.5,
                 code_content, font_size=11, color=RGBColor(171, 178, 191),
                 font_name="Consolas")

    # ==================== Slide 24: Section Divider - 06 ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_section_divider(slide, "06", "应用效果", prs)

    # ==================== Slide 25: Expected Effects Table ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "预期效果",
                 font_size=24, bold=True, color=WHITE)

    # Table
    rows, cols = 5, 3
    table = slide.shapes.add_table(rows, cols, Inches(0.5), Inches(1.1),
                                   Inches(9), Inches(5.5)).table

    table.columns[0].width = Inches(3)
    table.columns[1].width = Inches(3)
    table.columns[2].width = Inches(3)

    headers = ["指标", "传统方式", "使用本工具"]
    for i, header in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = header
        cell.fill.solid()
        cell.fill.fore_color.rgb = PRIMARY_BLUE
        p = cell.text_frame.paragraphs[0]
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER

    data = [
        ("迁移效率", "1-2周/模块", "1-2天/模块"),
        ("人力成本", "需要专业CUDA开发", "普通开发者即可"),
        ("准确率", "70-80%", "90%+"),
        ("代码可维护性", "依赖人工经验", "规则化、可追溯"),
    ]

    for row_idx, row_data in enumerate(data):
        for col_idx, value in enumerate(row_data):
            cell = table.cell(row_idx + 1, col_idx)
            cell.text = value
            if row_idx % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = LIGHT_BLUE
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(12)
            p.font.color.rgb = DARK_GRAY
            p.alignment = PP_ALIGN.CENTER

    # Highlight improvement
    highlight_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.5), Inches(5.5),
        Inches(9), Inches(1.0)
    )
    highlight_box.fill.solid()
    highlight_box.fill.fore_color.rgb = GREEN
    highlight_box.line.fill.background()
    tf = highlight_box.text_frame
    tf.paragraphs[0].text = "预计综合效率提升 5-10 倍"
    tf.paragraphs[0].font.size = Pt(18)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # ==================== Slide 26: Applicable Scenarios ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "适用场景",
                 font_size=24, bold=True, color=WHITE)

    scenarios = [
        ("CV训练任务", "图像分类、目标检测、语义分割等", PRIMARY_BLUE),
        ("NLP训练任务", "Transformer、LLM预训练与微调", GREEN),
        ("推荐系统", "Embedding计算、排序模型迁移", ORANGE),
        ("强化学习", "Agent训练、分布式RL场景", PURPLE),
        ("分布式训练", "多卡/多节点训练任务", PRIMARY_BLUE),
        ("推理部署", "模型导出与NPU推理优化", GREEN),
    ]

    for i, (title, desc, color) in enumerate(scenarios):
        row = i // 3
        col = i % 3
        x_pos = 0.4 + col * 3.15
        y_pos = 1.2 + row * 2.3

        # Scenario box
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos), Inches(y_pos),
            Inches(3.0), Inches(1.8)
        )
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT_BLUE if i % 2 == 0 else WHITE
        box.line.color.rgb = color

        # Title bar
        title_bar = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(x_pos + 0.1), Inches(y_pos + 0.1),
            Inches(2.8), Inches(0.5)
        )
        title_bar.fill.solid()
        title_bar.fill.fore_color.rgb = color
        title_bar.line.fill.background()
        tf = title_bar.text_frame
        tf.paragraphs[0].text = title
        tf.paragraphs[0].font.size = Pt(13)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Description
        add_text_box(slide, x_pos + 0.1, y_pos + 0.8, 2.8, 0.8,
                     desc, font_size=11, color=DARK_GRAY, align=PP_ALIGN.CENTER)

    # ==================== Slide 27: Summary ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_blue_header_bar(slide, prs)

    add_text_box(slide, 0.5, 0.15, 9, 0.5,
                 "总结",
                 font_size=24, bold=True, color=WHITE)

    summary_points = [
        ("智能化迁移", "基于LLM Agent实现PyTorch CUDA到Ascend NPU的智能代码迁移"),
        ("规则驱动", "沉淀专家知识为可维护规则库，保证迁移准确性和可解释性"),
        ("三维保障", "从精度、性能、兼容性三个维度保障迁移质量"),
        ("高效便捷", "显著提升迁移效率，降低对专业人员依赖"),
        ("灵活部署", "支持本地和云端多种部署方式，适应不同场景需求"),
    ]

    y_pos = 1.1
    for i, (title, desc) in enumerate(summary_points):
        # Icon box
        icon = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE,
            Inches(0.4), Inches(y_pos),
            Inches(0.5), Inches(0.5)
        )
        icon.fill.solid()
        icon.fill.fore_color.rgb = [PRIMARY_BLUE, GREEN, ORANGE, PURPLE, PRIMARY_BLUE][i]
        icon.line.fill.background()
        tf = icon.text_frame
        tf.paragraphs[0].text = str(i + 1)
        tf.paragraphs[0].font.size = Pt(16)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = WHITE
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

        # Title
        add_text_box(slide, 1.1, y_pos, 2.5, 0.35,
                     title, font_size=14, bold=True, color=PRIMARY_BLUE)

        # Description
        add_text_box(slide, 1.1, y_pos + 0.35, 8.4, 0.4,
                     desc, font_size=12, color=DARK_GRAY)

        y_pos += 1.0

    # Closing statement
    closing_box = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.4), Inches(6.0),
        Inches(9.2), Inches(0.7)
    )
    closing_box.fill.solid()
    closing_box.fill.fore_color.rgb = PRIMARY_BLUE
    closing_box.line.fill.background()
    tf = closing_box.text_frame
    tf.paragraphs[0].text = "昇腾 PyTorch 迁移助手 - 让AI训练代码迁移更简单"
    tf.paragraphs[0].font.size = Pt(16)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # ==================== Slide 28: End Slide ====================
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Full slide background
    bg = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0), Inches(0),
        Inches(10), Inches(7.5)
    )
    bg.fill.solid()
    bg.fill.fore_color.rgb = DARK_BLUE
    bg.line.fill.background()

    # Thank you text
    add_text_box(slide, 0.5, 2.8, 9, 1.2,
                 "谢谢！",
                 font_size=60, bold=True, color=WHITE,
                 align=PP_ALIGN.CENTER)

    # Subtitle
    add_text_box(slide, 0.5, 4.2, 9, 0.8,
                 "昇腾 PyTorch 迁移助手 | v1.3.0",
                 font_size=18, color=WHITE,
                 align=PP_ALIGN.CENTER)

    # Decorative line
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(3.5), Inches(4.0),
        Inches(3), Inches(0.05)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = WHITE
    line.line.fill.background()

    # Contact info placeholder
    add_text_box(slide, 0.5, 4.5, 9, 0.5,
                 "欢迎提出宝贵意见与建议",
                 font_size=14, color=WHITE,
                 align=PP_ALIGN.CENTER)

    return prs


def main():
    """Main function to generate the PPT."""
    output_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "Ascend_PyTorch_Migration_Assistant_PPT.pptx"
    )

    print("Generating PowerPoint presentation...")
    prs = create_presentation()
    prs.save(output_path)
    print(f"Presentation saved to: {output_path}")
    print(f"Total slides: {len(prs.slides)}")


if __name__ == "__main__":
    main()
