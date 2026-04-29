#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整运行脚本：处理字母A的所有数学家
包括：清空数据 -> 抓取列表页 -> 抓取详情页 -> AI解析
"""
import sys
import os

# 设置Python路径（必须在导入之前）
_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_current_dir)
_src_dir = os.path.join(_project_root, 'src')

if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
if _src_dir not in sys.path:
    sys.path.insert(0, _src_dir)

import urllib3

# 导入配置和项目模块
from config import (
    DATABASE_PATH, AI_CONFIG, CRAWLER_DELAY,
    SKIP_SSL_VERIFY, print_config
)
from utils.database import Database, init_database
from crawler.list_crawler import ListPageCrawler
from crawler.detail_crawler import DetailPageCrawler
from parser.ai_parser import AIParser

# 关闭SSL警告
if SKIP_SSL_VERIFY:
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def clear_database(db: Database):
    """清空数据库数据"""
    print("\n" + "=" * 70)
    print("步骤0：清空数据库")
    print("=" * 70)

    cursor = db.conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM mathematicians")
    count = cursor.fetchone()[0]
    print(f"当前数据库有 {count} 条记录")

    # 清空表
    cursor.execute("DELETE FROM mathematicians")
    cursor.execute("DELETE FROM relations")
    cursor.execute("DELETE FROM sqlite_sequence WHERE name='mathematicians'")
    cursor.execute("DELETE FROM sqlite_sequence WHERE name='relations'")
    db.conn.commit()

    print("✓ 数据已清空")


def stage1_crawl_list(db: Database):
    """阶段1：抓取列表页"""
    print("\n" + "=" * 70)
    print("步骤1：抓取列表页（字母A）")
    print("=" * 70)

    crawler = ListPageCrawler(db)
    count = crawler.crawl_letter('a')

    print(f"\n✓ 阶段1完成！共抓取 {count} 位数学家")
    return count


def stage2_crawl_details(db: Database, limit: int = 999):
    """阶段2：抓取详情页"""
    print("\n" + "=" * 70)
    print(f"步骤2：抓取详情页（限制 {limit} 条）")
    print("=" * 70)

    crawler = DetailPageCrawler(db)

    # 获取待处理的记录
    pending = db.get_mathematicians_by_status('pending', limit=limit)
    total = len(pending)

    if total == 0:
        print("没有待处理的记录")
        return 0

    print(f"\n找到 {total} 位待抓取详情页的数学家")

    success_count = 0
    fail_count = 0

    for idx, mathematician in enumerate(pending, 1):
        mathematician_id = mathematician['id']
        name_en = mathematician['name_en']
        detail_url = mathematician['detail_url']

        print(f"\n[{idx}/{total}] {name_en}")

        if crawler.crawl_one_mathematician(mathematician_id, detail_url):
            print("  ✓ 成功")
            success_count += 1
        else:
            print("  ✗ 失败")
            fail_count += 1

        # 延迟（避免请求过快）
        if idx < total:
            import time
            time.sleep(CRAWLER_DELAY)

    print(f"\n✓ 阶段2完成！成功: {success_count}, 失败: {fail_count}")
    return success_count


def stage3_ai_parse(db: Database, limit: int = 999):
    """阶段3：AI解析"""
    print("\n" + "=" * 70)
    print(f"步骤3：AI解析（限制 {limit} 条）")
    print("=" * 70)

    parser = AIParser(db, verbose=False, config=AI_CONFIG)

    # 获取待处理的记录
    pending = db.get_mathematicians_by_status('pending_ai', limit=limit)
    total = len(pending)

    if total == 0:
        print("没有待处理的记录")
        return 0

    print(f"\n找到 {total} 位待AI解析的数学家")

    success_count = 0
    fail_count = 0

    for idx, mathematician in enumerate(pending, 1):
        name_en = mathematician['name_en']

        print(f"\n[{idx}/{total}] {name_en}")

        if parser.parse_one_mathematician(mathematician):
            print("  ✓ 解析成功")
            success_count += 1
        else:
            print("  ✗ 解析失败")
            fail_count += 1

    print(f"\n✓ 阶段3完成！成功: {success_count}, 失败: {fail_count}")
    return success_count


def show_final_stats(db: Database):
    """显示最终统计"""
    print("\n" + "=" * 70)
    print("最终统计")
    print("=" * 70)

    cursor = db.conn.cursor()

    # 按状态统计
    cursor.execute('''
        SELECT status, COUNT(*) as count
        FROM mathematicians
        GROUP BY status
    ''')

    print("\n按状态统计:")
    status_labels = {
        'pending': '待抓取详情页',
        'pending_ai': '待AI解析',
        'completed': '已完成',
        'failed': '失败'
    }

    for row in cursor.fetchall():
        status = row[0]
        count = row[1]
        label = status_labels.get(status, status)
        print(f"  {label:15s}: {count:5d}")

    # 总数
    cursor.execute('SELECT COUNT(*) FROM mathematicians')
    total = cursor.fetchone()[0]
    print(f"\n总计: {total} 位数学家")

    # 已完成的详细统计
    cursor.execute('SELECT COUNT(*) FROM mathematicians WHERE status="completed"')
    completed = cursor.fetchone()[0]
    print(f"\n已完成解析: {completed} 位")


def main():
    """主函数"""
    print("=" * 70)
    print("完整运行：处理字母A的所有数学家")
    print("=" * 70)
    print("\n流程:")
    print("  步骤0: 清空数据库")
    print("  步骤1: 抓取列表页（字母A）")
    print("  步骤2: 抓取详情页（所有）")
    print("  步骤3: AI解析（所有）")

    print("\n当前配置:")
    print_config()

    input("\n按回车键开始...")

    # 连接数据库
    db = Database()  # 使用配置文件中的数据库路径
    db.connect()

    try:
        # 步骤0：清空数据库
        clear_database(db)

        # 步骤1：抓取列表页
        stage1_crawl_list(db)

        # 步骤2：抓取详情页
        stage2_crawl_details(db, limit=999)

        # 步骤3：AI解析
        stage3_ai_parse(db, limit=999)

        # 显示最终统计
        show_final_stats(db)

    except KeyboardInterrupt:
        print("\n\n用户中断")
    except Exception as e:
        print(f"\n\n发生错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

    print("\n" + "=" * 70)
    print("✓ 全部完成！")
    print("=" * 70)


if __name__ == '__main__':
    main()
