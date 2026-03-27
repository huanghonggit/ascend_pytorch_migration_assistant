# -*- coding: utf-8 -*-
"""
Tool 抽象基类
定义所有 Agent 工具的通用接口
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class ToolResult:
    """工具执行结果"""

    success: bool
    content: str = ""
    error: Optional[str] = None
    data: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "content": self.content,
            "error": self.error,
            "data": self.data,
        }


class BaseTool(ABC):
    """Tool 抽象基类"""

    # 工具名称（LLM 通过此名称调用）
    name: str = ""

    # 工具描述（供 LLM 理解工具用途）
    description: str = ""

    # 工具参数模式（JSON Schema）
    parameters: Dict[str, Any] = {}

    @abstractmethod
    def execute(self, **kwargs) -> ToolResult:
        """
        执行工具

        Args:
            **kwargs: 工具参数（与 self.parameters 对应）

        Returns:
            ToolResult: 执行结果
        """
        pass

    def get_schema(self) -> Dict[str, Any]:
        """
        获取工具的 JSON Schema 定义
        用于 LLM Function Calling
        """
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }
