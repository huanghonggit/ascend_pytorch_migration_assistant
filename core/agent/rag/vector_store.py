# -*- coding: utf-8 -*-
"""
FAISS 向量存储
提供文档嵌入和相似度检索
"""

import os
import pickle
import numpy as np
from typing import List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class DocumentChunk:
    """文档片段"""
    content: str
    metadata: dict
    embedding: Optional[np.ndarray] = None


class VectorStore:
    """
    基于 FAISS 的向量存储
    支持添加文档、相似度检索
    """

    def __init__(self, index_path: str = None, embedding_dim: int = 768):
        """
        初始化向量存储

        Args:
            index_path: FAISS 索引文件路径
            embedding_dim: 嵌入向量维度
        """
        self.embedding_dim = embedding_dim
        self.index_path = index_path

        # 文档内容列表
        self.documents: List[DocumentChunk] = []

        # FAISS 索引（延迟加载）
        self._index = None
        self._index_loaded = False

    def _get_index(self):
        """懒加载 FAISS 索引"""
        if not self._index_loaded:
            try:
                import faiss
                self._index = faiss.IndexFlatL2(self.embedding_dim)
                self._index_loaded = True

                # 如果有保存的索引文件，加载它
                if self.index_path and os.path.exists(self.index_path):
                    try:
                        self._index = faiss.read_index(self.index_path)
                    except Exception:
                        pass
            except ImportError:
                # faiss 未安装，使用内存模式
                self._index = None
                self._index_loaded = True

        return self._index

    def add_documents(
        self,
        documents: List[DocumentChunk],
        embeddings: np.ndarray,
    ):
        """
        添加文档和嵌入向量到存储

        Args:
            documents: 文档片段列表
            embeddings: 对应的嵌入向量 (N, embedding_dim)
        """
        index = self._get_index()

        if index is None:
            # faiss 未安装，仅保存文档
            for doc, emb in zip(documents, embeddings):
                doc.embedding = emb
                self.documents.append(doc)
            return

        # 转换为 float32
        embeddings = np.array(embeddings, dtype=np.float32)

        # 添加到索引
        index.add(embeddings)

        # 保存文档
        for doc, emb in zip(documents, embeddings):
            doc.embedding = emb
            self.documents.append(doc)

    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Tuple[DocumentChunk, float]]:
        """
        搜索最相似的文档

        Args:
            query_embedding: 查询向量 (embedding_dim,)
            top_k: 返回数量

        Returns:
            List[(DocumentChunk, distance)] 按距离排序
        """
        index = self._get_index()

        if index is None or index.ntotal == 0:
            return []

        # 转换为 (1, embedding_dim) 的格式
        query = np.array(query_embedding, dtype=np.float32).reshape(1, -1)

        # 搜索
        distances, indices = index.search(query, min(top_k, index.ntotal))

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents):
                results.append((self.documents[idx], float(dist)))

        return results

    def save(self, path: str = None):
        """保存索引到磁盘"""
        if path:
            self.index_path = path

        if not self.index_path:
            return

        index = self._get_index()
        if index is not None and index.ntotal > 0:
            try:
                import faiss
                faiss.write_index(index, self.index_path)

                # 保存文档
                doc_path = self.index_path + ".docs.pkl"
                with open(doc_path, "wb") as f:
                    pickle.dump(self.documents, f)
            except ImportError:
                pass

    def load(self, path: str):
        """从磁盘加载索引"""
        if not os.path.exists(path):
            return

        self.index_path = path

        try:
            import faiss
            self._index = faiss.read_index(path)
            self._index_loaded = True

            # 加载文档
            doc_path = path + ".docs.pkl"
            if os.path.exists(doc_path):
                with open(doc_path, "rb") as f:
                    self.documents = pickle.load(f)
        except ImportError:
            # faiss 未安装，仅加载文档
            doc_path = path + ".docs.pkl"
            if os.path.exists(doc_path):
                with open(doc_path, "rb") as f:
                    self.documents = pickle.load(f)
            self._index_loaded = True

    @property
    def document_count(self) -> int:
        return len(self.documents)

    def clear(self):
        """清空所有文档"""
        self.documents.clear()
        try:
            import faiss
            self._index = faiss.IndexFlatL2(self.embedding_dim)
        except ImportError:
            self._index = None
