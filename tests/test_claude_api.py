#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
兼容保留文件名的共享 AI 配置测试
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from openai import OpenAI

from common.ai_config import load_ai_config, get_openai_base_url


def test_claude_api():
    """使用共享 AI 配置做一次基础连通性测试"""
    ai_config = load_ai_config()
    if not ai_config.api_key:
        print("请先在 common/ai_config.py 中设置 api_key")
        return False

    client = OpenAI(
        api_key=ai_config.api_key,
        base_url=get_openai_base_url(ai_config.host)
    )
    try:
        response = client.chat.completions.create(
            model=ai_config.model,
            messages=[{"role": "user", "content": "请用一句话介绍你自己。"}],
            max_tokens=min(ai_config.max_tokens, 128),
            temperature=ai_config.temperature,
        )
        print(response.choices[0].message.content)
        return True
    except Exception as e:
        print(f"测试失败: {e}")
        return False


if __name__ == '__main__':
    success = test_claude_api()
    if success:
        print("✓ 基础测试通过")
