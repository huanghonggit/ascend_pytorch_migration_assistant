# -*- coding: utf-8 -*-
"""
Ascend PyTorch Migration Assistant - LLM Agent 模块
提供基于大模型的智能迁移推理能力
"""

import os
from core.agent.llm_agent import OrchestrationAgent, get_orchestration_agent

# 获取默认 API Key（支持环境变量覆盖）
DEFAULT_API_KEY = os.environ.get(
    "ANTHROPIC_AUTH_TOKEN"
) or "sk-cp-NRGJdQ9uG7oKpU-9ZqBMVfRO2RJn-4CPsxlXET2CVrGkmtyvbH2EfJBTYDLNazpdVR3PtuqY4IllnEEqQTz4QRaxp5N952Z7NCCXE0N0zk_FRevGcJevlko"

DEFAULT_BASE_URL = os.environ.get(
    "ANTHROPIC_BASE_URL"
) or "https://api.minimaxi.com/anthropic"

# 为了兼容旧代码，提供别名
Agent = OrchestrationAgent


def get_agent(
    api_key: str = None,
    base_url: str = None,
    model: str = None,
    provider: str = "minimax",
) -> OrchestrationAgent:
    """
    获取 Agent 实例。

    Args:
        api_key: API 密钥（None 则使用默认）
        base_url: API Base URL（None 则使用默认）
        model: 模型名称（None 则使用默认）
        provider: Provider 类型，默认 minimax
    """
    return OrchestrationAgent(
        llm_provider=provider,
        api_key=api_key or DEFAULT_API_KEY,
        base_url=base_url or DEFAULT_BASE_URL,
        model=model,
    )


__all__ = [
    "OrchestrationAgent",
    "get_orchestration_agent",
    "Agent",
    "get_agent",
]
