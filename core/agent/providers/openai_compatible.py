# -*- coding: utf-8 -*-
"""
OpenAI 兼容 Provider
支持 OpenAI、硅基流动、华为云等 OpenAI-compatible API
"""

import requests
from typing import List, Dict, Any
from core.agent.providers.base import LLMProvider


class OpenAICompatibleProvider(LLMProvider):
    """OpenAI 兼容格式的 LLM Provider"""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.openai.com/v1",
        model: str = "gpt-4",
        timeout: int = 120,
    ):
        """
        初始化 OpenAI 兼容 Provider

        Args:
            api_key: API 密钥
            base_url: API 基础 URL
            model: 模型名称
            timeout: 超时时间
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.1,
        stream: bool = False,
    ) -> str:
        """发送对话请求"""
        url = f"{self.base_url}/chat/completions"
        headers = self._get_headers()

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "stream": stream,
        }

        try:
            response = requests.post(
                url, headers=headers, json=payload, timeout=self.timeout, stream=stream
            )
            response.raise_for_status()

            if stream:
                result_chunks = []
                for line in response.iter_lines():
                    if line:
                        line_text = line.decode("utf-8")
                        if line_text.startswith("data: "):
                            data_str = line_text[6:]
                            if data_str.strip() == "[DONE]":
                                break
                            try:
                                import json
                                data = json.loads(data_str)
                                delta = data.get("choices", [{}])[0].get("delta", {})
                                content = delta.get("content", "")
                                if content:
                                    result_chunks.append(content)
                            except Exception:
                                pass
                return "".join(result_chunks)
            else:
                result = response.json()
                choices = result.get("choices", [])
                if choices:
                    return choices[0].get("message", {}).get("content", "")
                return ""

        except Exception as e:
            raise RuntimeError(f"OpenAI-compatible chat 失败: {str(e)}")

    def embeddings(self, texts: List[str]) -> List[List[float]]:
        """获取嵌入向量"""
        url = f"{self.base_url}/embeddings"
        headers = self._get_headers()

        payload = {
            "model": "text-embedding-ada-002",
            "input": texts,
        }

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
            response.raise_for_status()
            result = response.json()

            embeddings = result.get("data", [])
            sorted_embeddings = sorted(embeddings, key=lambda x: x.get("input_index", 0))
            return [item.get("embedding", []) for item in sorted_embeddings]

        except Exception as e:
            raise RuntimeError(f"OpenAI-compatible embeddings 失败: {str(e)}")

    def is_available(self) -> bool:
        """检查 API 是否可用"""
        try:
            self.chat([{"role": "user", "content": "hi"}], temperature=0.1)
            return True
        except Exception:
            return False
