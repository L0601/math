#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最简单的共享 AI 配置调用示例
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from openai import OpenAI

from common.ai_config import load_ai_config, get_openai_base_url


def simple_ai_call():
    """最简单的 AI 调用示例"""
    ai_config = load_ai_config()
    if not ai_config.api_key:
        print("请先在 common/ai_config.py 中设置 api_key")
        return None

    client = OpenAI(
        api_key=ai_config.api_key,
        base_url=get_openai_base_url(ai_config.host)
    )
    response = client.chat.completions.create(
        model=ai_config.model,
        messages=[{"role": "user", "content": "你好，请简单介绍一下数学之美。"}],
        max_tokens=min(ai_config.max_tokens, 200),
        temperature=ai_config.temperature,
    )
    print(response.choices[0].message.content)
    return response


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("最简单的 AI 调用示例")
    print("=" * 60)
    simple_ai_call()
