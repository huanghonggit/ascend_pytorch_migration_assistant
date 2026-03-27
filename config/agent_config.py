# -*- coding: utf-8 -*-
"""
Agent 配置
定义 LLM Agent 的默认配置
"""

import os

# LLM Provider 配置
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "minimax")  # minimax / ollama / openai

# MiniMax 配置
MINIMAX_API_KEY = os.getenv(
    "MINIMAX_API_KEY",
    "sk-cp-NRGJdQ9uG7oKpU-9ZqBMVfRO2RJn-4CPsxlXET2CVrGkmtyvbH2EfJBTYDLNazpdVR3PtuqY4IllnEEqQTz4QRaxp5N952Z7NCCXE0N0zk_FRevGcJevlko"
)
MINIMAX_BASE_URL = os.getenv("MINIMAX_BASE_URL", "https://api.minimax.chat/v")
MINIMAX_MODEL = os.getenv("MINIMAX_MODEL", "MiniMax-M2.7")

# Ollama 配置（备选，本地部署）
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:14b")
OLLAMA_EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")

# OpenAI 配置（备选）
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")

# RAG 配置
ENABLE_RAG = os.getenv("ENABLE_RAG", "true").lower() == "true"
RAG_TOP_K = int(os.getenv("RAG_TOP_K", "5"))
RAG_CHUNK_SIZE = int(os.getenv("RAG_CHUNK_SIZE", "500"))
RAG_CHUNK_OVERLAP = int(os.getenv("RAG_CHUNK_OVERLAP", "50"))

# Agent 行为配置
SESSION_HISTORY_LIMIT = int(os.getenv("SESSION_HISTORY_LIMIT", "40"))
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.1"))  # 低温度保证准确性
MAX_REACT_ITERATIONS = int(os.getenv("MAX_REACT_ITERATIONS", "10"))

# 工具超时配置（秒）
TOOL_TIMEOUT = int(os.getenv("TOOL_TIMEOUT", "60"))

# 默认项目路径（用于演示）
DEFAULT_PROJECT_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "test_samples"
)


def get_llm_config(provider: str = None) -> dict:
    """获取当前 LLM Provider 的配置"""
    provider = provider or LLM_PROVIDER

    if provider == "minimax":
        return {
            "provider": "minimax",
            "api_key": MINIMAX_API_KEY,
            "model": MINIMAX_MODEL,
            "base_url": MINIMAX_BASE_URL,
        }
    elif provider == "ollama":
        return {
            "provider": "ollama",
            "model": OLLAMA_MODEL,
            "base_url": OLLAMA_BASE_URL,
            "embedding_model": OLLAMA_EMBEDDING_MODEL,
        }
    elif provider == "openai":
        return {
            "provider": "openai",
            "api_key": OPENAI_API_KEY,
            "model": OPENAI_MODEL,
            "base_url": OPENAI_BASE_URL,
        }
    else:
        raise ValueError(f"不支持的 Provider: {provider}")
