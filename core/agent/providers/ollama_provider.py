# -*- coding: utf-8 -*-
"""
Ollama 本地 LLM Provider
支持本地部署的 LLM（如 qwen2.5-coder）
"""

import requests
from typing import List, Dict, Any
from core.agent.providers.base import LLMProvider


class OllamaProvider(LLMProvider):
    """Ollama 本地 LLM Provider"""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen2.5-coder:14b",
        embedding_model: str = "nomic-embed-text",
        timeout: int = 180,
    ):
        """
        初始化 Ollama Provider

        Args:
            base_url: Ollama 服务地址
            model: 对话模型名称
            embedding_model: 嵌入模型名称
            timeout: 请求超时（秒）
        """
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.embedding_model = embedding_model
        self.timeout = timeout

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.1,
        stream: bool = False,
    ) -> str:
        """发送对话请求到 Ollama"""
        url = f"{self.base_url}/api/chat"

        # 转换消息格式
        ollama_messages = []
        for msg in messages:
            ollama_messages.append(
                {
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", ""),
                }
            )

        payload = {
            "model": self.model,
            "messages": ollama_messages,
            "stream": stream,
            "options": {
                "temperature": temperature,
            },
        }

        try:
            response = requests.post(url, json=payload, timeout=self.timeout, stream=stream)
            response.raise_for_status()

            if stream:
                result_chunks = []
                for line in response.iter_lines():
                    if line:
                        import json
                        data = json.loads(line)
                        content = data.get("message", {}).get("content", "")
                        if content:
                            result_chunks.append(content)
                        if data.get("done", False):
                            break
                return "".join(result_chunks)
            else:
                result = response.json()
                return result.get("message", {}).get("content", "")

        except Exception as e:
            raise RuntimeError(f"Ollama chat 失败: {str(e)}")

    def embeddings(self, texts: List[str]) -> List[List[float]]:
        """获取嵌入向量（使用 Ollama embedding API）"""
        url = f"{self.base_url}/api/embeddings"

        embeddings = []
        for text in texts:
            payload = {
                "model": self.embedding_model,
                "prompt": text,
            }
            try:
                response = requests.post(url, json=payload, timeout=self.timeout)
                response.raise_for_status()
                result = response.json()
                embeddings.append(result.get("embedding", []))
            except Exception as e:
                raise RuntimeError(f"Ollama embeddings 失败 (text={text[:50]}...): {str(e)}")

        return embeddings

    def is_available(self) -> bool:
        """检查 Ollama 是否可用"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception:
            return False
