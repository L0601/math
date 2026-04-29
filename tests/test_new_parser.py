"""
测试修改后的 AI Parser（使用硅基流动 Qwen3-8B）
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from common.ai_config import AIConfig
from common.ai_config import load_ai_config
from src.utils.database import Database
from src.parser.ai_parser import AIParser


def test_new_parser():
    """测试新的 AI Parser"""

    print("=" * 60)
    print("测试新 AI Parser（硅基流动 Qwen3-8B）")
    print("=" * 60)

    ai_config = load_ai_config()
    api_key = ai_config.api_key

    # 连接数据库
    db = Database()
    db.connect()

    # 创建 AI Parser（verbose=True 显示详细信息）
    config = AIConfig(
        host=ai_config.host,
        api_key=api_key,
        model=ai_config.model,
        max_tokens=ai_config.max_tokens,
        temperature=ai_config.temperature,
        rate_limit_interval=ai_config.rate_limit_interval,
    )
    parser = AIParser(db, verbose=True, config=config)

    # 获取一条待解析的数据
    cursor = db.conn.cursor()
    row = cursor.execute("""
        SELECT id, name_en, birth_year, death_year, raw_html
        FROM mathematicians
        WHERE status = 'pending_ai' AND raw_html IS NOT NULL
        LIMIT 1
    """).fetchone()

    if not row:
        print("\n⚠ 没有找到待解析的数据")
        print("提示：所有数据可能已经解析完成")
        db.close()
        return

    # 转换为字典
    mathematician = {
        'id': row[0],
        'name_en': row[1],
        'birth_year': row[2],
        'death_year': row[3],
        'raw_html': row[4]
    }

    print(f"\n选中数学家: {mathematician['name_en']}")
    print(f"ID: {mathematician['id']}")
    print(f"生卒年份: {mathematician['birth_year']} - {mathematician['death_year']}")

    # 解析这一条数据
    print("\n开始解析...")
    print("⚠ 注意：限流设置为 30 秒一次，首次调用不等待\n")

    success = parser.parse_one_mathematician(mathematician)

    if success:
        print("\n" + "=" * 60)
        print("✓ 解析成功！")
        print("=" * 60)

        # 查看解析后的数据
        cursor = db.conn.cursor()
        updated = cursor.execute("""
            SELECT name_cn, gender, country_cn, university_cn,
                   research_areas_cn, status
            FROM mathematicians
            WHERE id = ?
        """, (mathematician['id'],)).fetchone()

        print("\n解析结果：")
        print(f"  中文名: {updated[0]}")
        print(f"  性别: {updated[1]}")
        print(f"  国家: {updated[2]}")
        print(f"  大学: {updated[3]}")
        print(f"  研究领域: {updated[4]}")
        print(f"  状态: {updated[5]}")
    else:
        print("\n" + "=" * 60)
        print("✗ 解析失败")
        print("=" * 60)

    db.close()


if __name__ == '__main__':
    test_new_parser()
