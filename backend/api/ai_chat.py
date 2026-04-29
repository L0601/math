"""
AI问答助手API
基于硅基流动API实现智能问答
"""
import json
import os
import re
import sys

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict

_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PROJECT_ROOT = os.path.dirname(_BACKEND_DIR)
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from common.ai_config import load_ai_config, get_openai_base_url
from database import get_db_connection, dict_from_row

router = APIRouter(prefix="/api/ai-chat", tags=["ai-chat"])


class ChatMessage(BaseModel):
    """聊天消息"""
    role: str  # user 或 assistant
    content: str


class ChatRequest(BaseModel):
    """聊天请求"""
    question: str
    conversation_id: Optional[str] = None
    history: Optional[List[ChatMessage]] = []


class MathematicianInfo(BaseModel):
    """数学家信息"""
    id: int
    name_en: str
    name_cn: Optional[str] = None
    birth_year: Optional[int] = None
    death_year: Optional[int] = None
    country_cn: Optional[str] = None
    research_areas_cn: Optional[str] = None
    summary_en: Optional[str] = None
    image_url: Optional[str] = None
    relevance: Optional[str] = None  # 相关性说明


class ChatResponse(BaseModel):
    """聊天响应"""
    conversation_id: str
    question: str
    answer: Dict
    suggestions: List[str]
    timestamp: str


def classify_question(question: str) -> dict:
    """
    分析问题类型并提取关键信息

    Returns:
        dict: {
            'type': 'mathematician_list' | 'knowledge',
            'keywords': {...}
        }
    """
    # 简单的关键词匹配
    if re.search(r'(谁|有哪些|哪位|数学家)', question):
        return {
            'type': 'mathematician_list',
            'keywords': extract_keywords(question)
        }
    else:
        return {
            'type': 'knowledge',
            'keywords': {}
        }


def extract_keywords(question: str) -> dict:
    """
    从问题中提取关键词

    Returns:
        dict: {
            'research_area': str,  # 研究领域
            'century': int,  # 世纪
            'country': str,  # 国家
            'name': str  # 姓名
        }
    """
    keywords = {}

    # 提取研究领域
    areas = ['微积分', '代数', '几何', '拓扑', '数论', '分析', '概率', '统计']
    for area in areas:
        if area in question:
            keywords['research_area'] = area
            break

    # 提取世纪
    century_match = re.search(r'(\d+)世纪', question)
    if century_match:
        keywords['century'] = int(century_match.group(1))

    # 提取国家
    countries = ['中国', '美国', '英国', '德国', '法国', '俄罗斯', '意大利']
    for country in countries:
        if country in question:
            keywords['country'] = country
            break

    return keywords


def search_mathematicians(keywords: dict, limit: int = 5) -> List[dict]:
    """
    根据关键词搜索数学家
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()

        where_clauses = []
        params = []

        if 'research_area' in keywords:
            where_clauses.append("(research_areas_cn LIKE ? OR research_areas_en LIKE ?)")
            params.extend([f"%{keywords['research_area']}%", f"%{keywords['research_area']}%"])

        if 'century' in keywords:
            where_clauses.append("century = ?")
            params.append(keywords['century'])

        if 'country' in keywords:
            where_clauses.append("(country_cn LIKE ? OR country_en LIKE ?)")
            params.extend([f"%{keywords['country']}%", f"%{keywords['country']}%"])

        if 'name' in keywords:
            where_clauses.append("(name_cn LIKE ? OR name_en LIKE ?)")
            params.extend([f"%{keywords['name']}%", f"%{keywords['name']}%"])

        where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

        sql = f"""
            SELECT id, name_en, name_cn, birth_year, death_year,
                   country_cn, research_areas_cn, summary_en, image_url
            FROM mathematicians
            WHERE {where_sql}
            ORDER BY birth_year ASC
            LIMIT ?
        """
        params.append(limit)

        rows = cursor.execute(sql, params).fetchall()
        return [dict_from_row(row) for row in rows]


def call_siliconflow_api(prompt: str) -> str:
    """
    调用硅基流动API
    """
    ai_config = load_ai_config()

    try:
        from openai import OpenAI

        client = OpenAI(
            api_key=ai_config.api_key,
            base_url=get_openai_base_url(ai_config.host)
        )

        response = client.chat.completions.create(
            model=ai_config.model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=ai_config.max_tokens,
            temperature=ai_config.temperature
        )

        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"调用AI API失败: {e}")
        return None


@router.post("/ask", response_model=ChatResponse)
async def ask_question(request: ChatRequest):
    """
    AI问答接口
    """
    import uuid
    from datetime import datetime

    question = request.question
    conversation_id = request.conversation_id or str(uuid.uuid4())

    # 1. 分析问题类型
    question_info = classify_question(question)
    question_type = question_info['type']
    keywords = question_info['keywords']

    # 2. 根据类型处理
    if question_type == 'mathematician_list':
        # 查询数据库
        mathematicians = search_mathematicians(keywords)

        # 构造Prompt
        db_info = "\n\n".join([
            f"{i+1}. {m['name_cn'] or m['name_en']} ({m['birth_year']}-{m['death_year']})\n"
            f"   国家: {m['country_cn']}\n"
            f"   研究领域: {m['research_areas_cn']}\n"
            f"   简介: {m['summary_en'][:100] if m['summary_en'] else '无'}"
            for i, m in enumerate(mathematicians)
        ])

        prompt = f"""
