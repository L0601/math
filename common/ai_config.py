#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全项目共享的 AI 配置
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class AIConfig:
    """AI解析配置"""

    host: str = "http://127.0.0.1:1234"
    api_key: str = ""
    model: str = "qwen3.5-2b"
    max_tokens: int = 5000
    temperature: float = 0.1
    rate_limit_interval: int = 0


def load_ai_config() -> AIConfig:
    """加载AI配置"""
    return AIConfig()


def get_openai_base_url(host: str) -> str:
    """
    规范化 OpenAI 兼容接口地址
    未显式带 /v1 时自动补齐
    """
    normalized = host.rstrip('/')
    if normalized.endswith('/v1'):
        return normalized
    return f"{normalized}/v1"
