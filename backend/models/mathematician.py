"""
数学家数据模型
"""
from typing import Optional
from pydantic import BaseModel


class MathematicianBase(BaseModel):
    """数学家基础模型"""
    id: int
    name_en: str
    name_cn: Optional[str] = None
    birth_year: Optional[int] = None
    death_year: Optional[int] = None
    century: Optional[int] = None
    birth_place_en: Optional[str] = None
    country_en: Optional[str] = None
    country_cn: Optional[str] = None
    research_areas_en: Optional[str] = None
    research_areas_cn: Optional[str] = None
    summary_en: Optional[str] = None
    image_url: Optional[str] = None

    class Config:
        from_attributes = True


class MathematicianDetail(MathematicianBase):
    """数学家详细信息模型"""
    birth_date: Optional[str] = None
    death_date: Optional[str] = None
    death_place_en: Optional[str] = None
    gender: Optional[str] = None
    university_en: Optional[str] = None
    university_cn: Optional[str] = None
    detail_url: Optional[str] = None
    status: Optional[str] = None


class MathematicianList(BaseModel):
    """数学家列表响应模型"""
    total: int
    page: int
    limit: int
    data: list[MathematicianBase]


class Stats(BaseModel):
    """统计数据模型"""
    total_mathematicians: int
    by_century: dict
    by_country: dict
    by_university: dict
    by_status: dict
    by_gender: dict
    by_research_area: dict
