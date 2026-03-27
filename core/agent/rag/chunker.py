# -*- coding: utf-8 -*-
"""
文档分块器
将长文档分割成适合检索的片段
"""

import re
from typing import List, Tuple
from dataclasses import dataclass

from core.agent.rag.vector_store import DocumentChunk


@dataclass
class ChunkedDocument:
    """分块后的文档"""
    chunks: List[DocumentChunk]
    source_url: str
    source_title: str


class DocumentChunker:
    """
    文档分块器

    策略：
    1. 按标题章节分割（优先）
    2. 按最大 token 数限制
    3. 保留元数据（来源 URL、章节标题）
    """

    def __init__(
        self,
        max_chunk_size: int = 500,  # 字符数
        chunk_overlap: int = 50,    # 重叠字符数
    ):
        """
        Args:
            max_chunk_size: 每个块的最大字符数
            chunk_overlap: 块之间的重叠字符数
        """
        self.max_chunk_size = max_chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk_text(
        self,
        text: str,
        source_url: str = "",
        source_title: str = "",
        url: str = "",
    ) -> List[DocumentChunk]:
        """
        将文本分割成块

        Args:
            text: 原始文本
            source_url: 来源 URL
            source_title: 来源标题
            url: 来源 URL（兼容性别名）

        Returns:
            DocumentChunk 列表
        """
        source = url or source_url

        # 按标题分割
        sections = self._split_by_headings(text)

        chunks = []
        for section in sections:
            section_text = section["text"].strip()
            if not section_text:
                continue

            # 如果单个 section 超过限制，进一步分割
            if len(section_text) > self.max_chunk_size:
                sub_chunks = self._split_large_chunk(section_text, section["title"])
                chunks.extend(sub_chunks)
            else:
                chunks.append(
                    DocumentChunk(
                        content=section_text,
                        metadata={
                            "source_url": source,
                            "source_title": source_title or section["title"],
                            "section_title": section["title"],
                        },
                    )
                )

        return chunks

    def chunk_html(
        self,
        html: str,
        source_url: str = "",
        source_title: str = "",
    ) -> List[DocumentChunk]:
        """
        将 HTML 文档转换为 Markdown 并分块

        Args:
            html: HTML 内容
            source_url: 来源 URL
            source_title: 来源标题

        Returns:
            DocumentChunk 列表
        """
        import html as html_module

        # 简单的 HTML → Markdown 转换
        text = self._html_to_text(html)
        return self.chunk_text(text, source_url, source_title)

    def _split_by_headings(self, text: str) -> List[dict]:
        """按标题分割文本"""
        # 匹配标题（# h1, ## h2, ### h3 等）
        heading_pattern = re.compile(r"^(#{1,6})\s+(.+)$", re.MULTILINE)

        sections = []
        last_pos = 0

        for match in heading_pattern.finditer(text):
            # 保存之前的段落
            if last_pos < match.start():
                section_text = text[last_pos:match.start()]
                if section_text.strip():
                    sections.append({"title": "", "text": section_text})

            # 新标题
            heading_level = len(match.group(1))
            heading_text = match.group(2).strip()
            last_pos = match.end()

            sections.append({"title": heading_text, "text": ""})

        # 最后一个 section
        if last_pos < len(text):
            sections.append({"title": "", "text": text[last_pos:]})

        # 合并无标题的 section
        merged = []
        current = None
        for section in sections:
            if section["title"]:
                if current:
                    merged.append(current)
                current = section
            else:
                if current:
                    current["text"] += "\n" + section["text"]
                else:
                    current = section

        if current:
            merged.append(current)

        return merged if merged else [{"title": "", "text": text}]

    def _split_large_chunk(self, text: str, title: str = "") -> List[DocumentChunk]:
        """将大块文本分割成小块（按段落）"""
        # 按段落分割
        paragraphs = re.split(r"\n\s*\n", text)

        chunks = []
        current_chunk = ""
        current_size = 0

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            para_size = len(para)

            # 如果单个段落就超过限制，按句子分割
            if para_size > self.max_chunk_size:
                if current_chunk:
                    chunks.append(
                        DocumentChunk(
                            content=current_chunk.strip(),
                            metadata={"source_title": title, "section_title": title},
                        )
                    )
                    current_chunk = ""
                    current_size = 0

                sub_chunks = self._split_by_sentences(para, title)
                chunks.extend(sub_chunks)
                continue

            # 如果加上这个段落会超过限制
            if current_size + para_size + 1 > self.max_chunk_size:
                if current_chunk:
                    chunks.append(
                        DocumentChunk(
                            content=current_chunk.strip(),
                            metadata={"source_title": title, "section_title": title},
                        )
                    )
                    # 保留重叠部分
                    overlap_text = current_chunk[-self.chunk_overlap:] if len(current_chunk) > self.chunk_overlap else current_chunk
                    current_chunk = overlap_text + "\n" + para
                    current_size = len(current_chunk)
                else:
                    current_chunk = para
                    current_size = para_size
            else:
                if current_chunk:
                    current_chunk += "\n" + para
                else:
                    current_chunk = para
                current_size += para_size + 1

        # 最后一个 chunk
        if current_chunk.strip():
            chunks.append(
                DocumentChunk(
                    content=current_chunk.strip(),
                    metadata={"source_title": title, "section_title": title},
                )
            )

        return chunks

    def _split_by_sentences(self, text: str, title: str = "") -> List[DocumentChunk]:
        """按句子分割大文本"""
        # 简单按句号、问号、感叹号分割
        sentence_pattern = re.compile(r"(?<=[。！？.?!])\s*")
        sentences = sentence_pattern.split(text)

        chunks = []
        current_chunk = ""
        current_size = 0

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            sentence_size = len(sentence)

            if current_size + sentence_size + 1 > self.max_chunk_size:
                if current_chunk:
                    chunks.append(
                        DocumentChunk(
                            content=current_chunk.strip(),
                            metadata={"source_title": title, "section_title": title},
                        )
                    )
                    overlap_text = current_chunk[-self.chunk_overlap:] if len(current_chunk) > self.chunk_overlap else current_chunk
                    current_chunk = overlap_text + sentence
                    current_size = len(current_chunk)
                else:
                    # 单个句子就太长，直接截断
                    chunks.append(
                        DocumentChunk(
                            content=sentence[: self.max_chunk_size].strip(),
                            metadata={"source_title": title, "section_title": title},
                        )
                    )
                    current_chunk = ""
                    current_size = 0
            else:
                current_chunk = (current_chunk + " " + sentence).strip() if current_chunk else sentence
                current_size += sentence_size + 1

        if current_chunk.strip():
            chunks.append(
                DocumentChunk(
                    content=current_chunk.strip(),
                    metadata={"source_title": title, "section_title": title},
                )
            )

        return chunks

    def _html_to_text(self, html: str) -> str:
        """简单的 HTML → Markdown 转换"""
        import re

        # 移除 script 和 style 标签
        html = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL | re.IGNORECASE)
        html = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.DOTALL | re.IGNORECASE)

        # 转换标题
        html = re.sub(r"<h1[^>]*>(.*?)</h1>", r"# \1\n", html, flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r"<h2[^>]*>(.*?)</h2>", r"## \1\n", html, flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r"<h3[^>]*>(.*?)</h3>", r"### \1\n", html, flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r"<h([4-6])[^>]*>(.*?)</h\1>", r"#### \1\n", html, flags=re.IGNORECASE | re.DOTALL)

        # 转换段落
        html = re.sub(r"<p[^>]*>(.*?)</p>", r"\1\n\n", html, flags=re.IGNORECASE | re.DOTALL)

        # 转换列表
        html = re.sub(r"<li[^>]*>(.*?)</li>", r"- \1\n", html, flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r"<ul[^>]*>", "\n", html, flags=re.IGNORECASE)
        html = re.sub(r"</ul>", "\n", html, flags=re.IGNORECASE)
        html = re.sub(r"<ol[^>]*>", "\n", html, flags=re.IGNORECASE)
        html = re.sub(r"</ol>", "\n", html, flags=re.IGNORECASE)

        # 转换代码块
        html = re.sub(r"<pre[^>]*><code[^>]*>(.*?)</code></pre>", r"```\n\1\n```\n", html, flags=re.IGNORECASE | re.DOTALL)
        html = re.sub(r"<code[^>]*>(.*?)</code>", r"`\1`", html, flags=re.IGNORECASE | re.DOTALL)

        # 转换链接
        html = re.sub(r"<a[^>]*href=[\"']([^\"']*)[\"'][^>]*>(.*?)</a>", r"[\2](\1)", html, flags=re.IGNORECASE | re.DOTALL)

        # 移除剩余 HTML 标签
        html = re.sub(r"<[^>]+>", "", html)

        # 转换 HTML 实体
        html = html.replace("&nbsp;", " ")
        html = html.replace("&lt;", "<")
        html = html.replace("&gt;", ">")
        html = html.replace("&amp;", "&")
        html = html.replace("&quot;", '"')
        html = html.replace("&#39;", "'")
        html = html.replace("&mdash;", "—")
        html = html.replace("&ndash;", "–")

        # 清理多余空白
        html = re.sub(r"[ \t]+", " ", html)
        html = re.sub(r"\n{3,}", "\n\n", html)

        return html.strip()
