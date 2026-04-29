#!/usr/bin/env python3
"""测试数据库查询速度"""
import time
from database import get_db_connection, DB_PATH

print(f'数据库路径: {DB_PATH}')
print('-' * 50)

# 测试查询速度
start = time.time()
with get_db_connection() as conn:
    cursor = conn.cursor()

    # 测试 COUNT 查询
    count_start = time.time()
    result = cursor.execute('SELECT COUNT(*) FROM mathematicians').fetchone()
    count_time = time.time() - count_start
    print(f'COUNT 查询: {result[0]} 条数据, 耗时: {count_time:.3f} 秒')

    # 测试列表查询
    list_start = time.time()
    rows = cursor.execute('''
        SELECT id, name_en, name_cn, birth_year, death_year, century,
               birth_place_en, country_en, country_cn,
               research_areas_en, research_areas_cn,
               summary_en, image_url
        FROM mathematicians
        ORDER BY birth_year ASC
        LIMIT 20
    ''').fetchall()
    list_time = time.time() - list_start
    print(f'列表查询: {len(rows)} 条数据, 耗时: {list_time:.3f} 秒')

end = time.time()
print('-' * 50)
print(f'总耗时: {end - start:.3f} 秒')

if end - start < 0.1:
    print('\n✓ 数据库查询速度正常，问题可能在后端代码')
else:
    print('\n✗ 数据库查询较慢，问题可能在磁盘 I/O 或数据库文件')
