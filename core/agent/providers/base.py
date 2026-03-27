# -*- coding: utf-8 -*-
"""
LLM Provider 抽象基类
定义统一接口，所有 Provider 实现需继承此类
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class LLMProvider(ABC):
    """LLM Provider 抽象基类"""

    @abstractmethod
    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.1,
        stream: bool = False,
    ) -> str:
        """
        发送对话请求

        Args:
            messages: 消息列表，格式 [{"role": "user/assistant/system", "content": "..."}]
            temperature: 温度参数（越低越确定性）
            stream: 是否流式返回

        Returns:
            LLM 响应文本
        """
        pass

    @abstractmethod
    def embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        获取文本嵌入向量

        Args:
            texts: 文本列表

        Returns:
            嵌入向量列表
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """检查 Provider 是否可用（API 连接正常）"""
        pass

    def chat_with_tools(
        self,
        messages: List[Dict[str, str]],
        tools: List[Dict[str, Any]],
        tool_choice: str = "auto",
    ) -> Dict[str, Any]:
        """
        携带工具的对话请求（Tool Use / Function Calling）

        默认实现通过 chat 模拟，若 Provider 支持原生 Function Calling，
        则覆盖此方法。

        Args:
            messages: 消息列表
            tools: 工具定义列表
            tool_choice: 工具选择策略

        Returns:
            {"finish_reason": "stop/tool_calls", "content": "...", "tool_calls": [...]}
        """
        # 默认实现：纯聊天，不带工具
        content = self.chat(messages)
        return {
            "finish_reason": "stop",
            "content": content,
            "tool_calls": [],
        }
