"""
数学家API路由
"""
from fastapi import APIRouter, HTTPException, Query
from typing import Optional, List
from models.mathematician import (
    MathematicianBase,
    MathematicianDetail,
    MathematicianList,
    Stats
)
from database import get_db_connection, dict_from_row

router = APIRouter(prefix="/api/mathematicians", tags=["mathematicians"])

# 内存缓存：存储所有国家和研究领域
_countries_cache: List[str] = []
_research_areas_cache: List[str] = []


def init_cache():
    """启动时初始化缓存"""
    global _countries_cache, _research_areas_cache

    with get_db_connection() as conn:
        cursor = conn.cursor()

        # 获取所有国家（去重）
        countries = set()
        rows = cursor.execute("""
            SELECT DISTINCT COALESCE(country_cn, country_en) as country
            FROM mathematicians
            WHERE country_cn IS NOT NULL OR country_en IS NOT NULL
        """).fetchall()
        for row in rows:
            if row[0]:
                countries.add(row[0])
        _countries_cache = sorted(list(countries))

        # 获取所有研究领域（去重，需要拆分分号）
        research_areas = set()
        rows = cursor.execute("""
            SELECT research_areas_cn, research_areas_en
            FROM mathematicians
            WHERE research_areas_cn IS NOT NULL OR research_areas_en IS NOT NULL
        """).fetchall()
        for row in rows:
            # 优先使用中文，否则使用英文
            areas_str = row[0] if row[0] else row[1]
            if areas_str:
                # 统一替换中文分号为英文分号，然后分割多个领域
                areas_str = areas_str.replace('；', ';').replace('，', ';').replace(',', ';')
                for area in areas_str.split(';'):
                    area = area.strip()
                    # 过滤掉空字符串和无效值
                    if area and area.lower() not in ['null', '']:
                        research_areas.add(area)
        _research_areas_cache = sorted(list(research_areas))

    print(f"✓ 缓存已初始化：{len(_countries_cache)} 个国家，{len(_research_areas_cache)} 个研究领域")


@router.get("/list", response_model=MathematicianList)
async def get_mathematicians_list(
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    century: Optional[int] = Query(None, description="世纪筛选"),
    country: Optional[str] = Query(None, description="国家筛选"),
    university: Optional[str] = Query(None, description="大学筛选"),
    research_area: Optional[str] = Query(None, description="领域筛选"),
    search: Optional[str] = Query(None, description="搜索关键词")
):
    """获取数学家列表（分页）"""

    # 构建查询条件
    where_clauses = []
    params = []

    if century:
        where_clauses.append("century = ?")
        params.append(century)

    if country:
        where_clauses.append("(country_en LIKE ? OR country_cn LIKE ?)")
        params.extend([f"%{country}%", f"%{country}%"])

    if university:
        where_clauses.append("(university_en LIKE ? OR university_cn LIKE ?)")
        params.extend([f"%{university}%", f"%{university}%"])

    if research_area:
        where_clauses.append("(research_areas_en LIKE ? OR research_areas_cn LIKE ?)")
        params.extend([f"%{research_area}%", f"%{research_area}%"])

    if search:
        where_clauses.append("(name_en LIKE ? OR name_cn LIKE ? OR summary_en LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

    where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"

    with get_db_connection() as conn:
        cursor = conn.cursor()

        # 查询总数
        count_sql = f"SELECT COUNT(*) FROM mathematicians WHERE {where_sql}"
        total = cursor.execute(count_sql, params).fetchone()[0]

        # 查询数据
        offset = (page - 1) * limit
        data_sql = f"""
            SELECT id, name_en, name_cn, birth_year, death_year, century,
                   birth_place_en, country_en, country_cn,
                   research_areas_en, research_areas_cn,
                   summary_en, image_url
            FROM mathematicians
            WHERE {where_sql}
            ORDER BY birth_year ASC
            LIMIT ? OFFSET ?
        """
        params.extend([limit, offset])
        rows = cursor.execute(data_sql, params).fetchall()

        data = [dict_from_row(row) for row in rows]

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "data": data
    }


