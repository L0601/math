#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试阶段1爬虫：只抓取字母a
"""
import urllib3
from database import Database
from stage1_crawler import ListPageCrawler

# 关闭SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

print("=" * 60)
print("测试阶段1：抓取字母a的列表页")
print("=" * 60)

# 连接数据库
db = Database('mathematicians.db')
db.connect()

# 创建爬虫实例
crawler = ListPageCrawler(db)

# 只抓取字母a
crawler.crawl_letter('a')

# 查询数据库，看看存了多少条
cursor = db.conn.cursor()
cursor.execute("SELECT COUNT(*) FROM mathematicians WHERE status='pending'")
count = cursor.fetchone()[0]

print(f"\n当前数据库中有 {count} 位数学家（状态：pending）")

# 显示前5条数据
print("\n前5条数据示例：")
cursor.execute('''
    SELECT id, name_en, birth_year, death_year, century, detail_url
    FROM mathematicians
    ORDER BY id
    LIMIT 5
''')
for row in cursor.fetchall():
    print(f"  {row[0]:3d} | {row[1]:30s} | {row[2]:5} - {row[3] or '在世':5} | 世纪:{row[4]} | {row[5]}")

db.close()
