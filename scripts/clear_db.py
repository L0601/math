#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
清空数据库数据（保留表结构）
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from utils.database import Database

db = Database('mathematicians.db')
db.connect()

cursor = db.conn.cursor()

print("=" * 60)
print("清空数据库数据")
print("=" * 60)

# 统计当前数据
cursor.execute("SELECT COUNT(*) FROM mathematicians")
count = cursor.fetchone()[0]
print(f"\n当前数据库有 {count} 条记录")

# 清空表
cursor.execute("DELETE FROM mathematicians")
cursor.execute("DELETE FROM relations")

# 重置自增ID
cursor.execute("DELETE FROM sqlite_sequence WHERE name='mathematicians'")
cursor.execute("DELETE FROM sqlite_sequence WHERE name='relations'")

db.conn.commit()

print("✓ 数据已清空")
print("✓ 表结构保留")

# 验证
cursor.execute("SELECT COUNT(*) FROM mathematicians")
count = cursor.fetchone()[0]
print(f"✓ 当前记录数: {count}")

db.close()
print("\n" + "=" * 60)
