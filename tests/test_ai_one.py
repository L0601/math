#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试AI解析：只解析1个数学家
可以直接运行，看看AI的输出效果
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from common.ai_config import load_ai_config
from src.utils.database import Database
from src.parser.ai_parser import AIParser


def main():
    """测试AI解析一个数学家"""

    ai_config = load_ai_config()
    if not ai_config.api_key:
        print("=" * 70)
        print("❌ 错误: 未设置API密钥")
        print("=" * 70)
        print("\n请先在 common/ai_config.py 中配置 api_key")
        sys.exit(1)

    print("=" * 70)
    print("测试AI解析 - 只解析1个数学家")
    print("=" * 70)

    # 连接数据库
    db = Database('mathematicians.db')
    db.connect()

    # 查看有多少个待解析的数学家
    cursor = db.conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM mathematicians WHERE status='pending_ai'")
    pending_count = cursor.fetchone()[0]

    print(f"\n当前有 {pending_count} 位数学家待AI解析")

    if pending_count == 0:
        print("\n提示: 先运行阶段2抓取一些详情页:")
        print("  python main.py --stage2 --limit 3")
        db.close()
        sys.exit(0)

    # 获取第一个待解析的数学家
    cursor.execute('''
        SELECT id, name_en, birth_year, death_year
        FROM mathematicians
        WHERE status='pending_ai'
        LIMIT 1
    ''')
    row = cursor.fetchone()
    mathematician_id = row[0]
    name_en = row[1]
    birth_year = row[2]
    death_year = row[3]

    print(f"\n准备解析:")
    print(f"  ID: {mathematician_id}")
    print(f"  姓名: {name_en}")
    print(f"  年份: {birth_year} - {death_year or '在世'}")

    # input("\n按回车键开始调用AI...")  # 注释掉交互式输入，自动运行
    print("\n开始调用AI...")

    # 创建AI解析器（开启verbose模式，打印AI原始输出）
    print("\n初始化AI解析器...")
    parser = AIParser(db, verbose=True, config=ai_config)

    # 获取完整的数学家记录
    cursor.execute('SELECT * FROM mathematicians WHERE id = ?', (mathematician_id,))
    mathematician = cursor.fetchone()

    # 解析
    print(f"\n开始解析 {name_en}...")
    print("-" * 70)

    success = parser.parse_one_mathematician(mathematician)

    if success:
        print("\n" + "=" * 70)
        print("✓ 解析成功！")
        print("=" * 70)

        # 显示解析结果
        cursor.execute('''
            SELECT name_cn, gender, country_cn, university_cn,
                   research_areas_cn, status
            FROM mathematicians
            WHERE id = ?
        ''', (mathematician_id,))

        result = cursor.fetchone()
        if result:
            print("\n解析结果:")
            print(f"  中文姓名: {result[0] or 'N/A'}")
            print(f"  性别: {result[1] or 'N/A'}")
            print(f"  国家: {result[2] or 'N/A'}")
            print(f"  大学: {result[3] or 'N/A'}")
            print(f"  研究领域: {result[4] or 'N/A'}")
            print(f"  状态: {result[5]}")
    else:
        print("\n" + "=" * 70)
        print("✗ 解析失败")
        print("=" * 70)

    db.close()

    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70)


if __name__ == '__main__':
    main()