@router.get("/stats/overview", response_model=Stats)
async def get_stats():
    """获取统计数据"""

    with get_db_connection() as conn:
        cursor = conn.cursor()

        # 总数
        total = cursor.execute("SELECT COUNT(*) FROM mathematicians").fetchone()[0]

        # 按世纪统计
        by_century = {}
        rows = cursor.execute("""
            SELECT century, COUNT(*) as count
            FROM mathematicians
            WHERE century IS NOT NULL
            GROUP BY century
            ORDER BY century
        """).fetchall()
        for row in rows:
            by_century[row[0]] = row[1]

        # 按国家统计（取前10）
        by_country = {}
        rows = cursor.execute("""
            SELECT COALESCE(country_cn, country_en) as country, COUNT(*) as count
            FROM mathematicians
            WHERE country_en IS NOT NULL OR country_cn IS NOT NULL
            GROUP BY country
            ORDER BY count DESC
            LIMIT 16
        """).fetchall()
        for row in rows:
            by_country[row[0]] = row[1]

        # 按大学统计（取前10）
        by_university = {}
        rows = cursor.execute("""
            SELECT university_cn
            FROM mathematicians
            WHERE university_cn IS NOT NULL AND university_cn != ''
        """).fetchall()

        # 拆分分号分隔的大学并统计
        for row in rows:
            universities = row[0].split(';')
            for uni in universities:
                uni = uni.strip()
                if uni and uni != '未提及':
                    by_university[uni] = by_university.get(uni, 0) + 1

        # 排序并取前10
        by_university = dict(sorted(by_university.items(), key=lambda x: x[1], reverse=True)[:10])

        # 按状态统计
        by_status = {}
        rows = cursor.execute("""
            SELECT status, COUNT(*) as count
            FROM mathematicians
            GROUP BY status
        """).fetchall()
        for row in rows:
            by_status[row[0]] = row[1]

        # 按性别统计
        by_gender = {}
        rows = cursor.execute("""
            SELECT gender, COUNT(*) as count
            FROM mathematicians
            WHERE gender IS NOT NULL AND gender != ''
            GROUP BY gender
        """).fetchall()
        for row in rows:
            gender_label = {
                'male': '男性',
                'female': '女性',
                'unknown': '未知'
            }.get(row[0], row[0])
            by_gender[gender_label] = row[1]

        # 按研究领域统计（取前20）
        by_research_area = {}
        rows = cursor.execute("""
            SELECT research_areas_cn, research_areas_en
            FROM mathematicians
            WHERE research_areas_cn IS NOT NULL OR research_areas_en IS NOT NULL
        """).fetchall()

        # 拆分分号分隔的研究领域并统计
        for row in rows:
            areas_str = row[0] if row[0] else row[1]
            if areas_str:
                areas_str = areas_str.replace('；', ';').replace('，', ';').replace(',', ';')
                for area in areas_str.split(';'):
                    area = area.strip()
                    if area and area.lower() not in ['null', '']:
                        by_research_area[area] = by_research_area.get(area, 0) + 1

        # 排序并取前20
        by_research_area = dict(sorted(by_research_area.items(), key=lambda x: x[1], reverse=True)[:20])

    return {
        "total_mathematicians": total,
        "by_century": by_century,
        "by_country": by_country,
        "by_university": by_university,
        "by_status": by_status,
        "by_gender": by_gender,
        "by_research_area": by_research_area
    }


@router.get("/search/quick")
async def quick_search(q: str = Query(..., min_length=1, description="搜索关键词")):
    """快速搜索（返回前10条）"""

    with get_db_connection() as conn:
        cursor = conn.cursor()
        rows = cursor.execute("""
            SELECT id, name_en, name_cn, birth_year, death_year,
                   country_cn, research_areas_cn, image_url
            FROM mathematicians
            WHERE name_en LIKE ? OR name_cn LIKE ?
            ORDER BY birth_year ASC
            LIMIT 10
        """, (f"%{q}%", f"%{q}%")).fetchall()

        return [dict_from_row(row) for row in rows]


@router.get("/countries")
async def get_countries():
    """获取所有国家列表"""
    return {"data": _countries_cache}


@router.get("/research-areas")
async def get_research_areas():
    """获取所有研究领域列表"""
    return {"data": _research_areas_cache}


@router.get("/{mathematician_id}", response_model=MathematicianDetail)
async def get_mathematician_detail(mathematician_id: int):
    """获取数学家详细信息"""

    with get_db_connection() as conn:
        cursor = conn.cursor()
        row = cursor.execute("""
            SELECT id, name_en, name_cn, birth_year, death_year, century,
                   birth_date, birth_place_en, death_date, death_place_en,
                   country_en, country_cn, gender,
                   university_en, university_cn,
                   research_areas_en, research_areas_cn,
                   summary_en, image_url, detail_url, status
            FROM mathematicians
            WHERE id = ?
        """, (mathematician_id,)).fetchone()

        if not row:
            raise HTTPException(status_code=404, detail="数学家未找到")

        return dict_from_row(row)
