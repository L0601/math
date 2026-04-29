#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库表设计和初始化模块
"""
import sqlite3
from datetime import datetime
from typing import Optional
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))
from config import DATABASE_PATH


class Database:
    """数据库操作类"""

    @staticmethod
    def _normalize_text_value(value):
        """归一化待入库的文本值，避免将列表直接写入 SQLite"""
        if value is None:
            return None

        if isinstance(value, (list, tuple, set)):
            items = [str(item).strip() for item in value if str(item).strip()]
            return ';'.join(items) if items else None

        return value

    def __init__(self, db_path: str = None):
        """
        初始化数据库连接

        Args:
            db_path: 数据库文件路径（默认从config.py读取）
        """
        self.db_path = db_path if db_path else DATABASE_PATH
        self.conn = None

    def connect(self):
        """建立数据库连接"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row  # 返回字典形式的查询结果
        return self.conn

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()

    def init_tables(self):
        """
        初始化数据库表结构
        创建 mathematicians 和 relations 两张表
        """
        cursor = self.conn.cursor()

        # 创建数学家表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mathematicians (
                -- 主键ID
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                -- ========== 基本信息（列表页可获取） ==========
                -- 英文姓名（如：Abel, Niels Henrik）
                name_en TEXT NOT NULL,

                -- 出生年份（如：1802，对于BC年份存为负数：-287）
                birth_year INTEGER,

                -- 死亡年份（如：1829，在世的为NULL）
                death_year INTEGER,

                -- 所属世纪（如：19，由出生年份计算得出）
                century INTEGER,

                -- 详情页URL（如：https://mathshistory.st-andrews.ac.uk/Biographies/Abel/）
                detail_url TEXT NOT NULL UNIQUE,

                -- ========== 详细信息（详情页可获取） ==========
                -- 出生日期完整信息（如：5 August 1802）
                birth_date TEXT,

                -- 出生地（英文，如：Frindöe (near Stavanger), Norway）
                birth_place_en TEXT,

                -- 死亡日期完整信息（如：6 April 1829）
                death_date TEXT,

                -- 死亡地（英文，如：Froland, Norway）
                death_place_en TEXT,

                -- 一句话简介（英文，来自Summary部分）
                summary_en TEXT,

                -- 头像图片URL（如：https://mathshistory.st-andrews.ac.uk/Biographies/Abel/thumbnail.jpg）
                image_url TEXT,

                -- 原始HTML内容（完整的详情页HTML，用于AI解析）
                raw_html TEXT,

                -- ========== AI解析后的结构化数据 ==========
                -- 中文姓名（如：尼尔斯·阿贝尔）
                name_cn TEXT,

                -- 性别（male/female/unknown）
                gender TEXT,

                -- 国家（英文，如：Norway）
                country_en TEXT,

                -- 国家（中文，如：挪威）
                country_cn TEXT,

                -- 大学（英文，多个用;分隔，如：University of Christiania）
                university_en TEXT,

                -- 大学（中文，多个用;分隔，如：克里斯蒂安尼亚大学）
                university_cn TEXT,

                -- 主要研究领域（英文，多个用;分隔）
                research_areas_en TEXT,

                -- 主要研究领域（中文，多个用;分隔）
                research_areas_cn TEXT,

                -- ========== 状态和元数据 ==========
                -- 处理状态：
                --   pending: 已抓取列表页基本信息，待抓取详情页
                --   pending_ai: 已抓取详情页，待AI解析
                --   completed: AI解析完成
                --   failed: 处理失败
                status TEXT NOT NULL DEFAULT 'pending',

                -- 失败原因（status为failed时记录）
                error_message TEXT,

                -- 重试次数
                retry_count INTEGER DEFAULT 0,

                -- 数据来源网站
                website TEXT DEFAULT 'https://mathshistory.st-andrews.ac.uk',

                -- 创建时间
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                -- 更新时间
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 创建关系表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS relations (
                -- 主键ID
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                -- 数学家A的ID（外键，关联mathematicians表）
                mathematician_a_id INTEGER NOT NULL,

                -- 数学家B的ID（外键，关联mathematicians表）
                mathematician_b_id INTEGER NOT NULL,

                -- 关系类型：
                --   mentor: A是B的导师（A是师傅，B是徒弟）
                --   student: A是B的学生（A是徒弟，B是师傅）
                --   colleague: A和B是同事关系
                --   collaborator: A和B是合作者关系
                relation_type TEXT NOT NULL,

                -- 关系描述（可选，如：PhD advisor, Postdoc supervisor等）
                description TEXT,

                -- 创建时间
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                -- 外键约束
                FOREIGN KEY (mathematician_a_id) REFERENCES mathematicians(id),
                FOREIGN KEY (mathematician_b_id) REFERENCES mathematicians(id),

                -- 唯一约束：同一对数学家的同一种关系只能存在一次
                UNIQUE(mathematician_a_id, mathematician_b_id, relation_type)
            )
        ''')

        # 创建索引提升查询性能
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_name_en
            ON mathematicians(name_en)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_status
            ON mathematicians(status)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_century
            ON mathematicians(century)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_detail_url
            ON mathematicians(detail_url)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_relations_a
            ON relations(mathematician_a_id)
        ''')

        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_relations_b
            ON relations(mathematician_b_id)
        ''')

        self.conn.commit()
        print("✓ 数据库表初始化完成")

    def insert_mathematician_basic(
        self,
        name_en: str,
        birth_year: Optional[int],
        death_year: Optional[int],
        detail_url: str
    ) -> int:
        """
        插入数学家基本信息（阶段1：列表页数据）

        Args:
            name_en: 英文姓名
            birth_year: 出生年份
            death_year: 死亡年份
            detail_url: 详情页URL

        Returns:
            插入记录的ID
        """
        cursor = self.conn.cursor()

        # 计算世纪
        century = None
        if birth_year:
            if birth_year > 0:
                century = (birth_year - 1) // 100 + 1
            else:
                century = birth_year // 100  # BC年份

        try:
            cursor.execute('''
                INSERT INTO mathematicians
                (name_en, birth_year, death_year, century, detail_url, status)
                VALUES (?, ?, ?, ?, ?, 'pending')
            ''', (name_en, birth_year, death_year, century, detail_url))

            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # 如果URL已存在，返回已存在的ID
            cursor.execute(
                'SELECT id FROM mathematicians WHERE detail_url = ?',
                (detail_url,)
            )
            result = cursor.fetchone()
            return result[0] if result else None

    def update_mathematician_detail(
        self,
        mathematician_id: int,
        birth_date: Optional[str] = None,
        birth_place_en: Optional[str] = None,
        death_date: Optional[str] = None,
        death_place_en: Optional[str] = None,
        summary_en: Optional[str] = None,
        image_url: Optional[str] = None,
        raw_html: Optional[str] = None
    ):
        """
        更新数学家详细信息（阶段2：详情页数据）

        Args:
            mathematician_id: 数学家ID
            其他参数: 详情页提取的信息
        """
        cursor = self.conn.cursor()

        cursor.execute('''
            UPDATE mathematicians
            SET birth_date = ?,
                birth_place_en = ?,
                death_date = ?,
                death_place_en = ?,
                summary_en = ?,
                image_url = ?,
                raw_html = ?,
                status = 'pending_ai',
                updated_at = ?
            WHERE id = ?
        ''', (
            birth_date, birth_place_en, death_date, death_place_en,
            summary_en, image_url, raw_html,
            datetime.now(), mathematician_id
        ))

        self.conn.commit()

    def update_mathematician_ai_data(
        self,
        mathematician_id: int,
        ai_data: dict
    ):
        """
        更新AI解析后的数据（阶段3：AI解析）

        Args:
            mathematician_id: 数学家ID
            ai_data: AI解析出的字典数据
        """
        cursor = self.conn.cursor()
        text_fields = (
            'name_cn',
            'gender',
            'country_en',
            'country_cn',
            'university_en',
            'university_cn',
            'research_areas_en',
            'research_areas_cn'
        )
        normalized_data = {
            field: self._normalize_text_value(ai_data.get(field))
            for field in text_fields
        }

        cursor.execute('''
            UPDATE mathematicians
            SET name_cn = ?,
                gender = ?,
                country_en = ?,
                country_cn = ?,
                university_en = ?,
                university_cn = ?,
                research_areas_en = ?,
                research_areas_cn = ?,
                status = 'completed',
                updated_at = ?
            WHERE id = ?
        ''', (
            normalized_data['name_cn'],
            normalized_data['gender'],
            normalized_data['country_en'],
            normalized_data['country_cn'],
            normalized_data['university_en'],
            normalized_data['university_cn'],
            normalized_data['research_areas_en'],
            normalized_data['research_areas_cn'],
            datetime.now(),
            mathematician_id
        ))

        self.conn.commit()

    def get_mathematicians_by_status(self, status: str, limit: int = 100):
        """
        根据状态获取数学家列表

        Args:
            status: 状态值（pending/pending_ai/completed/failed）
            limit: 返回数量限制

        Returns:
            数学家记录列表
        """
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM mathematicians
            WHERE status = ?
            ORDER BY id
            LIMIT ?
        ''', (status, limit))

        return cursor.fetchall()

    def add_relation(
        self,
        mathematician_a_id: int,
        mathematician_b_id: int,
        relation_type: str,
        description: Optional[str] = None
    ):
        """
        添加数学家关系

        Args:
            mathematician_a_id: 数学家A的ID
            mathematician_b_id: 数学家B的ID
            relation_type: 关系类型（mentor/student/colleague/collaborator）
            description: 关系描述
        """
        cursor = self.conn.cursor()

        try:
            cursor.execute('''
                INSERT INTO relations
                (mathematician_a_id, mathematician_b_id, relation_type, description)
                VALUES (?, ?, ?, ?)
            ''', (mathematician_a_id, mathematician_b_id, relation_type, description))

            self.conn.commit()
        except sqlite3.IntegrityError:
            # 关系已存在，忽略
            pass


def init_database(db_path: str = None):
    """
    初始化数据库

    Args:
        db_path: 数据库文件路径（默认从config.py读取）
    """
    if db_path is None:
        db_path = DATABASE_PATH
    db = Database(db_path)
    db.connect()
    db.init_tables()
    db.close()
    print(f"✓ 数据库已创建: {db_path}")


if __name__ == '__main__':
    # 初始化数据库
    init_database()
