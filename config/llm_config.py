# -*- coding: utf-8 -*-
"""
LLM Configuration for Ascend PyTorch Migration Assistant
MiniMax API (Anthropic-compatible)

配置优先级: 环境变量 > 本文件配置
"""

import os

# MiniMax API Configuration
LLM_CONFIG = {
    # API 基础 URL - MiniMax Anthropic 兼容 API
    "base_url": os.environ.get("ANTHROPIC_BASE_URL", "https://api.minimaxi.com/anthropic/v1"),

    # API Key - 支持环境变量覆盖
    "api_key": os.environ.get("ANTHROPIC_AUTH_TOKEN") or "sk-cp-NRGJdQ9uG7oKpU-9ZqBMVfRO2RJn-4CPsxlXET2CVrGkmtyvbH2EfJBTYDLNazpdVR3PtuqY4IllnEEqQTz4QRaxp5N952Z7NCCXE0N0zk_FRevGcJevlko",

    # 模型名称
    "model": os.environ.get("ANTHROPIC_MODEL", "MiniMax-M2.7"),

    # 生成参数
    "max_tokens": 4096,
    "temperature": 0.7,

    # 请求超时(秒)
    "timeout": 120,
}


def get_llm_config():
    """获取 LLM 配置"""
    return LLM_CONFIG


def update_llm_config(**kwargs):
    """更新 LLM 配置"""
    LLM_CONFIG.update(kwargs)


def get_api_key():
    """获取 API Key"""
    return LLM_CONFIG.get("api_key")


def get_base_url():
    """获取 API Base URL"""
    return LLM_CONFIG.get("base_url")


def get_model():
    """获取模型名称"""
    return LLM_CONFIG.get("model")
