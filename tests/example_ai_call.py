#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI 调用示例：展示如何使用共享配置解析数学家数据
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from bs4 import BeautifulSoup
from openai import OpenAI

from common.ai_config import load_ai_config, get_openai_base_url
from src.utils.database import Database


def call_ai_example(biography_text: str, name_en: str, birth_year: int):
    """调用共享 AI 配置的完整示例"""
    ai_config = load_ai_config()
    if not ai_config.api_key:
        print("请先在 common/ai_config.py 中设置 api_key")
        return None

    client = OpenAI(
        api_key=ai_config.api_key,
        base_url=get_openai_base_url(ai_config.host)
    )
    prompt = f"""
请分析以下数学家的传记文本，提取并输出结构化的JSON数据。

# 输出要求
请严格按照以下JSON格式输出，不要添加任何解释性文字：

```json
{{
  "name_cn": "数学家的中文姓名",
  "gender": "性别(male/female/unknown)",
  "country_en": "国家（英文）",
  "country_cn": "国家（中文）",
  "university_en": "就读或任职的大学（英文，多个用;分隔）",
  "university_cn": "就读或任职的大学（中文，多个用;分隔）",
  "research_areas_en": "主要研究领域（英文，多个用;分隔）",
  "research_areas_cn": "主要研究领域（中文，多个用;分隔）"
}}
```

# 注意事项
1. 如果某个字段无法从文本中获取，请填写null
2. 性别如果无法判断，填写"unknown"
3. 只返回JSON，不要有其他文字

**英文姓名**: {name_en}
**出生年份**: {birth_year}

**传记正文**:
{biography_text}
"""

    try:
        response = client.chat.completions.create(
            model=ai_config.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=ai_config.max_tokens,
            temperature=ai_config.temperature,
        )
        response_text = response.choices[0].message.content.strip()
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        json_text = json_match.group(1) if json_match else response_text
        data = json.loads(json_text)
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return data
    except Exception as e:
        print(f"AI 调用失败: {e}")
        return None


def test_with_real_data():
    """使用数据库中的真实数据测试"""
    db = Database('mathematicians.db')
    db.connect()

    row = db.conn.cursor().execute(
        """
        SELECT id, name_en, birth_year, raw_html
        FROM mathematicians
        WHERE status = 'pending_ai' AND raw_html IS NOT NULL
        LIMIT 1
        """
    ).fetchone()
    if not row:
        print("没有找到待 AI 解析的数据")
        db.close()
        return

    mathematician_id, name_en, birth_year, raw_html = row
    soup = BeautifulSoup(raw_html, 'html.parser')
    biography_h3 = soup.find('h3', string='Biography')
    biography_span = biography_h3.find_next('span', class_='markup') if biography_h3 else None
    if not biography_span:
        print("✗ 无法提取传记文本")
        db.close()
        return

    biography_text = biography_span.get_text(separator='\n\n', strip=True)
    biography_text = re.sub(r'\n{3,}', '\n\n', biography_text)
    biography_text = biography_text[:5000]
    result = call_ai_example(biography_text, name_en, birth_year)

    if result:
        save = input("\n是否将结果保存到数据库？(y/n): ")
        if save.lower() == 'y':
            db.update_mathematician_ai_data(mathematician_id, result)
            print("✓ 已保存到数据库")
    db.close()


def test_with_sample_text():
    """使用示例文本测试"""
    sample_biography = """
Niels Abel's life was dominated by poverty. Abel worked on algebraic equations
and elliptic functions. Abel met Crelle in Berlin and the two became firm friends.
"""
    call_ai_example(sample_biography, "Abel, Niels Henrik", 1802)


def main():
    """主函数"""
    if not load_ai_config().api_key:
        print("\n✗ 错误: 请先在 common/ai_config.py 中设置 api_key")
        return

    print("\n请选择测试方式:")
    print("  1. 使用数据库中的真实数据测试")
    print("  2. 使用示例文本测试")
    choice = input("\n请输入选择 (1/2): ").strip()
    if choice == '1':
        test_with_real_data()
    elif choice == '2':
        test_with_sample_text()
    else:
        print("无效的选择")


if __name__ == '__main__':
    main()
