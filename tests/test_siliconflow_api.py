"""
测试硅基流动 API (SiliconFlow) 用于数学家数据解析
使用 Qwen3-8B 模型
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from common.ai_config import load_ai_config, get_openai_base_url
from openai import OpenAI


def test_siliconflow_api():
    """测试硅基流动 API 基本功能"""

    ai_config = load_ai_config()
    api_key = ai_config.api_key
    base_url = ai_config.host
    model = ai_config.model

    # 创建客户端（兼容 OpenAI 接口）
    client = OpenAI(
        api_key=api_key,
        base_url=get_openai_base_url(base_url)
    )

    print("=" * 60)
    print("测试硅基流动 API (Qwen3-8B)")
    print("=" * 60)

    # 测试简单对话
    print("\n[测试1] 简单对话测试...")
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": "你好！请用一句话介绍你自己。"}
            ],
            max_tokens=min(ai_config.max_tokens, 200)
        )
        print(f"✓ API 连接成功")
        print(f"响应: {response.choices[0].message.content}")
    except Exception as e:
        print(f"✗ API 连接失败: {e}")
        return False

    # 测试结构化数据提取
    print("\n[测试2] 结构化数据提取测试...")

    # 模拟一个数学家的简单传记
    test_biography = """
    Niels Henrik Abel (5 August 1802 – 6 April 1829) was a Norwegian mathematician
    who made pioneering contributions in a variety of fields. He was born in Frindöe,
    near Stavanger, Norway. Abel studied at the University of Christiania (now Oslo).
    His most famous single result is the first complete proof demonstrating the
    impossibility of solving the general quintic equation in radicals. He worked on
    elliptic functions and discovered that elliptic functions are a natural class of
    functions.
    """

    prompt = f"""请从以下数学家传记中提取结构化信息，以JSON格式返回。

传记内容：
{test_biography}

请提取以下信息：
1. name_cn: 中文姓名
2. gender: 性别 (male/female)
3. country_en: 国家英文名
4. country_cn: 国家中文名
5. university_en: 大学英文名
6. university_cn: 大学中文名
7. research_areas_en: 研究领域（英文，用分号分隔）
8. research_areas_cn: 研究领域（中文，用分号分隔）

只返回JSON，不要其他解释。"""

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=min(ai_config.max_tokens, 1024),
            temperature=ai_config.temperature
        )

        response_text = response.choices[0].message.content
        print(f"✓ 数据提取成功")
        print(f"\n原始响应:\n{response_text}")

        # 尝试解析JSON
        import json
        import re

        # 提取JSON部分（去除markdown代码块标记）
        json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        elif response_text.strip().startswith('{'):
            # 如果直接是JSON格式
            json_str = response_text.strip()
        else:
            # 尝试找到第一个 { 和最后一个 }
            start = response_text.find('{')
            end = response_text.rfind('}')
            if start != -1 and end != -1:
                json_str = response_text[start:end+1]
            else:
                json_str = response_text

        parsed_data = json.loads(json_str)
        print(f"\n✓ 解析后的JSON:")
        print(json.dumps(parsed_data, ensure_ascii=False, indent=2))

        # 验证必要字段
        required_fields = ['name_cn', 'gender', 'country_en', 'country_cn']
        missing_fields = [f for f in required_fields if f not in parsed_data]

        if missing_fields:
            print(f"\n⚠ 缺少字段: {missing_fields}")
        else:
            print(f"\n✓ 所有必要字段都存在")

        return True

    except Exception as e:
        print(f"✗ 数据提取失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_with_real_data():
    """使用数据库中真实数据测试"""
    from utils.database import Database

    print("\n" + "=" * 60)
    print("[测试3] 使用真实数据测试")
    print("=" * 60)

    db = Database()
    db.connect()

    # 获取一条待解析的数据
    cursor = db.conn.cursor()
    row = cursor.execute("""
        SELECT id, name_en, raw_html
        FROM mathematicians
        WHERE status = 'pending_ai' AND raw_html IS NOT NULL
        LIMIT 1
    """).fetchone()

    if not row:
        print("⚠ 没有找到待解析的数据")
        db.close()
        return

    math_id, name_en, raw_html = row
    print(f"\n选中数学家: {name_en} (ID: {math_id})")

    # 提取传记文本
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(raw_html, 'html.parser')

    # 提取主要段落
    paragraphs = soup.find_all('p')
    biography = '\n'.join([p.get_text(strip=True) for p in paragraphs[:5]])  # 前5段

    print(f"\n传记摘要（前300字）:\n{biography[:300]}...")

    ai_config = load_ai_config()
    api_key = ai_config.api_key
    base_url = ai_config.host
    model = ai_config.model

    client = OpenAI(
        api_key=api_key,
        base_url=get_openai_base_url(base_url)
    )

    prompt = f"""请从以下数学家传记中提取结构化信息，以JSON格式返回。

