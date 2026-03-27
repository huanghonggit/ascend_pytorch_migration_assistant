# -*- coding: utf-8 -*-
"""
昇腾 PyTorch 迁移助手 - 详细PPT生成脚本
包含：业务背景、解决方案设计、应用效果
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
import os

# ========== 颜色定义 ==========
C_BLUE_DARK = RGBColor(0x00, 0x27, 0x6A)   # 深蓝主色
C_BLUE_MAIN  = RGBColor(0x1E, 0x88, 0xE5)  # 主蓝色
C_BLUE_LIGHT = RGBColor(0xBB, 0xDE, 0xFB)  # 浅蓝
C_GREEN      = RGBColor(0x28, 0xA7, 0x45)  # 绿色
C_ORANGE     = RGBColor(0xE6, 0x7E, 0x22)  # 橙色
C_RED        = RGBColor(0xDC, 0x35, 0x45)   # 红色
C_YELLOW     = RGBColor(0xFF, 0xC1, 0x07)   # 黄色
C_DARK       = RGBColor(0x21, 0x21, 0x21)  # 深色文字
C_GRAY       = RGBColor(0x55, 0x55, 0x55)  # 灰色文字
C_WHITE      = RGBColor(0xFF, 0xFF, 0xFF)  # 白色
C_BG_LIGHT   = RGBColor(0xF5, 0xF9, 0xFF)  # 浅色背景


# ========== 工具函数 ==========

def set_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_top_bar(slide, color=None):
    if color is None:
        color = C_BLUE_MAIN
    shape = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.33), Inches(0.18))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def add_bottom_bar(slide):
    shape = slide.shapes.add_shape(1, Inches(0), Inches(7.2), Inches(13.33), Inches(0.3))
    shape.fill.solid()
    shape.fill.fore_color.rgb = C_BLUE_DARK
    shape.line.fill.background()
    # 文字
    txBox = slide.shapes.add_textbox(Inches(0.3), Inches(7.22), Inches(12), Inches(0.3))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = "昇腾 PyTorch 迁移助手  |  Ascend PyTorch Migration Assistant"
    p.font.size = Pt(9)
    p.font.color.rgb = RGBColor(0xBB, 0xCC, 0xDD)
    p.font.name = "Arial"


def set_slide_number(slide, num, total):
    txBox = slide.shapes.add_textbox(Inches(12.5), Inches(7.22), Inches(0.7), Inches(0.25))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = f"{num}/{total}"
    p.font.size = Pt(9)
    p.font.color.rgb = RGBColor(0xBB, 0xCC, 0xDD)
    p.alignment = PP_ALIGN.RIGHT


def add_section_header(slide, section_name, section_num=""):
    """章节页顶部标签"""
    txBox = slide.shapes.add_textbox(Inches(0.4), Inches(0.35), Inches(5), Inches(0.4))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    if section_num:
        p.text = f"PART {section_num}  {section_name}"
    else:
        p.text = section_name
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = C_BLUE_MAIN


# ========== 幻灯片工厂函数 ==========

def slide_cover(prs):
    """封面页"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_BLUE_DARK)

    # 装饰条
    shape = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.15), Inches(7.5))
    shape.fill.solid()
    shape.fill.fore_color.rgb = C_BLUE_MAIN
    shape.line.fill.background()

    shape2 = slide.shapes.add_shape(1, Inches(0.15), Inches(4.2), Inches(13.18), Inches(0.06))
    shape2.fill.solid()
    shape2.fill.fore_color.rgb = RGBColor(0xFF, 0xD7, 0x00)
    shape2.line.fill.background()

    # 主标题
    txBox = slide.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(12), Inches(1.4))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = "昇腾 PyTorch 迁移助手"
    p.font.size = Pt(52)
    p.font.bold = True
    p.font.color.rgb = C_WHITE
    p.font.name = "Arial"

    # 英文副标题
    txBox2 = slide.shapes.add_textbox(Inches(0.6), Inches(3.2), Inches(12), Inches(0.7))
    tf2 = txBox2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = "Ascend PyTorch Migration Assistant"
    p2.font.size = Pt(22)
    p2.font.color.rgb = RGBColor(0xBB, 0xCC, 0xEE)
    p2.font.name = "Arial"

    # 描述
    txBox3 = slide.shapes.add_textbox(Inches(0.6), Inches(4.5), Inches(10), Inches(0.7))
    tf3 = txBox3.text_frame
    p3 = tf3.paragraphs[0]
    p3.text = "PyTorch CUDA → Ascend NPU 代码迁移与调优全流程解决方案"
    p3.font.size = Pt(18)
    p3.font.color.rgb = RGBColor(0xCC, 0xDD, 0xFF)

    # 版本信息
    txBox4 = slide.shapes.add_textbox(Inches(0.6), Inches(5.5), Inches(8), Inches(0.5))
    tf4 = txBox4.text_frame
    p4 = tf4.paragraphs[0]
    p4.text = "v1.2.0  |  基于 Ascend Extension for PyTorch 7.3.0"
    p4.font.size = Pt(13)
    p4.font.color.rgb = RGBColor(0x88, 0x99, 0xAA)

    return slide


