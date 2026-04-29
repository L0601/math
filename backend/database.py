"""
数据库连接模块
"""
import sqlite3
from typing import Optional
from contextlib import contextmanager

# 数据库路径：优先从环境变量读取，否则使用项目目录下的默认路径
import os
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DEFAULT_DB_PATH = os.path.join(_BASE_DIR, "mathematicians.db")
DB_PATH = os.environ.get("DB_PATH", _DEFAULT_DB_PATH)


@contextmanager
def get_db_connection():
    """获取数据库连接（上下文管理器）"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 返回字典格式
    try:
        yield conn
    finally:
        conn.close()


def dict_from_row(row: sqlite3.Row) -> dict:
    """将Row对象转换为字典"""
    return dict(zip(row.keys(), row))