数学家英文名: {name_en}

传记内容：
{biography}

请提取以下信息：
1. name_cn: 中文姓名
2. gender: 性别 (male/female)
3. country_en: 国家英文名
4. country_cn: 国家中文名
5. university_en: 大学英文名（可能有多个，用分号分隔）
6. university_cn: 大学中文名（可能有多个，用分号分隔）
7. research_areas_en: 研究领域（英文，用分号分隔）
8. research_areas_cn: 研究领域（中文，用分号分隔）

注意：
- 如果信息不确定或没有，设为 null
- 只返回JSON，不要其他解释
"""

    try:
        print("\n正在调用硅基流动 API...")
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=min(ai_config.max_tokens, 2048),
            temperature=ai_config.temperature
        )

        response_text = response.choices[0].message.content
        print(f"\n✓ API 调用成功")
        print(f"\n原始响应:\n{response_text}")

        # 解析JSON
        import json
        import re

        json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(1)
        elif response_text.strip().startswith('{'):
            json_str = response_text.strip()
        else:
            start = response_text.find('{')
            end = response_text.rfind('}')
            if start != -1 and end != -1:
                json_str = response_text[start:end+1]
            else:
                json_str = response_text

        parsed_data = json.loads(json_str)
        print(f"\n✓ 解析成功:")
        print(json.dumps(parsed_data, ensure_ascii=False, indent=2))

        # 显示Token使用情况
        if hasattr(response, 'usage'):
            print(f"\n📊 Token 使用情况:")
            print(f"  输入: {response.usage.prompt_tokens}")
            print(f"  输出: {response.usage.completion_tokens}")
            print(f"  总计: {response.usage.total_tokens}")

    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

    db.close()


def check_available_models():
    """检查可用的模型列表"""
    print("\n" + "=" * 60)
    print("[测试4] 检查可用模型")
    print("=" * 60)

    ai_config = load_ai_config()
    api_key = ai_config.api_key
    base_url = ai_config.host

    client = OpenAI(
        api_key=api_key,
        base_url=get_openai_base_url(base_url)
    )

    try:
        models = client.models.list()
        print("\n可用的 Qwen 系列模型:")
        for model in models.data:
            if 'Qwen' in model.id or 'qwen' in model.id.lower():
                print(f"  - {model.id}")
    except Exception as e:
        print(f"✗ 获取模型列表失败: {e}")


if __name__ == '__main__':
    # 首先需要安装 openai 库
    try:
        from openai import OpenAI
    except ImportError:
        print("✗ 请先安装 openai 库:")
        print("  pip install openai")
        exit(1)

    # 运行测试
    success = test_siliconflow_api()

    if success:
        print("\n" + "=" * 60)
        print("✓ 基础测试通过！硅基流动 API 可以使用")
        print("=" * 60)

        # 检查可用模型
        check_available_models()

        # 如果基础测试通过，尝试真实数据测试
        test_with_real_data()
    else:
        print("\n" + "=" * 60)
        print("✗ 基础测试失败，请检查 API Key 或网络连接")
        print("=" * 60)