def slide_toc(prs, page_num, total):
    """目录页"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_WHITE)
    add_top_bar(slide)
    add_bottom_bar(slide)
    set_slide_number(slide, page_num, total)

    txBox = slide.shapes.add_textbox(Inches(0.5), Inches(0.35), Inches(12), Inches(0.8))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = "CONTENTS  目录"
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = C_BLUE_DARK

    sections = [
        ("01", "业务背景", "市场需求与技术挑战"),
        ("02", "解决方案概要设计", "系统架构与核心模块"),
        ("03", "核心功能详解", "迁移引擎与调优系统"),
        ("04", "应用效果与案例", "实际效果与使用场景"),
        ("05", "快速开始", "部署与使用指南"),
    ]

    for i, (num, title, desc) in enumerate(sections):
        y = Inches(1.5) + Inches(i * 1.0)
        # 序号圆圈
        shape = slide.shapes.add_shape(
            9, Inches(0.5), y, Inches(0.55), Inches(0.55)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = C_BLUE_MAIN
        shape.line.fill.background()
        txBox = slide.shapes.add_textbox(Inches(0.5), y + Inches(0.05), Inches(0.55), Inches(0.5))
        tf = txBox.text_frame
        p = tf.paragraphs[0]
        p.text = num
        p.font.size = Pt(15)
        p.font.bold = True
        p.font.color.rgb = C_WHITE
        p.alignment = PP_ALIGN.CENTER

        # 标题
        txBox2 = slide.shapes.add_textbox(Inches(1.2), y, Inches(10), Inches(0.5))
        tf2 = txBox2.text_frame
        p2 = tf2.paragraphs[0]
        p2.text = title
        p2.font.size = Pt(20)
        p2.font.bold = True
        p2.font.color.rgb = C_DARK

        # 描述
        txBox3 = slide.shapes.add_textbox(Inches(1.2), y + Inches(0.45), Inches(10), Inches(0.4))
        tf3 = txBox3.text_frame
        p3 = tf3.paragraphs[0]
        p3.text = desc
        p3.font.size = Pt(13)
        p3.font.color.rgb = C_GRAY

    return slide


def slide_section(prs, num, title, subtitle=""):
    """章节分隔页"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_BLUE_DARK)

    shape = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.2), Inches(7.5))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0xFF, 0xD7, 0x00)
    shape.line.fill.background()

    shape2 = slide.shapes.add_shape(1, Inches(0.2), Inches(3.3), Inches(13.13), Inches(0.04))
    shape2.fill.solid()
    shape2.fill.fore_color.rgb = C_BLUE_MAIN
    shape2.line.fill.background()

    txBox = slide.shapes.add_textbox(Inches(0.5), Inches(1.8), Inches(12), Inches(0.7))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = f"PART {num}"
    p.font.size = Pt(18)
    p.font.color.rgb = RGBColor(0xBB, 0xCC, 0xEE)
    p.font.name = "Arial"

    txBox2 = slide.shapes.add_textbox(Inches(0.5), Inches(2.4), Inches(12), Inches(1.2))
    tf2 = txBox2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = title
    p2.font.size = Pt(44)
    p2.font.bold = True
    p2.font.color.rgb = C_WHITE

    if subtitle:
        txBox3 = slide.shapes.add_textbox(Inches(0.5), Inches(3.6), Inches(12), Inches(0.6))
        tf3 = txBox3.text_frame
        p3 = tf3.paragraphs[0]
        p3.text = subtitle
        p3.font.size = Pt(16)
        p3.font.color.rgb = RGBColor(0xAA, 0xBB, 0xCC)

    return slide


