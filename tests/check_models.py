#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查当前 AI 配置下可用的模型
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from common.ai_config import load_ai_config, get_openai_base_url
from openai import OpenAI

ai_config = load_ai_config()
client = OpenAI(
    api_key=ai_config.api_key,
    base_url=get_openai_base_url(ai_config.host)
)

print("=" * 70)
print("查询可用的 AI 模型")
print("=" * 70)

try:
    print("\n正在获取模型列表...\n")

    for model in client.models.list():
        print(f"模型名称: {model.id}")
        print()

except Exception as e:
    print(f"错误: {e}")

print("=" * 70)
print("提示: 具体调用默认使用 common/ai_config.py 中的 model 配置")
print("=" * 70)
