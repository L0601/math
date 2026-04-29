#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试阶段2爬虫：抓取3个详情页
"""
import urllib3
from database import Database
from stage2_crawler import DetailPageCrawler

# 关闭SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 连接数据库
db = Database('mathematicians.db')
db.connect()

# 创建爬虫实例
crawler = DetailPageCrawler(db)

# 只抓取3个详情页进行测试
crawler.crawl_pending_mathematicians(limit=3, delay=2.0)

# 查看结果
print("\n" + "=" * 60)
print("查看抓取结果：")
print("=" * 60)

cursor = db.conn.cursor()
cursor.execute('''
    SELECT id, name_en, birth_date, birth_place_en,
           LENGTH(raw_html) as html_length, status
    FROM mathematicians
    WHERE status = 'pending_ai'
    LIMIT 3
''')

for row in cursor.fetchall():
    print(f"\nID: {row[0]}")
    print(f"  姓名: {row[1]}")
    print(f"  出生: {row[2] or 'N/A'}")
    print(f"  出生地: {row[3] or 'N/A'}")
    print(f"  HTML大小: {row[4]} 字符")
    print(f"  状态: {row[5]}")

db.close()
