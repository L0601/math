#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 AI 解析结果入库时的字段归一化
"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.utils.database import Database


class TestDatabaseAIData(unittest.TestCase):
    """测试 AI 数据写库"""

    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.temp_db.close()
        self.db = Database(self.temp_db.name)
        self.db.connect()
        self.db.init_tables()
        self.mathematician_id = self.db.insert_mathematician_basic(
            name_en='Test, Alice',
            birth_year=1900,
            death_year=1980,
            detail_url='https://example.com/alice'
        )

    def tearDown(self):
        self.db.close()
        os.unlink(self.temp_db.name)

    def test_update_mathematician_ai_data_should_join_list_fields(self):
        self.db.update_mathematician_ai_data(self.mathematician_id, {
            'name_cn': '测试数学家',
            'gender': 'female',
            'country_en': 'France',
            'country_cn': '法国',
            'university_en': ['Paris University', 'ENS'],
            'university_cn': ['巴黎大学', '巴黎高师'],
            'research_areas_en': ['Number theory', 'Algebra'],
            'research_areas_cn': ['数论', '代数']
        })

        cursor = self.db.conn.cursor()
        cursor.execute('''
            SELECT university_en, university_cn,
                   research_areas_en, research_areas_cn, status
            FROM mathematicians
            WHERE id = ?
        ''', (self.mathematician_id,))
        row = cursor.fetchone()

        self.assertEqual(row['university_en'], 'Paris University;ENS')
        self.assertEqual(row['university_cn'], '巴黎大学;巴黎高师')
        self.assertEqual(row['research_areas_en'], 'Number theory;Algebra')
        self.assertEqual(row['research_areas_cn'], '数论;代数')
        self.assertEqual(row['status'], 'completed')

    def test_update_mathematician_ai_data_should_store_empty_list_as_null(self):
        self.db.update_mathematician_ai_data(self.mathematician_id, {
            'name_cn': '测试数学家',
            'gender': 'unknown',
            'research_areas_en': [],
            'research_areas_cn': []
        })

        cursor = self.db.conn.cursor()
        cursor.execute('''
            SELECT research_areas_en, research_areas_cn
            FROM mathematicians
            WHERE id = ?
        ''', (self.mathematician_id,))
        row = cursor.fetchone()

        self.assertIsNone(row['research_areas_en'])
        self.assertIsNone(row['research_areas_cn'])


if __name__ == '__main__':
    unittest.main()
