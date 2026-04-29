#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段1：抓取列表页数据
从 a-z 的列表页中提取数学家基本信息并存入数据库
"""
import random
import re
import time
from typing import List, Tuple, Optional
import requests
from bs4 import BeautifulSoup
import sys
import os

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from utils.database import Database
from config import BASE_URL, USER_AGENT, REQUEST_TIMEOUT, SKIP_SSL_VERIFY


class ListPageCrawler:
    """列表页爬虫"""

    def __init__(self, db: Database):
        """
        初始化爬虫

        Args:
            db: 数据库实例
        """
        self.db = db
        self.base_url = BASE_URL
        self.headers = {'User-Agent': USER_AGENT}
        self.timeout = REQUEST_TIMEOUT
        self.verify_ssl = not SKIP_SSL_VERIFY

    def fetch_page(self, url: str) -> Optional[str]:
        """
        抓取页面HTML

        Args:
            url: 页面URL

        Returns:
            HTML内容，失败返回None
        """
        try:
            print(f"  正在抓取: {url}")
            response = requests.get(
                url,
                headers=self.headers,
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            response.encoding = 'utf-8'

            if response.status_code == 200:
                print(f"  ✓ 抓取成功，大小: {len(response.text)} 字符")
                return response.text
            else:
                print(f"  ✗ 抓取失败: HTTP {response.status_code}")
                return None
        except Exception as e:
            print(f"  ✗ 抓取异常: {e}")
            return None

    def parse_list_page(self, html: str) -> List[Tuple[str, int, int, str]]:
        """
        解析列表页，提取数学家信息

        Args:
            html: 列表页HTML

        Returns:
            数学家信息列表，格式: [(name_en, birth_year, death_year, detail_url), ...]
        """
        soup = BeautifulSoup(html, 'html.parser')
        mathematicians = []

        # 查找所有 <li> 标签，其中包含数学家信息
        # 格式：<li><a href="../Abel/">Abel, Niels Henrik</a> (1802 - 1829)</li>
        items = soup.select('ul li')

        for item in items:
            link = item.find('a', href=re.compile(r'^\.\./[^/]+/$'))
            if not link:
                continue

            # 提取链接
            href = link['href']

            # 排除分类页面和特殊页面
            # 如：chronological, category-xxx
            if 'chronological' in href or 'category-' in href:
                continue

            # 提取姓名
            name_en = link.text.strip()

            # 从 ../Abel/ 提取 Abel
            match = re.search(r'\.\./([^/]+)/', href)
            if not match:
                continue

            mathematician_slug = match.group(1)
            detail_url = f"{self.base_url}/{mathematician_slug}/"

            # 提取年份信息
            # 格式：(1802 - 1829) 或 (287 BC - 212 BC) 或 (1945 - )
            text = item.text
            birth_year = None
            death_year = None

            # 匹配年份范围
            # 支持格式：(1802 - 1829), (287 BC - 212 BC), (1945 - )
            year_pattern = r'\((\d+)\s*(BC)?\s*-\s*(\d+)?\s*(BC)?\)'
            year_match = re.search(year_pattern, text)

            if year_match:
                # 出生年份
                birth_num = int(year_match.group(1))
                birth_bc = year_match.group(2)
                birth_year = -birth_num if birth_bc else birth_num

                # 死亡年份（可能为空，表示在世）
                death_num_str = year_match.group(3)
                if death_num_str:
                    death_num = int(death_num_str)
                    death_bc = year_match.group(4)
                    death_year = -death_num if death_bc else death_num

            mathematicians.append((name_en, birth_year, death_year, detail_url))

        return mathematicians

    def crawl_letter(self, letter: str) -> int:
        """
        抓取指定字母的列表页

        Args:
            letter: 字母（a-z）

        Returns:
            抓取到的数学家数量
        """
        print(f"\n{'=' * 60}")
        print(f"抓取字母: {letter.upper()}")
        print('=' * 60)

        # 构造URL
        url = f"{self.base_url}/letter-{letter}/"

        # 抓取页面
        html = self.fetch_page(url)
        if not html:
            return 0

        # 解析页面
        print("  正在解析...")
        mathematicians = self.parse_list_page(html)
        print(f"  ✓ 解析完成，找到 {len(mathematicians)} 位数学家")

        # 存入数据库
        print("  正在保存到数据库...")
        count = 0
        random.Random().shuffle(mathematicians)
        fetch_size = 100
        mathematicians = mathematicians if len(mathematicians) < fetch_size else mathematicians[:fetch_size]
        for name_en, birth_year, death_year, detail_url in mathematicians:
            mathematician_id = self.db.insert_mathematician_basic(
                name_en=name_en,
                birth_year=birth_year,
                death_year=death_year,
                detail_url=detail_url
            )
            if mathematician_id:
                count += 1

        print(f"  ✓ 已保存 {count} 位数学家到数据库")
        return count

    def crawl_all_letters(self, start_letter: str = 'a', end_letter: str = 'z'):
        """
        抓取所有字母的列表页

        Args:
            start_letter: 起始字母
            end_letter: 结束字母
        """
        letters = [chr(i) for i in range(ord(start_letter), ord(end_letter) + 1)]

        total_count = 0
        for letter in letters:
            count = self.crawl_letter(letter)
            total_count += count

            # 礼貌性等待，避免请求过快
            time.sleep(2)

        print(f"\n{'=' * 60}")
        print(f"阶段1完成！共抓取 {total_count} 位数学家")
        print('=' * 60)


def main():
    """
    主函数：执行阶段1爬虫
    """
    print("=" * 60)
    print("阶段1：抓取列表页数据")
    print("=" * 60)

    # 关闭SSL警告
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    # 连接数据库（使用config中的路径）
    db = Database()
    db.connect()

    # 创建爬虫实例
    crawler = ListPageCrawler(db)

    # 抓取所有字母的列表页
    # 可以指定范围，例如只抓取a-c: crawler.crawl_all_letters('a', 'c')
    crawler.crawl_all_letters('a', 'z')

    # 关闭数据库连接
    db.close()

    print("\n✓ 阶段1完成！数据已保存到 mathematicians.db")
    print("  状态: pending (待抓取详情页)")


if __name__ == '__main__':
    main()