用户问题：{question}

相关数学家数据：
{db_info}

请基于以上数据，用简洁的中文回答用户的问题。回答应该：
1. 直接回答问题
2. 突出关键信息
3. 不超过200字

回答：
"""

        # 调用AI
        ai_response = call_siliconflow_api(prompt)

        if not ai_response:
            ai_response = f"找到了{len(mathematicians)}位相关的数学家。"

        # 构造响应
        return {
            "conversation_id": conversation_id,
            "question": question,
            "answer": {
                "type": "mathematician_list",
                "text": ai_response,
                "mathematicians": mathematicians,
                "confidence": 0.9
            },
            "suggestions": [
                "查看详细信息",
                "有哪些其他数学家？",
                "他们的主要贡献是什么？"
            ],
            "timestamp": datetime.now().isoformat()
        }

    else:  # knowledge类型
        # 直接调用AI回答
        prompt = f"""
你是一位数学史专家，请用简洁的中文回答以下问题：

{question}

要求：
1. 回答准确、专业
2. 语言简洁易懂
3. 不超过300字

回答：
"""

        ai_response = call_siliconflow_api(prompt)

        if not ai_response:
            raise HTTPException(status_code=500, detail="AI服务调用失败")

        return {
            "conversation_id": conversation_id,
            "question": question,
            "answer": {
                "type": "knowledge",
                "text": ai_response,
                "confidence": 0.85
            },
            "suggestions": [
                "能详细解释一下吗？",
                "有哪些相关的数学家？",
                "这个领域还有什么重要发现？"
            ],
            "timestamp": datetime.now().isoformat()
        }


@router.post("/ask-direct")
async def ask_direct(request: ChatRequest):
    """
    直接问AI接口（不查询数据库）
    用于个人页面等场景，直接让AI根据知识回答
    """
    import uuid
    from datetime import datetime

    question = request.question
    conversation_id = request.conversation_id or str(uuid.uuid4())

    # 构造prompt，直接让AI回答
    prompt = f"""
你是一位数学史专家，请用简洁的中文回答以下问题：

{question}

要求：
1. 回答准确、专业
2. 语言简洁易懂
3. 不超过300字

回答：
"""

    try:
        ai_response = call_siliconflow_api(prompt)

        if not ai_response:
            raise HTTPException(status_code=500, detail="AI服务调用失败")

        return {
            "conversation_id": conversation_id,
            "question": question,
            "answer": {
                "type": "knowledge",
                "text": ai_response,
                "confidence": 0.85
            },
            "suggestions": [],
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        print(f"AI回答失败: {e}")
        raise HTTPException(status_code=500, detail=f"AI服务调用失败: {str(e)}")


@router.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok", "service": "ai-chat"}
