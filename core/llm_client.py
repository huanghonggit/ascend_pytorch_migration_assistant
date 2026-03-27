# -*- coding: utf-8 -*-
"""
LLM Client for Ascend PyTorch Migration Assistant
支持 MiniMax API (Anthropic Messages API 兼容)
纯 requests 实现，无需额外 SDK 依赖
"""

import sys
import os
import requests
from pathlib import Path
from typing import Optional, List, Dict, Any

# Add project root to path
_project_root = Path(__file__).parent.parent
sys.path.insert(0, str(_project_root))


def get_default_config() -> Dict[str, Any]:
    """获取默认配置"""
    return {
        "base_url": os.environ.get(
            "ANTHROPIC_BASE_URL",
            "https://api.minimaxi.com/anthropic/v1"
        ),
        "api_key": os.environ.get(
            "ANTHROPIC_AUTH_TOKEN",
            "sk-cp-NRGJdQ9uG7oKpU-9ZqBMVfRO2RJn-4CPsxlXET2CVrGkmtyvbH2EfJBTYDLNazpdVR3PtuqY4IllnEEqQTz4QRaxp5N952Z7NCCXE0N0zk_FRevGcJevlko"
        ),
        "model": os.environ.get("ANTHROPIC_MODEL", "MiniMax-M2.7"),
        "max_tokens": 4096,
        "temperature": 0.7,
        "timeout": 120,
    }


class LLMClient:
    """
    LLM 客户端
    支持 MiniMax API (兼容 Anthropic Messages API)
    纯 requests 实现
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """初始化 LLM 客户端"""
        self.config = config or get_default_config()

        # 确保 base_url 正确
        base_url = self.config.get("base_url", "https://api.minimaxi.com/anthropic/v1")
        if not base_url.rstrip("/").endswith("/v1"):
            base_url = base_url.rstrip("/") + "/v1"
        self.base_url = base_url

        self.api_key = self.config.get("api_key")
        self.model = self.config.get("model", "MiniMax-M2.7")
        self.max_tokens = self.config.get("max_tokens", 4096)
        self.temperature = self.config.get("temperature", 0.7)
        self.timeout = self.config.get("timeout", 120)

        # 验证 API Key
        if not self.api_key:
            raise ValueError(
                "API Key not found. Please set ANTHROPIC_AUTH_TOKEN environment variable "
                "or check config/llm_config.py"
            )

    def _make_request(self, messages: List[Dict], system: Optional[str] = None) -> Dict:
        """
        发送 API 请求

        Args:
            messages: 消息列表
            system: 系统提示

        Returns:
            API 响应字典
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
            "x-api-id": "anthropic-messages",  # MiniMax 特定 header
        }

        payload = {
            "model": self.model,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "messages": messages,
        }

        if system:
            payload["system"] = system

        url = f"{self.base_url}/messages"

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=self.timeout
        )

        response.raise_for_status()
        return response.json()

    def chat(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        system: Optional[str] = None,
    ) -> str:
        """
        发送聊天请求

        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            model: 模型名称
            max_tokens: 最大 token 数
            temperature: 温度参数
            system: 系统提示

        Returns:
            模型生成的文本
        """
        # 保存原始配置
        original_model = self.model
        original_max_tokens = self.max_tokens
        original_temperature = self.temperature

        # 应用临时配置
        if model:
            self.model = model
        if max_tokens:
            self.max_tokens = max_tokens
        if temperature is not None:
            self.temperature = temperature

        try:
            response = self._make_request(messages, system)

            # 解析 MiniMax API 响应格式
            # content 是一个列表，可能包含 thinking 和 text 两种类型
            content_list = response.get("content", [])
            for item in content_list:
                if item.get("type") == "text":
                    return item.get("text", "")

            # 如果没有找到 text 类型，返回空字符串
            return ""

        finally:
            # 恢复原始配置
            self.model = original_model
            self.max_tokens = original_max_tokens
            self.temperature = original_temperature

    def analyze_code(self, code: str, task: str = "migration") -> str:
        """
        分析代码

        Args:
            code: Python 代码
            task: 任务类型 (migration, review, optimize)

        Returns:
            分析结果
        """
        system_prompts = {
            "migration": """你是一个专业的 PyTorch CUDA 到昇腾 NPU 代码迁移助手。
请分析提供的代码，识别需要迁移的 CUDA API，并给出迁移建议。
始终确保迁移建议来自昇腾官方文档。""",
            "review": """你是一个专业的代码审查专家，专注于 GPU 到 NPU 迁移。
请审查代码的 NPU 适配性，识别潜在问题。""",
            "optimize": """你是一个性能优化专家，专注于昇腾 NPU 平台。
请分析代码性能瓶颈并给出优化建议。"""
        }

        system = system_prompts.get(task, system_prompts["migration"])

        messages = [
            {"role": "user", "content": f"请分析以下代码:\n\n```{code}\n```"}
        ]

        return self.chat(messages, system=system)

    def test_connection(self) -> Dict[str, Any]:
        """
        测试 API 连接

        Returns:
            测试结果字典
        """
        try:
            if not self.api_key:
                return {
                    "success": False,
                    "error": "API Key is not set. Please check your configuration.",
                    "model": self.model,
                    "base_url": self.base_url,
                }

            response = self.chat(
                messages=[{"role": "user", "content": "Hello, please respond with 'OK' if you can understand me."}],
                max_tokens=50,
                temperature=0
            )

            return {
                "success": True,
                "response": response,
                "model": self.model,
                "base_url": self.base_url,
            }
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "Request timeout. Please check your network connection.",
                "model": self.model,
                "base_url": self.base_url,
            }
        except requests.exceptions.ConnectionError as e:
            return {
                "success": False,
                "error": f"Connection error: {str(e)}",
                "model": self.model,
                "base_url": self.base_url,
            }
        except requests.exceptions.HTTPError as e:
            return {
                "success": False,
                "error": f"HTTP error {e.response.status_code}: {str(e)}",
                "model": self.model,
                "base_url": self.base_url,
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "model": self.model,
                "base_url": self.base_url,
            }


# 全局客户端实例
_llm_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """获取 LLM 客户端实例"""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client


def reset_llm_client():
    """重置 LLM 客户端实例"""
    global _llm_client
    _llm_client = None
