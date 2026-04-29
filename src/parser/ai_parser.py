#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段3：AI解析数据
使用硅基流动 API (Qwen3-8B) 解析传记文本，提取结构化数据
"""
import sys
import os
import json
import time
import re
from time import sleep
from typing import Optional, Dict

from bs4 import BeautifulSoup

# 添加父目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from utils.database import Database
from common.ai_config import AIConfig, load_ai_config, get_openai_base_url


class RateLimiter:
    """限流器：控制AI调用频率（固定间隔）"""

    def __init__(self, interval_seconds: int = 30):
        """
        初始化限流器

        Args:
            interval_seconds: 每次调用的间隔秒数（默认30秒）
        """
        self.interval = interval_seconds
        self.last_call_time = 0

    def wait(self):
        """等待，确保不超过限流"""
        current_time = time.time()
        elapsed = current_time - self.last_call_time

        if elapsed < self.interval:
            sleep_time = self.interval - elapsed
            print(f"  [限流] 等待 {sleep_time:.1f} 秒...")
            time.sleep(sleep_time)

        self.last_call_time = time.time()


class AIParser:
    """AI解析器"""

    # AI的固定Prompt模板
    PROMPT_TEMPLATE = """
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
  "research_areas_cn": "主要研究领域（中文，多个用;分隔）",
  "mentors": [
    {{"name": "导师姓名（英文）", "name_cn": "导师姓名（中文）", "relation": "关系描述"}}
  ],
  "students": [
    {{"name": "学生姓名（英文）", "name_cn": "学生姓名（中文）", "relation": "关系描述"}}
  ],
  "collaborators": [
    {{"name": "合作者姓名（英文）", "name_cn": "合作者姓名（中文）", "relation": "关系描述"}}
  ]
}}
```

# 注意事项
1. 如果某个字段无法从文本中获取，请填写null
2. 性别如果无法判断，填写"unknown"
3. 导师、学生、合作者如果没有提及，请返回空数组[]
4. 只返回JSON，不要有其他文字
5. 输入是英文的，如部分数据没有中文，可以自己翻译成中文返回
6. 如果数据没有的话，可以自行补全合理的数据，根据你掌握的知识

# 数学家信息

**英文姓名**: {name_en}
**出生年份**: {birth_year}
**死亡年份**: {death_year}

**传记正文**:
{biography_text}
"""

    def __init__(
        self,
        db: Database,
        verbose: bool = False,
        config: Optional[AIConfig] = None
    ):
        """
        初始化AI解析器

        Args:
            db: 数据库实例
            verbose: 是否打印详细信息（包括AI原始输出）
            config: AI配置
        """
        self.config = config or load_ai_config()
        self.api_key = self.config.api_key
        self.db = db
        self.verbose = verbose
        self.rate_limiter = RateLimiter(
            interval_seconds=self.config.rate_limit_interval
        )
        self.client = None
        self.model = self.config.model

        self._init_client()

    def _init_client(self):
        """初始化AI客户端"""
        try:
            from openai import OpenAI
        except ImportError:
            print("✗ 请安装 openai 库:")
            print("  pip install openai")
            self.client = None
            return

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=get_openai_base_url(self.config.host)
        )
        print(f"✓ 硅基流动 API 初始化成功 (模型: {self.model})")

    def _extract_response_text(self, response) -> str:
        """
        从兼容 OpenAI 的响应中安全提取文本
        """
        choices = getattr(response, 'choices', None) or []
        if not choices:
            return ""

        message = getattr(choices[0], 'message', None)
        if message is None:
            return ""

        content = getattr(message, 'content', None)
        if isinstance(content, str):
            return content.strip()

        if isinstance(content, list):
            texts = []
            for item in content:
                if isinstance(item, dict):
                    text = item.get('text')
                else:
                    text = getattr(item, 'text', None)
                if text:
                    texts.append(text)
            return "\n".join(texts).strip()

        return ""

    def extract_biography_text(self, raw_html: str) -> str:
        """
        从HTML中提取传记正文

        Args:
            raw_html: 原始HTML

        Returns:
            传记正文纯文本
        """
        soup = BeautifulSoup(raw_html, 'html.parser')

        # 查找 Biography 部分
        # 格式：<h3>Biography</h3> 后面跟着 <span class="markup">...</span>
        biography_h3 = soup.find('h3', string='Biography')
        if not biography_h3:
            return ""

        # 找到紧跟的 span.markup
        biography_span = biography_h3.find_next('span', class_='markup')
        if not biography_span:
            return ""

        # 提取纯文本，保留段落结构
        text = biography_span.get_text(separator='\n\n', strip=True)

        # 清理多余的空白
        text = re.sub(r'\n{3,}', '\n\n', text)

        return text

    def call_ai_api(self, prompt: str, verbose: bool = False) -> Optional[Dict]:
        """
        调用硅基流动 API (Qwen3-8B)

        Args:
            prompt: 提示词
            verbose: 是否打印详细信息

        Returns:
            解析出的JSON字典，失败返回None
        """
        if self.client is None:
            self._init_client()
            if self.client is None:
                return None

        # 限流
        self.rate_limiter.wait()
        response_text = ""

        try:
            # 调用硅基流动 API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )

            # 提取响应文本
            response_text = self._extract_response_text(response)
            if not response_text:
                print("  ✗ API返回了空响应内容")
                return None

            if verbose:
                print("\n" + "=" * 70)
                print("AI原始输出:")
                print("=" * 70)
                print(response_text)
                print("=" * 70 + "\n")

            # 尝试提取JSON部分（可能被包裹在```json ... ```中）
            json_match = re.search(r'```json\s*(\{.*?\})\s*```', response_text, re.DOTALL)
            if json_match:
                json_text = json_match.group(1)
                if verbose:
                    print("✓ 找到JSON代码块")
            elif response_text.strip().startswith('{'):
                # 直接是JSON格式
                json_text = response_text
                if verbose:
                    print("提示: 响应直接是JSON格式")
            else:
                # 尝试找到第一个 { 和最后一个 }
                start = response_text.find('{')
                end = response_text.rfind('}')
                if start != -1 and end != -1:
                    json_text = response_text[start:end+1]
                    if verbose:
                        print("提示: 从响应中提取JSON部分")
                else:
                    json_text = response_text

            # 解析JSON
            data = json.loads(json_text)

            if verbose:
                print("\n解析后的JSON:")
                print(json.dumps(data, ensure_ascii=False, indent=2))

            return data

        except json.JSONDecodeError as e:
            print(f"  ✗ JSON解析失败: {e}")
            print(f"  响应文本: {response_text[:500]}...")
            return None
        except Exception as e:
            print(f"  ✗ API调用失败: {e}")
            return None

    def parse_one_mathematician(self, mathematician: dict) -> bool:
        """
        解析一位数学家的数据

        Args:
            mathematician: 数学家记录

        Returns:
            是否成功
        """
        mathematician_id = mathematician['id']
        name_en = mathematician['name_en']
        birth_year = mathematician['birth_year']
        death_year = mathematician['death_year']
        raw_html = mathematician['raw_html']

        # 提取传记正文
        biography_text = self.extract_biography_text(raw_html)
        if not biography_text:
            print("  ✗ 无法提取传记正文")
            return False

        # 截取传记文本（避免过长）
        max_length = 5000
        if len(biography_text) > max_length:
            biography_text = biography_text[:max_length] + "\n\n[文本已截断...]"

        # 构造Prompt
        prompt = self.PROMPT_TEMPLATE.format(
            name_en=name_en,
            birth_year=birth_year or "未知",
            death_year=death_year or "在世",
            biography_text=biography_text
        )

        # 调用AI（使用verbose模式打印详细信息）
        ai_data = self.call_ai_api(prompt, verbose=self.verbose)
        if not ai_data:
            return False

        # 更新数据库
        self.db.update_mathematician_ai_data(mathematician_id, ai_data)

        # 处理关系数据
        self._save_relations(mathematician_id, ai_data)

        return True

    def _save_relations(self, mathematician_id: int, ai_data: dict):
        """
        保存关系数据到relations表

        Args:
            mathematician_id: 数学家ID
            ai_data: AI解析出的数据
        """
        # TODO: 这里需要根据姓名查找对应的mathematician_id
        # 由于关系中的人可能还没入库，暂时跳过
        # 后续可以实现一个姓名匹配的逻辑
        pass

    def parse_pending_mathematicians(self, limit: int = 10):
        """
        解析所有待处理的数学家数据

        Args:
            limit: 每次处理的数量
        """
        print(f"\n{'=' * 60}")
        print("阶段3：AI解析数据")
        print('=' * 60)

        # 获取待处理的记录
        pending = self.db.get_mathematicians_by_status('pending_ai', limit=limit)

        if not pending:
            print("\n没有待处理的记录（状态：pending_ai）")
            return

        total = len(pending)
        success_count = 0
        fail_count = 0

        print(f"\n找到 {total} 位待AI解析的数学家")

        for idx, mathematician in enumerate(pending, 1):
            name_en = mathematician['name_en']

            print(f"\n[{idx}/{total}] {name_en}")

            # 解析数据
            if self.parse_one_mathematician(mathematician):
                print("  ✓ 解析成功")
                success_count += 1
            else:
                print("  ✗ 解析失败")
                fail_count += 1
                sleep(20)

        print(f"\n{'=' * 60}")
        print(f"阶段3完成！")
        print(f"  成功: {success_count}")
        print(f"  失败: {fail_count}")
        print('=' * 60)


def main():
    """
    主函数：执行阶段3 AI解析
    """
    ai_config = load_ai_config()

    # 连接数据库（使用config中的路径）
    db = Database()
    db.connect()

    # 创建AI解析器
    parser = AIParser(db, config=ai_config)

    # 解析待处理的数据
    # limit: 每次处理的数量
    parser.parse_pending_mathematicians(limit=2000)

    # 关闭数据库连接
    db.close()

    print("\n✓ 阶段3完成！")
    print("  状态已更新为: completed (已完成)")


if __name__ == '__main__':
    main()
