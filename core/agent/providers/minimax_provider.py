# -*- coding: utf-8 -*-
"""
MiniMax M2.7 API Provider (Anthropic Messages API 兼容)
"""

import requests
from typing import List, Dict, Any, Optional

from core.agent.providers.base import LLMProvider


class MiniMaxProvider(LLMProvider):
    """MiniMax M2.7 LLM Provider — Anthropic Messages API 格式"""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.minimaxi.com/anthropic",
        model: str = "MiniMax-M2.7",
        timeout: int = 120,
    ):
        """
        初始化 MiniMax Provider

        Args:
            api_key: MiniMax API 密钥
            base_url: API 基础 URL（Anthropic 格式）
            model: 模型名称
            timeout: 请求超时时间（秒）
        """
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01",
        }

    def _get_endpoint(self) -> str:
        return f"{self.base_url}/v1/messages"

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.1,
        stream: bool = False,
    ) -> str:
        """
        发送对话请求到 MiniMax（Anthropic Messages API）

        Args:
            messages: 消息列表 [{"role": "user/assistant/system", "content": "..."}]
            temperature: 温度参数
            stream: 是否流式返回

        Returns:
            LLM 响应文本
        """
        url = self._get_endpoint()
        headers = self._get_headers()

        # 将消息格式转换为 Anthropic 格式
        anthropic_messages, system_content = self._convert_to_anthropic_messages(messages)

        payload = {
            "model": self.model,
            "messages": anthropic_messages,
            "max_tokens": 4096,
            "temperature": temperature,
        }

        # Anthropic API: system 必须作为 top-level 参数
        if system_content:
            payload["system"] = system_content

        if stream:
            return self._stream_response(url, headers, payload)

        try:
            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=self.timeout,
                stream=False,
            )
            response.raise_for_status()
            result = response.json()

            return self._parse_response(result)

        except requests.exceptions.Timeout:
            raise TimeoutError(f"MiniMax API 请求超时（{self.timeout}秒）")
        except requests.exceptions.HTTPError as e:
            raise RuntimeError(
                f"MiniMax API HTTP 错误: {e.response.status_code} - {e.response.text}"
            )
        except Exception as e:
            raise RuntimeError(f"MiniMax API 请求失败: {str(e)}")

    def _convert_to_anthropic_messages(
        self, messages: List[Dict[str, str]]
    ) -> tuple[List[Dict[str, Any]], str]:
        """
        将通用消息格式转换为 Anthropic 格式。

        Returns:
            (anthropic_messages, system_content): 转换后的消息列表和 system 内容（空字符串表示无）
        """
        anthropic_messages = []
        system_content = ""

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            # system 消息 → 提取为 top-level system 参数
            if role == "system":
                system_content = content
                continue

            # 映射 role
            if role == "assistant":
                mapped_role = "assistant"
            elif role == "tool":
                mapped_role = "user"  # tool 结果作为 user 消息
            else:
                mapped_role = "user"

            anthropic_messages.append({
                "role": mapped_role,
                "content": content,
            })

        return anthropic_messages, system_content

    def _parse_response(self, result: Dict[str, Any]) -> str:
        """解析 Anthropic 格式的响应"""
        content_blocks = result.get("content", [])

        text_parts = []
        for block in content_blocks:
            block_type = block.get("type", "")
            if block_type == "text":
                text_parts.append(block.get("text", ""))
            elif block_type == "thinking":
                # 跳过思考过程，只取最终回答
                pass

        return "\n".join(text_parts).strip()

    def _stream_response(self, url: str, headers: Dict, payload: Dict):
        """
        处理流式响应（生成器，逐步 yield 文本块）
        Yields:
            str: 文本片段
        """
        payload["stream"] = True
        try:
            response = requests.post(
                url, headers=headers, json=payload, timeout=self.timeout, stream=True
            )
            response.raise_for_status()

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
                            # 流式 Anthropic 格式：delta 包含 text 或 thinking
                            delta = data.get("delta", {})
                            if isinstance(delta, dict):
                                content = delta.get("text", delta.get("thinking", ""))
                            else:
                                content = str(delta)
                            if content:
                                yield content
                        except Exception:
                            pass
        except Exception as e:
            raise RuntimeError(f"MiniMax 流式请求失败: {str(e)}")

    def chat_stream(self, messages: List[Dict[str, str]], temperature: float = 0.1):
        """
        流式对话请求（生成器，逐步 yield 文本块）
        适用于最终用户可见的流式输出

        Yields:
            str: 文本片段
        """
        url = self._get_endpoint()
        headers = self._get_headers()
        anthropic_messages, system_content = self._convert_to_anthropic_messages(messages)

        payload = {
            "model": self.model,
            "messages": anthropic_messages,
            "max_tokens": 4096,
            "temperature": temperature,
        }

        # Anthropic API: system 必须作为 top-level 参数
        if system_content:
            payload["system"] = system_content

        yield from self._stream_response(url, headers, payload)

    def chat_with_tools(
        self,
        messages: List[Dict[str, str]],
        tools: List[Dict[str, Any]] = None,
        tool_choice: str = "auto",
    ) -> Dict[str, Any]:
        """
        携带工具的对话请求（Function Calling / Tool Use）
        MiniMax M2.7 Anthropic API 支持 tool_use
        """
        url = self._get_endpoint()
        headers = self._get_headers()

        anthropic_messages, system_content = self._convert_to_anthropic_messages(messages)

        payload = {
            "model": self.model,
            "messages": anthropic_messages,
            "max_tokens": 4096,
            "temperature": 0.1,
        }

        # Anthropic API: system 必须作为 top-level 参数
        if system_content:
            payload["system"] = system_content

        if tools:
            # 转换 tools 为 Anthropic tool_use 格式
            payload["tools"] = self._convert_tools(tools)

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
            response.raise_for_status()
            result = response.json()

            # 检查是否有 tool_use
            content_blocks = result.get("content", [])
            tool_calls = []

            for block in content_blocks:
                if block.get("type") == "tool_use":
                    tool_calls.append({
                        "id": block.get("id", ""),
                        "type": "function",
                        "function": {
                            "name": block.get("name", ""),
                            "arguments": block.get("input", {}),
                        },
                    })

            if tool_calls:
                return {
                    "finish_reason": result.get("stop_reason", "tool_calls"),
                    "content": self._parse_response(result),
                    "tool_calls": tool_calls,
                }

            return {
                "finish_reason": result.get("stop_reason", "stop"),
                "content": self._parse_response(result),
                "tool_calls": [],
            }

        except Exception as e:
            raise RuntimeError(f"MiniMax chat_with_tools 失败: {str(e)}")

    def _convert_tools(self, tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """将通用工具格式转换为 Anthropic tool_use 格式"""
        converted = []
        for tool in tools:
            func = tool.get("function", {})
            converted.append(
                {
                    "name": func.get("name", ""),
                    "description": func.get("description", ""),
                    "input_schema": func.get("parameters", {"type": "object", "properties": {}}),
                }
            )
        return converted

    def embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        获取文本嵌入向量
        MiniMax M2.7 可能不支持 embeddings，用备选方案
        """
        # 尝试使用 MiniMax embedding API
        try:
            url = f"{self.base_url}/v1/embeddings"
            headers = self._get_headers()
            payload = {"model": "embo", "input": texts}

            response = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
            response.raise_for_status()
            result = response.json()

            embeddings = result.get("data", [])
            sorted_embeddings = sorted(embeddings, key=lambda x: x.get("input_index", 0))
            return [item.get("embedding", []) for item in sorted_embeddings]
        except Exception:
            # 降级：返回零向量
            import numpy as np
            return [np.zeros(768).tolist() for _ in texts]

    def is_available(self) -> bool:
        """检查 MiniMax API 是否可用"""
        try:
            self.chat([{"role": "user", "content": "hi"}], temperature=0.1)
            return True
        except Exception:
            return False
