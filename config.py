#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目配置文件
所有配置项统一管理
"""
import os

# 项目根目录（config.py所在目录）
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# ==================== 数据库配置 ====================
# 数据库文件路径（放在项目根目录）
DATABASE_PATH = os.path.join(PROJECT_ROOT, 'mathematicians.db')

from common.ai_config import load_ai_config

# ==================== AI配置 ====================
AI_CONFIG = load_ai_config()

# ==================== 爬虫配置 ====================
# 网站基础URL
BASE_URL = 'https://mathshistory.st-andrews.ac.uk/Biographies'

# 请求延迟（秒）- 避免请求过快
CRAWLER_DELAY = 1.5

# 请求超时时间（秒）
REQUEST_TIMEOUT = 30

# User-Agent
USER_AGENT = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'

# 是否跳过SSL验证
SKIP_SSL_VERIFY = True

# ==================== 日志配置 ====================
# 是否显示详细日志
VERBOSE = False

# ==================== 路径配置 ====================
# 源代码目录
SRC_DIR = os.path.join(PROJECT_ROOT, 'src')

# 样例数据目录
SAMPLES_DIR = os.path.join(PROJECT_ROOT, 'samples')

# 测试文件目录
TESTS_DIR = os.path.join(PROJECT_ROOT, 'tests')

# 文档目录
DOCS_DIR = os.path.join(PROJECT_ROOT, 'docs')

# 脚本目录
SCRIPTS_DIR = os.path.join(PROJECT_ROOT, 'scripts')

# ==================== 数据处理配置 ====================
# 传记文本最大长度（用于AI解析，避免token过多）
MAX_BIOGRAPHY_LENGTH = 5000

# 批处理大小（每次处理的数量）
BATCH_SIZE = 100


def get_config_summary():
    """
    获取配置摘要（用于调试）
    """
    return {
        'database': DATABASE_PATH,
        'ai_host': AI_CONFIG.host,
        'api_key': AI_CONFIG.api_key[:20] + '...' if AI_CONFIG.api_key else 'Not Set',
        'model': AI_CONFIG.model,
        'max_tokens': AI_CONFIG.max_tokens,
        'temperature': AI_CONFIG.temperature,
        'rate_limit': f'{AI_CONFIG.rate_limit_interval}s',
        'crawler_delay': f'{CRAWLER_DELAY}s',
        'base_url': BASE_URL,
    }


def print_config():
    """
    打印配置信息
    """
    print("=" * 60)
    print("当前配置:")
    print("=" * 60)
    for key, value in get_config_summary().items():
        print(f"  {key:15s}: {value}")
    print("=" * 60)


if __name__ == '__main__':
    # 直接运行此文件时，显示配置信息
    print_config()
