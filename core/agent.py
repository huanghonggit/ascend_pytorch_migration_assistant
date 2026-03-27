# -*- coding: utf-8 -*-
"""
core/agent.py - 兼容层
实际逻辑在 core.agent 包中
"""
import os

# 重新导出包中的内容
from core.agent import (
    OrchestrationAgent,
    get_orchestration_agent,
    Agent,
    get_agent,
    DEFAULT_API_KEY,
    DEFAULT_BASE_URL,
)

__all__ = [
    "OrchestrationAgent",
    "get_orchestration_agent",
    "Agent",
    "get_agent",
    "DEFAULT_API_KEY",
    "DEFAULT_BASE_URL",
]