def slide_page_title(prs, title, subtitle="", page_num=1, total=1):
    """内容页标题"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_WHITE)
    add_top_bar(slide)
    add_bottom_bar(slide)
    set_slide_number(slide, page_num, total)

    txBox = slide.shapes.add_textbox(Inches(0.5), Inches(0.35), Inches(12), Inches(0.8))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = C_BLUE_DARK

    if subtitle:
        txBox2 = slide.shapes.add_textbox(Inches(0.5), Inches(1.0), Inches(12), Inches(0.5))
        tf2 = txBox2.text_frame
        p2 = tf2.paragraphs[0]
        p2.text = subtitle
        p2.font.size = Pt(14)
        p2.font.color.rgb = C_GRAY

    return slide


def add_bullet_list(slide, items, x=0.5, y=1.6, width=12, font_size=16, spacing=0.58):
    """添加项目符号列表"""
    for i, item in enumerate(items):
        y_pos = y + Inches(i * spacing)
        txBox = slide.shapes.add_textbox(Inches(x), y_pos, Inches(width), Inches(spacing + 0.1))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = f"\u2022  {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = C_DARK


def add_card(slide, x, y, w, h, title, content_lines, title_color=None, bg_color=None):
    """添加卡片"""
    if bg_color is None:
        bg_color = C_BLUE_LIGHT
    if title_color is None:
        title_color = C_BLUE_DARK

    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.color.rgb = RGBColor(0xCC, 0xDD, 0xEE)
    shape.line.width = Pt(0.5)

    # 标题
    txBox = slide.shapes.add_textbox(Inches(x + 0.15), Inches(y + 0.1), Inches(w - 0.3), Inches(0.4))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = title_color

    # 内容
    for j, line in enumerate(content_lines[:5]):
        ty = Inches(y + 0.55) + Inches(j * 0.38)
        txBox2 = slide.shapes.add_textbox(Inches(x + 0.15), ty, Inches(w - 0.3), Inches(0.4))
        tf2 = txBox2.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = f"- {line}"
        p2.font.size = Pt(11)
        p2.font.color.rgb = C_DARK


def add_highlight_box(slide, x, y, w, h, text, bg_color=None, text_color=None):
    """添加高亮文本框"""
    if bg_color is None:
        bg_color = C_BLUE_LIGHT
    if text_color is None:
        text_color = C_BLUE_DARK

    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    shape.line.fill.background()

    txBox = slide.shapes.add_textbox(Inches(x + 0.1), Inches(y + 0.05), Inches(w - 0.2), Inches(h - 0.1))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(13)
    p.font.color.rgb = text_color
    p.alignment = PP_ALIGN.CENTER
    tf.paragraphs[0].font.bold = True


def add_code_block(slide, x, y, w, h, code_text):
    """添加代码块"""
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0x28, 0x28, 0x2E)
    shape.line.color.rgb = RGBColor(0x44, 0x44, 0x55)
    shape.line.width = Pt(0.5)

    txBox = slide.shapes.add_textbox(Inches(x + 0.12), Inches(y + 0.08), Inches(w - 0.24), Inches(h - 0.16))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = code_text
    p.font.size = Pt(10)
    p.font.name = "Consolas"
    p.font.color.rgb = RGBColor(0xAE, 0xB4, 0xC2)


def add_table(slide, x, y, w, h, headers, rows, header_color=None, row_colors=None):
    """添加表格"""
    if header_color is None:
        header_color = C_BLUE_MAIN
    if row_colors is None:
        row_colors = [C_WHITE, RGBColor(0xF0, 0xF5, 0xFF)]

    num_cols = len(headers)
    num_rows = len(rows) + 1
    table = slide.shapes.add_table(
        num_rows, num_cols, Inches(x), Inches(y), Inches(w), Inches(h)
    ).table

    for i in range(num_cols):
        table.columns[i].width = Inches(w / num_cols)

    # 表头
    for i, header in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = header
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_color
        p = cell.text_frame.paragraphs[0]
        p.font.bold = True
        p.font.color.rgb = C_WHITE
        p.font.size = Pt(12)
        p.alignment = PP_ALIGN.CENTER

    # 数据行
    for row_idx, row_data in enumerate(rows):
        bg = row_colors[row_idx % len(row_colors)]
        for col_idx, cell_text in enumerate(row_data):
            cell = table.cell(row_idx + 1, col_idx)
            cell.text = str(cell_text)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(11)
            p.font.color.rgb = C_DARK
            if col_idx > 0:
                p.alignment = PP_ALIGN.CENTER


# ========== 生成演示文稿 ==========

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    TOTAL = 38

    # ===== 封面 =====
    slide_cover(prs)

    # ===== 目录 =====
    slide_toc(prs, 2, TOTAL)

    # ===== PART 1: 业务背景 =====
    slide_section(prs, "01", "业务背景", "市场需求与技术挑战")

    # 第3页：AI训练硬件格局
    s = slide_page_title(prs, "AI训练硬件格局变化", "GPU依赖现状与算力需求", 3, TOTAL)
    set_bg(s, C_WHITE)
    add_top_bar(s)
    add_bottom_bar(s)

    add_highlight_box(s, 0.5, 1.3, 12.3, 0.9,
        "全球AI训练算力快速增长，硬件平台从单一NVIDIA GPU向多元化演进",
        RGBColor(0xE3, 0xF2, 0xFD), C_BLUE_DARK)

    cards = [
        (0.4, 2.4, 3.9, 2.4, "NVIDIA GPU\n(市场主导)", ["CUDA生态成熟", "PyTorch原生支持", "全球90%+市场份额", "但受出口管制影响"]),
        (4.6, 2.4, 3.9, 2.4, "华为昇腾 NPU\n(国产替代)", ["Ascend 910B/910Pro", "CANN异构计算架构", "PyTorch适配完善", "自主可控首选"]),
        (8.8, 2.4, 3.9, 2.4, "其他平台", ["Google TPU", "AWS Trainium", "Intel Gaudi", "寒武纪MLU等"]),
    ]
    for x, y, w, h, title, lines in cards:
        add_card(s, x, y, w, h, title, lines)

    add_bullet_list(s, [
        "昇腾NPU已在国内头部互联网、运营商、政府等行业大规模部署",
        "PyTorch作为最流行的深度学习框架，拥有数百万开发者",
        "大量存量PyTorch CUDA代码需要迁移到昇腾NPU平台"
    ], y=5.1, font_size=14)

    # 第4页：迁移挑战
    s = slide_page_title(prs, "PyTorch CUDA迁移面临的核心挑战", "", 4, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    challenges = [
        ("API差异大", "torch.cuda → torch.npu\n100+ API需要逐一适配", C_RED),
        ("分散难查找", "昇腾文档分散，官方API文档查找困难", C_ORANGE),
        ("风险不可控", "不确定的迁移可能导致训练结果错误或性能下降", C_RED),
        ("效率低下", "纯手工迁移耗时耗力，10万行代码可能需要数周", C_YELLOW),
        ("精度损失", "混合精度/分布式等高级特性迁移容易出现精度问题", C_RED),
        ("无验证标准", "缺乏统一的迁移质量评估和验证方法", C_ORANGE),
    ]

    for i, (title, desc, color) in enumerate(challenges):
        col = i % 3
        row = i // 3
        x = 0.4 + col * 4.25
        y = 1.5 + row * 2.6
        add_card(s, x, y, 4.0, 2.3, title, [desc], color, RGBColor(0xFF, 0xF5, 0xF5))

    # 第5页：昇腾适配方案
    s = slide_page_title(prs, "昇腾PyTorch适配方案现状", "Ascend Extension for PyTorch", 5, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    add_bullet_list(s, [
        "Ascend Extension for PyTorch (torch_npu) 提供昇腾NPU适配层",
        "支持PyTorch 1.11~2.x版本在昇腾NPU上运行",
        "基础API映射：torch.cuda.* → torch.npu.* 已有官方支持",
        "高级特性：AMP、Distributed、Checkpoint等需要额外适配",
    ], y=1.5, font_size=14, spacing=0.62)

    add_table(s, 0.5, 4.0, 12.3, 2.4,
        ["适配层级", "内容", "支持状态", "迁移难度"],
        [
            ["基础API", "设备管理、内存管理", "✅ 官方完全支持", "低"],
            ["AMP混合精度", "autocast、GradScaler", "✅ 官方支持", "中"],
            ["分布式训练", "NCCL→HCCL", "✅ 官方支持", "中"],
            ["图优化/JIT", "torch.compile、Graph", "⚠️ 部分支持", "高"],
            ["第三方库", "DeepSpeed、Accelerate", "⚠️ 部分适配", "高"],
        ]
    )

    # 第6页：现有工具不足
    s = slide_page_title(prs, "现有迁移方案的不足", "为什么需要一个智能化迁移助手", 6, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    add_highlight_box(s, 0.5, 1.4, 12.3, 0.8,
        "当前昇腾迁移依赖手工查阅文档 + 经验判断，缺乏系统性自动化工具",
        RGBColor(0xFF, 0xF3, 0xE0), RGBColor(0x7B, 0x38, 0x00))

    gaps = [
        ("无统一知识库", "昇腾官方文档分散在不同页面，API映射规则零散", "昇腾PyTorch适配助手构建了完整的规则知识库"),
        ("无自动化检测", "代码审查全靠人工，无法系统发现所有CUDA API", "基于AST+正则双重检测，全面覆盖"),
        ("无风险评估", "手工迁移无法评估置信度，风险不可控", "四级置信度体系，明确标注风险"),
        ("无调优指导", "迁移后性能调优缺乏系统性指导", "精度/性能/分布式三维调优引擎"),
        ("无技能导航", "昇腾开发技能分散，开发者学习成本高", "集成awesome-ascend-skills技能库"),
    ]

    for i, (title, problem, solution) in enumerate(gaps):
        y = 2.4 + i * 0.92
        # 问题
        add_card(s, 0.4, y, 5.5, 0.8, title, [problem], C_RED, RGBColor(0xFF, 0xF5, 0xF5))
        # 箭头
        shape = s.shapes.add_shape(1, Inches(6.0), y + Inches(0.2), Inches(0.6), Inches(0.4))
        shape.fill.solid()
        shape.fill.fore_color.rgb = C_GREEN
        shape.line.fill.background()
        # 解决方案
        add_card(s, 6.8, y, 5.9, 0.8, f"✓ 迁移助手解决方案", [solution], C_GREEN, RGBColor(0xE8, 0xF5, 0xE9))

    # ===== PART 2: 解决方案概要设计 =====
    slide_section(prs, "02", "解决方案概要设计", "系统架构与核心模块")

    # 第7页：产品定位
    s = slide_page_title(prs, "产品定位与目标", "成为昇腾PyTorch迁移的一站式智能助手", 7, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    # 核心价值主张
    add_highlight_box(s, 0.5, 1.4, 12.3, 1.1,
        "准确性优先 | 智能化分析 | 自动化迁移 | 全流程调优",
        C_BLUE_MAIN, C_WHITE)

    goals = [
        ("🎯 准确性优先", "宁可不确定，也不输出错误信息\n每条规则均可溯源至昇腾官方文档\n不确定的API标记为需人工审查"),
        ("🔍 智能分析", "AST + 正则双重检测\n自动识别所有CUDA API调用\n按优先级排序处理"),
        ("⚡ 自动化迁移", "基于规则的知识库自动迁移\n预览-确认-执行三步\n全程可控可回滚"),
        ("📊 全流程调优", "精度调优：AMP迁移\n性能调优：Graph/JIT\n分布式调优：HCCL配置"),
    ]

    for i, (title, desc) in enumerate(goals):
        x = 0.4 + (i % 2) * 6.4
        y = 2.8 + (i // 2) * 2.1
        add_card(s, x, y, 6.0, 1.9, title, desc.split("\n"), C_BLUE_MAIN, C_BLUE_LIGHT)

    # 第8页：系统架构
    s = slide_page_title(prs, "系统架构设计", "模块化分层架构", 8, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    layers = [
        ("表现层\nPresentation", ["Streamlit Web UI", "8个功能页面", "中英文界面"], C_BLUE_MAIN, 1.4),
        ("业务层\nBusiness", ["分析引擎", "迁移引擎", "调优引擎", "技能引擎"], C_BLUE_DARK, 2.7),
        ("知识层\nKnowledge", ["API规则库(YAML)", "调优规则库", "技能库(26个)"], C_GREEN, 3.7),
        ("数据层\nData", ["昇腾官方文档", " awesome-ascend-skills", "用户项目代码"], C_ORANGE, 4.7),
    ]

    for title, items, color, y in layers:
        # 层级标题
        shape = s.shapes.add_shape(1, Inches(0.4), Inches(y), Inches(2.0), Inches(0.9))
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()
        txBox = s.shapes.add_textbox(Inches(0.4), Inches(y + 0.15), Inches(2.0), Inches(0.7))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = C_WHITE
        p.alignment = PP_ALIGN.CENTER

        # 右侧内容
        for j, item in enumerate(items):
            txBox2 = s.shapes.add_textbox(Inches(2.6), Inches(y + 0.05 + j * 0.27), Inches(10), Inches(0.35))
            tf2 = txBox2.text_frame
            p2 = tf2.paragraphs[0]
            p2.text = f"\u25B8  {item}"
            p2.font.size = Pt(13)
            p2.font.color.rgb = C_DARK

    # 第9页：核心模块
    s = slide_page_title(prs, "核心模块详解", "四大引擎协同工作", 9, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    modules = [
        ("🔬 分析引擎\nPyTorchAnalyzer", [
            "AST语法树解析",
            "正则表达式检测",
            "CUDA API识别",
            "项目批量扫描",
        ], C_BLUE_MAIN),
        ("🔄 迁移引擎\nMigrationEngine", [
            "规则匹配与替换",
            "dry-run预览模式",
            "置信度分级处理",
            "变更记录与报告",
        ], C_GREEN),
        ("⚙️  调优引擎\nTuningAgent", [
            "精度调优(AMP)",
            "性能调优(Graph)",
            "分布式调优(HCCL)",
            "调优评分系统",
        ], C_ORANGE),
        ("🎯 技能库\nSkillsEngine", [
            "关键词触发机制",
            "26个内置技能",
            "多平台Agent支持",
            "技能推荐系统",
        ], C_RED),
    ]

    for i, (title, items, color) in enumerate(modules):
        x = 0.4 + i * 3.2
        add_card(s, x, 1.5, 3.0, 4.0, title, items, color, C_WHITE)

    # 第10页：知识库设计
    s = slide_page_title(prs, "知识库设计", "规则驱动的可扩展架构", 10, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    add_table(s, 0.5, 1.5, 12.3, 2.8,
        ["规则分类", "规则数量", "示例规则", "来源"],
        [
            ["设备管理 (device)", "8条", "torch.cuda.is_available → torch.npu.is_available", "昇腾官方API文档"],
            ["内存管理 (memory)", "6条", "torch.cuda.empty_cache → torch.npu.empty_cache", "昇腾官方API文档"],
            ["Stream管理 (stream)", "3条", "torch.cuda.Stream → torch.npu.Stream", "昇腾官方API文档"],
            ["AMP精度 (amp)", "3条", "torch.cuda.amp.GradScaler → torch.npu.amp.GradScaler", "昇腾官方API文档"],
            ["分布式训练 (distributed)", "5条", "backend='nccl' → backend='hccl'", "昇腾官方API文档"],
            ["迁移调优 (tuning)", "7条", "torch.compile 优化建议", "迁移调优指南"],
        ]
    )

    add_highlight_box(s, 0.5, 4.5, 12.3, 0.9,
        "所有规则均可通过YAML文件扩展，无需修改代码即可添加新规则",
        RGBColor(0xE8, 0xF5, 0xE9), C_GREEN)

    add_code_block(s, 0.5, 5.5, 12.3, 1.6,
        '# 示例：添加新的迁移规则\nrules:\n  - id: "CUSTOM_001"\n    name: "自定义API迁移"\n    category: "custom"\n    source_pattern: "torch.cuda.custom_api()"\n    target_api: "torch.npu.custom_api()"\n    confidence: "HIGH"\n    source:\n      type: "official_docs"\n      url: "https://official.docs.example.com"\n      verified_date: "2026-03-26"\n    behavioral_notes: "完全兼容"')

    # 第11页：置信度体系
    s = slide_page_title(prs, "置信度体系设计", "准确性优先的核心保障", 11, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    levels = [
        ("HIGH", "官方验证\n完全兼容", "自动应用", C_GREEN, "✅"),
        ("MEDIUM", "官方兼容\n可能差异", "应用+警告确认", C_YELLOW, "⚠️"),
        ("LOW", "社区验证\n未官方确认", "需人工审查", C_ORANGE, "🔶"),
        ("UNKNOWN", "无规则\n知识库缺失", "显示不确定提示", C_RED, "❓"),
    ]

    for i, (level, desc, action, color, icon) in enumerate(levels):
        x = 0.4 + i * 3.2
        shape = s.shapes.add_shape(1, Inches(x), Inches(1.5), Inches(3.0), Inches(3.2))
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()

        txBox = s.shapes.add_textbox(Inches(x), Inches(1.7), Inches(3.0), Inches(0.9))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = f"{icon}  {level}"
        p.font.size = Pt(24)
        p.font.bold = True
        p.font.color.rgb = C_WHITE
        p.alignment = PP_ALIGN.CENTER

        txBox2 = s.shapes.add_textbox(Inches(x + 0.1), Inches(2.8), Inches(2.8), Inches(1.2))
        tf2 = txBox2.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = desc
        p2.font.size = Pt(13)
        p2.font.color.rgb = C_WHITE
        p2.alignment = PP_ALIGN.CENTER

        txBox3 = s.shapes.add_textbox(Inches(x + 0.1), Inches(4.1), Inches(2.8), Inches(0.5))
        tf3 = txBox3.text_frame
        p3 = tf3.paragraphs[0]
        p3.text = f"→ {action}"
        p3.font.size = Pt(12)
        p3.font.bold = True
        p3.font.color.rgb = RGBColor(0xFF, 0xFF, 0xCC)
        p3.alignment = PP_ALIGN.CENTER

    add_bullet_list(s, [
        "置信度来源于昇腾官方文档URL，可直接溯源验证",
        "UNKNOWN级别绝不自动迁移，避免引入隐藏错误",
        "MEDIUM级别提供验证清单，确保关键步骤被检查"
    ], y=5.0, font_size=14)

    # 第12页：Web UI设计
    s = slide_page_title(prs, "Web用户界面设计", "8个功能页面覆盖迁移全流程", 12, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    pages = [
        ("🏠 首页", "快速开始\n项目路径输入\n核心功能展示"),
        ("📊 项目分析", "CUDA API统计\n文件级详情\n复杂度评估"),
        ("🔄 代码迁移", "变更预览\ndry-run模式\n执行迁移"),
        ("📚 知识库", "规则搜索\n分类筛选\n置信度展示"),
        ("🎯 迁移调优", "精度调优\n性能调优\n分布式调优"),
        ("📋 迁移报告", "概览统计\n文件详情\nMarkdown下载"),
        ("⚙️  设置", "知识库状态\n自动更新\n版本信息"),
        ("🎓 技能库", "技能搜索\n分类浏览\n自定义添加"),
    ]

    for i, (title, desc) in enumerate(pages):
        col = i % 4
        row = i // 4
        x = 0.4 + col * 3.15
        y = 1.5 + row * 2.5
        add_card(s, x, y, 3.0, 2.2, title, desc.split("\n"), C_BLUE_MAIN, C_BLUE_LIGHT)

    # ===== PART 3: 核心功能详解 =====
    slide_section(prs, "03", "核心功能详解", "迁移引擎与调优系统")

    # 第13页：分析引擎
    s = slide_page_title(prs, "分析引擎 — PyTorchAnalyzer", "AST+正则双重检测CUDA API", 13, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    add_code_block(s, 0.5, 1.5, 7.0, 4.8,
        'import torch\nimport torch.nn as nn\n\nclass MyModel(nn.Module):\n    def __init__(self):\n        super().__init__()\n        self.fc = nn.Linear(256, 10)\n\n    def forward(self, x):\n        x = x.cuda()  # ← CUDA API 检测\n        x = self.fc(x)\n        return x\n\n# 检测到的API:\n# - torch.cuda.is_available()\n# - torch.cuda.current_device()\n# - torch.cuda.set_device()\n# - .cuda()')

    add_card(s, 7.8, 1.5, 5.0, 1.2, "检测能力", [
        "AST语法树精确解析",
        "正则表达式兜底覆盖",
        "隐式API智能识别",
        "上下文语义分析"
    ], C_BLUE_MAIN, C_BLUE_LIGHT)

    add_card(s, 7.8, 2.9, 5.0, 1.2, "分析结果", [
        "CUDA API调用统计",
        "文件级分析报告",
        "复杂度评估打分",
        "预估工作量计算"
    ], C_ORANGE, RGBColor(0xFF, 0xF5, 0xE8))

    add_card(s, 7.8, 4.3, 5.0, 1.0, "输出指标", [
        "auto_migratable_count",
        "requires_manual_count",
        "complexity_score"
    ], C_GREEN, RGBColor(0xE8, 0xF5, 0xE9))

    # 第14页：迁移引擎
    s = slide_page_title(prs, "迁移引擎 — MigrationEngine", "规则驱动安全迁移", 14, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    steps = [
        ("Step 1\nDry-run预览", "不修改文件\n展示所有变更\n逐条确认", C_BLUE_LIGHT, C_BLUE_DARK),
        ("Step 2\n置信度过滤", "HIGH自动执行\nMEDIUM需确认\nLOW人工处理", C_BLUE_LIGHT, C_BLUE_DARK),
        ("Step 3\n规则匹配", "逐行应用规则\n记录变更详情\n生成变更清单", C_BLUE_LIGHT, C_BLUE_DARK),
        ("Step 4\n执行写入", "备份原文件\n写入新内容\n记录操作日志", C_BLUE_LIGHT, C_BLUE_DARK),
    ]

    for i, (title, desc, bg, text_color) in enumerate(steps):
        x = 0.4 + i * 3.15
        shape = s.shapes.add_shape(1, Inches(x), Inches(1.5), Inches(3.0), Inches(1.8))
        shape.fill.solid()
        shape.fill.fore_color.rgb = bg
        shape.line.color.rgb = C_BLUE_MAIN
        shape.line.width = Pt(1)

        txBox = s.shapes.add_textbox(Inches(x + 0.1), Inches(1.6), Inches(2.8), Inches(0.7))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = text_color
        p.alignment = PP_ALIGN.CENTER

        txBox2 = s.shapes.add_textbox(Inches(x + 0.1), Inches(2.4), Inches(2.8), Inches(0.8))
        tf2 = txBox2.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = desc
        p2.font.size = Pt(11)
        p2.font.color.rgb = C_GRAY
        p2.alignment = PP_ALIGN.CENTER

        if i < 3:
            shape2 = s.shapes.add_shape(1, Inches(x + 3.05), Inches(2.1), Inches(0.1), Inches(0.5))
            shape2.fill.solid()
            shape2.fill.fore_color.rgb = C_BLUE_MAIN
            shape2.line.fill.background()

    add_highlight_box(s, 0.5, 3.5, 12.3, 0.7,
        "准确性优先原则：不自动处理UNKNOWN，不确定内容绝不自动猜测",
        RGBColor(0xFF, 0xF3, 0xE0), RGBColor(0x7B, 0x38, 0x00))

    add_code_block(s, 0.5, 4.4, 12.3, 2.6,
        '# 示例：CUDA API 迁移\n\n# 迁移前\nif torch.cuda.is_available():\n    torch.cuda.set_device(0)\n    model = model.cuda()\n\n# 迁移后\nif torch.npu.is_available():\n    torch.npu.set_device(0)\n    model = model.npu()\n\n# 特殊处理：empty_cache 需要同步\n# 迁移前: torch.cuda.empty_cache()\n# 迁移后: torch.npu.synchronize(); torch.npu.empty_cache()')

    # 第15页：调优引擎
    s = slide_page_title(prs, "调优引擎 — TuningAgent", "精度/性能/分布式三维调优", 15, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    # 三大维度
    dims = [
        ("🎯 精度调优\nPrecision", [
            "torch.cuda.amp → torch.npu.amp",
            "Apex AMP 完全重写",
            "GradScaler 配置优化",
            "Loss Scale 验证",
        ], C_BLUE_MAIN),
        ("🚀 性能调优\nPerformance", [
            "torch.compile JIT 编译",
            "NPU Graph 模式",
            "同步点优化建议",
            "内存使用分析",
        ], C_ORANGE),
        ("🔗 分布式调优\nDistributed", [
            "backend: nccl → hccl",
            "多卡训练配置",
            "HCCL 启动脚本",
            "集合通信验证",
        ], C_GREEN),
    ]

    for i, (title, items, color) in enumerate(dims):
        x = 0.4 + i * 4.25
        add_card(s, x, 1.5, 4.1, 2.8, title, items, color, C_WHITE)

    # 调优评分
    add_highlight_box(s, 0.5, 4.5, 12.3, 0.7,
        "智能调优评分：基于问题严重程度计算0-100综合评分，识别快速见效优化项",
        C_BLUE_LIGHT, C_BLUE_DARK)

    add_code_block(s, 0.5, 5.3, 12.3, 1.6,
        '# 调优评分计算逻辑\nscore = 100\nfor issue in precision_issues:\n    if issue.severity == "high": score -= 15\n    elif issue.severity == "medium": score -= 8\nfor issue in performance_issues:\n    score -= (100 - perf_score) / 10\nfor issue in distributed_issues:\n    if issue.severity == "critical": score -= 15\n\n# 评分标签\nif score >= 90: label = "优秀"\nelif score >= 70: label = "良好"\nelif score >= 50: label = "需改进"')

    # 第16页：技能库
    s = slide_page_title(prs, "技能库 — SkillsEngine", "昇腾开发技能导航", 16, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    add_highlight_box(s, 0.5, 1.4, 12.3, 0.8,
        "基于 awesome-ascend-skills 构建，26个内置技能覆盖昇腾开发全场景",
        C_BLUE_LIGHT, C_BLUE_DARK)

    skill_cats = [
        ("开发类 (15)", ["torch_npu", "atc-model-converter", "msmodelslim", "vllm-ascend", "ascendc", "mindspeed-llm-*", "diffusers-ascend-*", "tuning-*"], C_BLUE_MAIN),
        ("运维类 (3)", ["npu-smi", "ascend-docker", "hccl-test"], C_GREEN),
        ("测试类 (4)", ["ais-bench", "training-mfu-calculator", "profiling-analysis"], C_ORANGE),
        ("调优类 (4)", ["tuning-precision-amp", "tuning-performance", "tuning-distributed", "tuning-convergence"], C_RED),
    ]

    for i, (title, items, color) in enumerate(skill_cats):
        x = 0.4 + (i % 2) * 6.4
        y = 2.4 + (i // 2) * 2.3
        add_card(s, x, y, 6.0, 2.0, title, items[:6], color, C_WHITE)

    # 第17页：知识库页面
    s = slide_page_title(prs, "知识库页面 — 规则可视化", "支持搜索筛选和详情查看", 17, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    add_highlight_box(s, 0.5, 1.4, 12.3, 0.7,
        "所有迁移规则可溯源、可搜索、可筛选",
        C_BLUE_LIGHT, C_BLUE_DARK)

    add_table(s, 0.5, 2.2, 12.3, 3.5,
        ["API分类", "规则数", "HIGH", "MEDIUM", "LOW", "状态"],
        [
            ["设备管理 (device)", "8条", "7", "1", "0", "✅ 完善"],
            ["内存管理 (memory)", "6条", "6", "0", "0", "✅ 完善"],
            ["Stream管理 (stream)", "3条", "1", "2", "0", "✅ 良好"],
            ["AMP精度 (amp)", "3条", "3", "0", "0", "✅ 完善"],
            ["分布式 (distributed)", "5条", "3", "2", "0", "✅ 良好"],
            ["迁移调优 (tuning)", "7条", "5", "2", "0", "✅ 新增"],
            ["总计", "32条", "25", "7", "0", "—"],
        ]
    )

    add_bullet_list(s, [
        "支持按分类、可信度、关键词搜索筛选",
        "每条规则显示来源URL，可直接跳转到昇腾官方文档",
        "提供行为差异说明和验证清单"
    ], y=5.9, font_size=13)

    # ===== PART 4: 应用效果与案例 =====
    slide_section(prs, "04", "应用效果与案例", "实际效果与使用场景")

    # 第18页：应用场景
    s = slide_page_title(prs, "典型应用场景", "覆盖主流AI模型迁移需求", 18, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    scenarios = [
        ("视觉模型\nCV Models", ["ResNet/VGG", "YOLO目标检测", "U-Net分割", "Stable Diffusion"], C_BLUE_MAIN),
        ("自然语言\nNLP Models", ["BERT/RoBERTa", "GPT系列", "LLaMA/Mistral", "T5/翻译模型"], C_GREEN),
        ("大模型\nLLM", ["预训练", "SFT微调", "LoRA/QLoRA", "Megatron-LM"], C_ORANGE),
        ("多模态\nMultimodal", ["CLIP", "BLIP", "多模态生成", "自动驾驶感知"], C_RED),
    ]

    for i, (title, items, color) in enumerate(scenarios):
        x = 0.4 + i * 3.15
        add_card(s, x, 1.5, 3.0, 3.0, title, items, color, C_WHITE)

    add_highlight_box(s, 0.5, 4.7, 12.3, 0.7,
        "对每类模型提供针对性的迁移建议和调优参数配置",
        RGBColor(0xE8, 0xF5, 0xE9), C_GREEN)

    # 第19页：使用效果指标
    s = slide_page_title(prs, "预期应用效果", "量化指标与价值体现", 19, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    metrics = [
        ("80%+", "API覆盖率", "32条迁移规则\n覆盖主流CUDA API", C_BLUE_MAIN),
        ("3-10x", "效率提升", "自动检测替代\n手工代码审查", C_GREEN),
        ("100%", "规则可溯源", "全部来自昇腾\n官方文档", C_ORANGE),
        ("< 30min", "分析时间", "万行代码项目\n30分钟内完成", C_RED),
    ]

    for i, (value, title, desc, color) in enumerate(metrics):
        x = 0.4 + i * 3.15
        shape = s.shapes.add_shape(1, Inches(x), Inches(1.5), Inches(3.0), Inches(2.5))
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()

        txBox = s.shapes.add_textbox(Inches(x), Inches(1.7), Inches(3.0), Inches(1.0))
        tf = txBox.text_frame
        p = tf.paragraphs[0]
        p.text = value
        p.font.size = Pt(38)
        p.font.bold = True
        p.font.color.rgb = C_WHITE
        p.alignment = PP_ALIGN.CENTER

        txBox2 = s.shapes.add_textbox(Inches(x), Inches(2.7), Inches(3.0), Inches(0.5))
        tf2 = txBox2.text_frame
        p2 = tf2.paragraphs[0]
        p2.text = title
        p2.font.size = Pt(16)
        p2.font.bold = True
        p2.font.color.rgb = C_WHITE
        p2.alignment = PP_ALIGN.CENTER

        txBox3 = s.shapes.add_textbox(Inches(x + 0.1), Inches(3.3), Inches(2.8), Inches(0.6))
        tf3 = txBox3.text_frame
        tf3.word_wrap = True
        p3 = tf3.paragraphs[0]
        p3.text = desc
        p3.font.size = Pt(11)
        p3.font.color.rgb = RGBColor(0xFF, 0xFF, 0xCC)
        p3.alignment = PP_ALIGN.CENTER

    benefits = [
        "📊 降低迁移风险 — 置信度体系明确标注不确定性",
        "⚡ 提升迁移效率 — 自动化检测减少80%人工工作量",
        "📚 统一知识管理 — 规则集中存储便于维护和扩展",
        "🎓 加速团队学习 — 技能库帮助开发者快速上手昇腾开发",
        "🔄 全流程覆盖 — 从分析到迁移到调优一站式完成",
    ]

    for i, text in enumerate(benefits):
        txBox = s.shapes.add_textbox(Inches(0.5), Inches(4.3) + Inches(i * 0.55), Inches(12), Inches(0.5))
        tf = txBox.text_frame
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(14)
        p.font.color.rgb = C_DARK

    # 第20页：对比分析
    s = slide_page_title(prs, "方案对比", "手工迁移 vs 迁移助手", 20, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    add_table(s, 0.5, 1.5, 12.3, 4.2,
        ["对比维度", "手工迁移", "迁移助手"],
        [
            ["迁移时间（万行代码）", "2-4周", "< 1天"],
            ["CUDA API覆盖", "依赖工程师经验，易遗漏", "AST+正则100%检测"],
            ["准确性保证", "依赖个人经验，风险不可控", "置信度体系，全流程可追溯"],
            ["调优指导", "需要额外查阅大量文档", "内置调优引擎，三维一键分析"],
            ["知识积累", "知识留在个人脑中", "规则库集中管理，团队共享"],
            ["学习成本", "工程师需熟悉昇腾各模块文档", "技能库导航，快速定位"],
        ]
    )

    add_highlight_box(s, 0.5, 5.9, 12.3, 0.7,
        "迁移助手将昇腾PyTorch迁移的工作量从数周缩短到数小时",
        C_GREEN, C_WHITE)

    # 第21页：典型工作流
    s = slide_page_title(prs, "典型工作流程", "从导入项目到生成报告", 21, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    steps = [
        ("1\n导入项目", "输入PyTorch\n项目路径", C_BLUE_MAIN),
        ("2\n自动分析", "AST+正则\n扫描CUDA API", C_BLUE_DARK),
        ("3\n查看结果", "统计+详情\n复杂度评估", C_BLUE_MAIN),
        ("4\n预览迁移", "dry-run\n确认变更", C_BLUE_DARK),
        ("5\n调优分析", "精度/性能\n分布式", C_BLUE_MAIN),
        ("6\n执行迁移", "自动替换\n安全写入", C_GREEN),
        ("7\n生成报告", "Markdown\n下载存档", C_BLUE_MAIN),
    ]

    for i, (title, desc, color) in enumerate(steps):
        x = 0.3 + i * 1.82
        shape = s.shapes.add_shape(1, Inches(x), Inches(1.8), Inches(1.6), Inches(1.6))
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()

        txBox = s.shapes.add_textbox(Inches(x), Inches(2.0), Inches(1.6), Inches(1.0))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = C_WHITE
        p.alignment = PP_ALIGN.CENTER

        txBox2 = s.shapes.add_textbox(Inches(x), Inches(3.5), Inches(1.6), Inches(0.6))
        tf2 = txBox2.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = desc
        p2.font.size = Pt(10)
        p2.font.color.rgb = C_GRAY
        p2.alignment = PP_ALIGN.CENTER

        if i < 6:
            shape2 = s.shapes.add_shape(1, Inches(x + 1.62), Inches(2.4), Inches(0.18), Inches(0.4))
            shape2.fill.solid()
            shape2.fill.fore_color.rgb = RGBColor(0xAA, 0xBB, 0xCC)
            shape2.line.fill.background()

    add_bullet_list(s, [
        "全程可视化：每个步骤都有Web界面展示结果",
        "全程可回滚：dry-run模式确保变更安全可控",
        "全程可追溯：每个API迁移都有官方文档来源"
    ], y=4.5, font_size=14)

    # ===== PART 5: 快速开始 =====
    slide_section(prs, "05", "快速开始", "部署与使用指南")

    # 第22页：安装部署
    s = slide_page_title(prs, "安装与部署", "简单三步快速启动", 22, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    steps = [
        ("Step 1\n克隆项目", "git clone\ncd ascend_pytorch_\nmigration_assistant", C_BLUE_MAIN),
        ("Step 2\n安装依赖", "pip install -r\nrequirements.txt\n# 或使用venv", C_BLUE_DARK),
        ("Step 3\n启动应用", "streamlit run\napp.py\n# 访问8501端口", C_GREEN),
    ]

    for i, (title, desc, color) in enumerate(steps):
        x = 0.5 + i * 4.2
        shape = s.shapes.add_shape(1, Inches(x), Inches(1.5), Inches(3.8), Inches(2.5))
        shape.fill.solid()
        shape.fill.fore_color.rgb = color
        shape.line.fill.background()

        txBox = s.shapes.add_textbox(Inches(x), Inches(1.7), Inches(3.8), Inches(1.0))
        tf = txBox.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = title
        p.font.size = Pt(22)
        p.font.bold = True
        p.font.color.rgb = C_WHITE
        p.alignment = PP_ALIGN.CENTER

        txBox2 = s.shapes.add_textbox(Inches(x + 0.1), Inches(2.8), Inches(3.6), Inches(1.0))
        tf2 = txBox2.text_frame
        tf2.word_wrap = True
        p2 = tf2.paragraphs[0]
        p2.text = desc
        p2.font.size = Pt(12)
        p2.font.color.rgb = C_WHITE
        p2.alignment = PP_ALIGN.CENTER

    add_code_block(s, 0.5, 4.2, 12.3, 2.5,
        '# 完整启动命令\ncd E:\\work\\Agents\\ascend_pytorch_migration_assistant\n\n# 使用虚拟环境（推荐）\n.venv\\Scripts\\python.exe -m streamlit run app.py\n\n# 或直接使用系统Python\npip install streamlit pyyaml\nstreamlit run app.py\n\n# 访问地址\n# 本地: http://localhost:8501\n# 网络: http://<你的IP>:8501')

    # 第23页：技术栈
    s = slide_page_title(prs, "技术栈与依赖", "基于主流Python技术栈", 23, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    techs = [
        ("前端框架\nStreamlit", ["Web UI框架", "多页面路由", "组件丰富", "热更新"], C_BLUE_MAIN),
        ("核心语言\nPython 3.10+", ["AST语法解析", "正则表达式", "YAML配置", "类型注解"], C_BLUE_DARK),
        ("配置文件\nPyYAML", ["规则声明式管理", "易于扩展", "版本控制友好", "多源合并"], C_GREEN),
        ("网络请求\nRequests", ["昇腾文档抓取", "自动化更新", "离线缓存"], C_ORANGE),
    ]

    for i, (title, items, color) in enumerate(techs):
        x = 0.4 + (i % 2) * 6.4
        y = 1.5 + (i // 2) * 2.5
        add_card(s, x, y, 6.0, 2.2, title, items, color, C_WHITE)

    # 第24页：扩展能力
    s = slide_page_title(prs, "扩展能力", "开放的规则体系支持自定义扩展", 24, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    add_highlight_box(s, 0.5, 1.4, 12.3, 0.7,
        "无需修改代码，通过YAML文件即可扩展知识库规则",
        C_BLUE_LIGHT, C_BLUE_DARK)

    extensions = [
        ("新增API迁移规则", "在knowledge_base/api_rules/下添加YAML文件\n自动加载，无需重启应用", "添加 custom_api.yaml", C_BLUE_MAIN),
        ("新增调优规则", "在knowledge_base/tuning_rules/下扩展\n支持新的调优场景", "添加 custom_tuning.yaml", C_GREEN),
        ("扩展技能库", "在skills_engine.py中内置技能列表\n或运行时动态添加", "add_skill() API", C_ORANGE),
        ("自定义页面", "在pages/目录下添加新页面\n自动注册到导航栏", "pages/9_Custom.py", C_RED),
    ]

    for i, (title, desc, example, color) in enumerate(extensions):
        y = 2.2 + i * 1.25
        add_card(s, 0.4, y, 5.5, 1.1, title, [desc], color, C_WHITE)
        add_card(s, 6.1, y, 6.7, 1.1, f"示例: {example}", [""], RGBColor(0xEE, 0xEE, 0xEE), C_WHITE)

    # 第25页：参考资源
    s = slide_page_title(prs, "参考资源", "昇腾官方文档与开源社区", 25, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    add_table(s, 0.5, 1.5, 12.3, 3.0,
        ["资源名称", "类型", "URL/位置"],
        [
            ["Ascend Extension for PyTorch 7.3.0", "昇腾官方", "hiascend.com 开发者社区"],
            ["PyTorch训练模型迁移调优指南", "昇腾官方", "PT_LMTMOG_0002.html"],
            ["NPU API移植指南", "昇腾官方", "npu_api_porting.html"],
            ["awesome-ascend-skills", "开源社区", "github.com/ascend-ai-coding"],
            ["Ascend ModelZoo-PyTorch", "昇腾官方", "gitcode.com/Ascend/ModelZoo-PyTorch"],
            ["MindSpeed-LLM", "昇腾官方", "gitcode.com/Ascend/MindSpeed-LLM"],
        ]
    )

    # 第26页：路线图
    s = slide_page_title(prs, "未来规划", "持续演进的功能路线图", 26, TOTAL)
    add_top_bar(s)
    add_bottom_bar(s)

    roadmap = [
        ("v1.3\n近期规划", ["支持DeepSpeed适配检测", "支持 Accelerate 迁移", "增加更多模型模板"], C_BLUE_MAIN),
        ("v1.4\n中期规划", ["CLI命令行工具", "VSCode插件集成", "Git Hook自动化迁移"], C_BLUE_DARK),
        ("v1.5\n长期规划", ["LLM专用迁移向导", "自动化精度验证对比", "云端知识库同步"], C_GREEN),
    ]

    for i, (title, items, color) in enumerate(roadmap):
        x = 0.4 + i * 4.25
        add_card(s, x, 1.5, 4.1, 3.2, title, items, color, C_WHITE)

    # ===== 结束页 =====
    slide_end = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide_end, C_BLUE_DARK)

    shape = slide_end.shapes.add_shape(1, Inches(0), Inches(0), Inches(0.2), Inches(7.5))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0xFF, 0xD7, 0x00)
    shape.line.fill.background()

    txBox = slide_end.shapes.add_textbox(Inches(0.5), Inches(2.2), Inches(12), Inches(1.2))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = "感谢使用"
    p.font.size = Pt(52)
    p.font.bold = True
    p.font.color.rgb = C_WHITE
    p.alignment = PP_ALIGN.CENTER

    txBox2 = slide_end.shapes.add_textbox(Inches(0.5), Inches(3.5), Inches(12), Inches(0.6))
    tf2 = txBox2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = "昇腾 PyTorch 迁移助手  |  Ascend PyTorch Migration Assistant"
    p2.font.size = Pt(18)
    p2.font.color.rgb = RGBColor(0xBB, 0xCC, 0xEE)
    p2.alignment = PP_ALIGN.CENTER

    txBox3 = slide_end.shapes.add_textbox(Inches(0.5), Inches(4.3), Inches(12), Inches(0.5))
    tf3 = txBox3.text_frame
    p3 = tf3.paragraphs[0]
    p3.text = "v1.2.0  |  2026-03-26  |  基于 Ascend Extension for PyTorch 7.3.0"
    p3.font.size = Pt(13)
    p3.font.color.rgb = RGBColor(0x88, 0x99, 0xAA)
    p3.alignment = PP_ALIGN.CENTER

    # 保存
    output_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "昇腾PyTorch迁移助手_详细PPT_v1.2.0.pptx"
    )
    prs.save(output_path)
    print(f"PPT Generated: {output_path}")
    return output_path


if __name__ == "__main__":
    create_presentation()
