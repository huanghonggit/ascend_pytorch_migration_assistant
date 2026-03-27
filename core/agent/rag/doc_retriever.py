# -*- coding: utf-8 -*-
"""
文档检索器
基于向量检索的昇腾官方文档 RAG
"""

import os
import json
from typing import List, Optional
from pathlib import Path

from core.agent.rag.vector_store import VectorStore, DocumentChunk
from core.agent.rag.chunker import DocumentChunker
from core.agent.providers.minimax_provider import MiniMaxProvider
from core.agent.providers.ollama_provider import OllamaProvider


# 默认昇腾文档 URLs
DEFAULT_DOC_URLS = [
    "https://www.hiascend.com/document/detail/zh/Pytorch/730/ptmoddevg/trainingmigrguide/PT_LMTMOG_0002.html",
    "https://www.hiascend.com/document/detail/zh/Pytorch/730/apiguide/docs/zh/apiporting/npu_api_porting.html",
]


class DocRetriever:
    """
    昇腾文档检索器

    功能：
    1. 从昇腾官方文档抓取内容
    2. 分块处理
    3. 向量化存储
    4. 相似度检索
    """

    def __init__(
        self,
        index_dir: str = None,
        embedding_provider: str = "ollama",
        api_key: str = None,
        embedding_model: str = "nomic-embed-text",
    ):
        """
        Args:
            index_dir: 索引存储目录
            embedding_provider: 嵌入模型 Provider ("ollama" / "minimax")
            api_key: API 密钥（MiniMax 用）
            embedding_model: 嵌入模型名称
        """
        if index_dir is None:
            index_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "rag_index")
        self.index_dir = Path(index_dir)
        self.index_dir.mkdir(parents=True, exist_ok=True)

        self.embedding_provider = embedding_provider
        self.embedding_model = embedding_model
        self._api_key = api_key

        self.vector_store: Optional[VectorStore] = None
        self.chunker = DocumentChunker(max_chunk_size=500, chunk_overlap=50)
        self._initialized = False

    @property
    def embedding_client(self):
        """获取嵌入模型客户端"""
        if self.embedding_provider == "minimax":
            return MiniMaxProvider(
                api_key=self._api_key or "",
                model=self.embedding_model,
            )
        else:
            return OllamaProvider(
                model="dummy",  # Ollama chat model
                embedding_model=self.embedding_model,
            )

    def initialize(self, force_rebuild: bool = False):
        """
        初始化：加载或构建索引

        Args:
            force_rebuild: 是否强制重建索引
        """
        if self._initialized:
            return

        index_path = str(self.index_dir / "ascend_docs.index")

        # 尝试加载已有索引
        if not force_rebuild and os.path.exists(index_path):
            self.vector_store = VectorStore(index_path=index_path)
            self.vector_store.load(index_path)
            self._initialized = True
            return

        # 构建新索引
        self._build_index()
        self._initialized = True

    def _build_index(self):
        """构建文档索引"""
        print("正在构建昇腾文档 RAG 索引...")

        # 尝试加载已有文档
        docs_dir = self.index_dir / "documents"
        documents = []

        if docs_dir.exists():
            for doc_file in docs_dir.glob("*.json"):
                try:
                    with open(doc_file, "r", encoding="utf-8") as f:
                        doc_data = json.load(f)
                        chunk = DocumentChunk(
                            content=doc_data["content"],
                            metadata={
                                "source_url": doc_data.get("url", ""),
                                "source_title": doc_data.get("title", ""),
                            },
                        )
                        documents.append(chunk)
                except Exception:
                    pass

        if not documents:
            # 无本地文档，提示用户可以添加
            print(f"未找到本地文档，可将昇腾文档放入 {docs_dir} 目录")
            print("或调用 add_url() 方法添加文档")
            self.vector_store = VectorStore()
            return

        # 计算嵌入向量
        print(f"正在为 {len(documents)} 个文档片段计算嵌入向量...")
        texts = [doc.content for doc in documents]

        try:
            if self.embedding_provider == "minimax":
                embeddings_list = self.embedding_client.embeddings(texts)
            else:
                embeddings_list = self.embedding_client.embeddings(texts)
        except Exception as e:
            print(f"嵌入计算失败: {e}，将使用纯文本模式")
            self.vector_store = VectorStore()
            return

        # 转换并添加
        import numpy as np
        embeddings = np.array(embeddings_list, dtype=np.float32)

        self.vector_store = VectorStore(embedding_dim=embeddings.shape[1])
        self.vector_store.add_documents(documents, embeddings)

        # 保存索引
        index_path = str(self.index_dir / "ascend_docs.index")
        self.vector_store.index_path = index_path
        self.vector_store.save(index_path)

        print(f"索引构建完成，共 {self.vector_store.document_count} 个文档片段")

    def add_url(self, url: str, title: str = ""):
        """
        添加文档 URL

        Args:
            url: 昇腾文档 URL
            title: 文档标题
        """
        try:
            import requests
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            html = response.text

            # 分块
            chunks = self.chunker.chunk_html(html, source_url=url, source_title=title)

            if not chunks:
                print(f"无法从 {url} 提取内容")
                return

            # 保存文档
            docs_dir = self.index_dir / "documents"
            docs_dir.mkdir(parents=True, exist_ok=True)

            safe_name = url.split("/")[-1].replace(".html", "").replace("?", "_")
            for i, chunk in enumerate(chunks):
                doc_file = docs_dir / f"{safe_name}_chunk_{i}.json"
                with open(doc_file, "w", encoding="utf-8") as f:
                    json.dump(
                        {
                            "content": chunk.content,
                            "url": url,
                            "title": title or chunk.metadata.get("source_title", ""),
                            "chunk_index": i,
                        },
                        f,
                        ensure_ascii=False,
                    )

            print(f"已添加文档 {url}，共 {len(chunks)} 个片段")

            # 重建索引
            self._build_index(force_rebuild=True)

        except Exception as e:
            print(f"添加文档失败: {e}")

    def add_documents(self, documents: List[dict]):
        """
        直接添加文档数据

        Args:
            documents: [{"content": "...", "url": "...", "title": "..."}, ...]
        """
        chunks = []
        for doc in documents:
            chunk = DocumentChunk(
                content=doc["content"],
                metadata={
                    "source_url": doc.get("url", ""),
                    "source_title": doc.get("title", ""),
                },
            )
            chunks.append(chunk)

        # 保存
        docs_dir = self.index_dir / "documents"
        docs_dir.mkdir(parents=True, exist_ok=True)

        for i, chunk in enumerate(chunks):
            doc_file = docs_dir / f"doc_{i}.json"
            with open(doc_file, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "content": chunk.content,
                        "url": chunk.metadata.get("source_url", ""),
                        "title": chunk.metadata.get("source_title", ""),
                    },
                    f,
                    ensure_ascii=False,
                )

        self._build_index(force_rebuild=True)

    def retrieve(self, query: str, top_k: int = 5) -> List[dict]:
        """
        检索相关文档

        Args:
            query: 查询文本
            top_k: 返回数量

        Returns:
            [{"content": "...", "metadata": {...}, "score": ...}, ...]
        """
        if not self._initialized:
            self.initialize()

        if self.vector_store is None or self.vector_store.document_count == 0:
            return []

        # 计算查询嵌入
        try:
            embeddings = self.embedding_client.embeddings([query])
            query_embedding = embeddings[0]
        except Exception as e:
            print(f"嵌入计算失败: {e}")
            return []

        # 检索
        results = self.vector_store.search(query_embedding, top_k=top_k)

        return [
            {
                "content": chunk.content,
                "metadata": chunk.metadata,
                "score": float(score),
                "source_url": chunk.metadata.get("source_url", ""),
                "section_title": chunk.metadata.get("section_title", ""),
            }
            for chunk, score in results
        ]

    def is_ready(self) -> bool:
        """检查是否已准备好检索"""
        return (
            self._initialized
            and self.vector_store is not None
            and self.vector_store.document_count > 0
        )
