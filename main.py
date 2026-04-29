#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数学家数据抓取主程序
按阶段执行：列表页抓取 -> 详情页抓取 -> AI解析
"""
import argparse
import os
import sys
import urllib3

# 将src目录添加到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from common.ai_config import load_ai_config
from utils.database import Database, init_database
from crawler.list_crawler import ListPageCrawler
from crawler.detail_crawler import DetailPageCrawler
from parser.ai_parser import AIParser

# 关闭SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def stage1(db: Database, start_letter: str = 'a', end_letter: str = 'z'):
    """
    阶段1：抓取列表页数据

    Args:
        db: 数据库实例
        start_letter: 起始字母
        end_letter: 结束字母
    """
    print("\n" + "=" * 70)
    print("阶段1：抓取列表页数据 (letter-{} 到 letter-{})".format(start_letter, end_letter))
    print("=" * 70)

    crawler = ListPageCrawler(db)
    crawler.crawl_all_letters(start_letter, end_letter)

    # 统计
    cursor = db.conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM mathematicians WHERE status='pending'")
    count = cursor.fetchone()[0]
    print(f"\n✓ 当前有 {count} 位数学家待抓取详情页 (状态: pending)")


def stage2(db: Database, limit: int = 100, delay: float = 2.0):
    """
    阶段2：抓取详情页数据

    Args:
        db: 数据库实例
        limit: 每次处理的数量
        delay: 请求延迟（秒）
    """
    print("\n" + "=" * 70)
    print(f"阶段2：抓取详情页数据 (限制: {limit} 条)")
    print("=" * 70)

    crawler = DetailPageCrawler(db)
    crawler.crawl_pending_mathematicians(limit=limit, delay=delay)

    # 统计
    cursor = db.conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM mathematicians WHERE status='pending_ai'")
    count = cursor.fetchone()[0]
    print(f"\n✓ 当前有 {count} 位数学家待AI解析 (状态: pending_ai)")


def stage3(db: Database, limit: int = 10):
    """
    阶段3：AI解析数据

    Args:
        db: 数据库实例
        limit: 每次处理的数量
    """
    print("\n" + "=" * 70)
    print(f"阶段3：AI解析数据 (限制: {limit} 条)")
    print("=" * 70)

    ai_config = load_ai_config()
    parser = AIParser(db, config=ai_config)
    parser.parse_pending_mathematicians(limit=limit)

    # 统计
    cursor = db.conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM mathematicians WHERE status='completed'")
    count = cursor.fetchone()[0]
    print(f"\n✓ 当前有 {count} 位数学家已完成 (状态: completed)")


def show_stats(db: Database):
    """
    显示数据库统计信息

    Args:
        db: 数据库实例
    """
    cursor = db.conn.cursor()

    print("\n" + "=" * 70)
    print("数据库统计信息")
    print("=" * 70)

    # 按状态统计
    cursor.execute('''
        SELECT status, COUNT(*) as count
        FROM mathematicians
        GROUP BY status
        ORDER BY
            CASE status
                WHEN 'pending' THEN 1
                WHEN 'pending_ai' THEN 2
                WHEN 'completed' THEN 3
                WHEN 'failed' THEN 4
                ELSE 5
            END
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

    # 按世纪统计（已完成的）
    cursor.execute('''
        SELECT century, COUNT(*) as count
        FROM mathematicians
        WHERE status='completed' AND century IS NOT NULL
        GROUP BY century
        ORDER BY century DESC
        LIMIT 10
    ''')

    result = cursor.fetchall()
    if result:
        print("\n按世纪统计（已完成，前10）:")
        for row in result:
            century = row[0]
            count = row[1]
            if century > 0:
                print(f"  {century}世纪: {count:5d}")
            else:
                print(f"  公元前{abs(century)}世纪: {count:5d}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='数学家数据抓取工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 初始化数据库
  python main.py --init

  # 执行阶段1（抓取列表页，a-z）
  python main.py --stage1

  # 执行阶段1（只抓取a-c）
  python main.py --stage1 --letters a-c

  # 执行阶段2（抓取详情页，限制10条）
  python main.py --stage2 --limit 10

  # 执行阶段3（AI解析，限制5条）
  python main.py --stage3 --limit 5

  # 查看统计信息
  python main.py --stats

  # 一键执行所有阶段（测试模式）
  python main.py --all --letters a-a --limit 5
        """
    )

    parser.add_argument('--init', action='store_true',
                       help='初始化数据库')
    parser.add_argument('--stage1', action='store_true',
                       help='执行阶段1（抓取列表页）')
    parser.add_argument('--stage2', action='store_true',
                       help='执行阶段2（抓取详情页）')
    parser.add_argument('--stage3', action='store_true',
                       help='执行阶段3（AI解析）')
    parser.add_argument('--all', action='store_true',
                       help='执行所有阶段')
    parser.add_argument('--stats', action='store_true',
                       help='显示统计信息')

    parser.add_argument('--letters', type=str, default='a-z',
                       help='字母范围，如 a-c (默认: a-z)')
    parser.add_argument('--limit', type=int, default=100,
                       help='每次处理的数量 (默认: 100)')
    parser.add_argument('--delay', type=float, default=2.0,
                       help='请求延迟秒数 (默认: 2.0)')
    parser.add_argument('--db', type=str, default='mathematicians.db',
                       help='数据库文件路径 (默认: mathematicians.db)')

    args = parser.parse_args()

    # 如果没有任何参数，显示帮助
    if not any([args.init, args.stage1, args.stage2, args.stage3, args.all, args.stats]):
        parser.print_help()
        return

    # 初始化数据库
    if args.init:
        print("正在初始化数据库...")
        init_database(args.db)
        return

    # 解析字母范围
    letters = args.letters.split('-')
    start_letter = letters[0] if len(letters) > 0 else 'a'
    end_letter = letters[1] if len(letters) > 1 else start_letter

    # 连接数据库
    db = Database(args.db)
    db.connect()

    try:
        # 执行各个阶段
        if args.all or args.stage1:
            stage1(db, start_letter, end_letter)

        if args.all or args.stage2:
            stage2(db, args.limit, args.delay)

        if args.all or args.stage3:
            stage3(db, args.limit)

        # 显示统计
        if args.stats or args.all:
            show_stats(db)

    finally:
        db.close()

    print("\n" + "=" * 70)
    print("✓ 执行完成！")
    print("=" * 70)


if __name__ == '__main__':
    main()
