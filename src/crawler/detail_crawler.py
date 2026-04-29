#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段2：抓取详情页数据
从数据库中读取 pending 状态的记录，抓取详情页并提取详细信息
"""
import time
import re
from typing import Optional, Dict
import requests
from bs4 import BeautifulSoup
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))
from utils.database import Database
from config import USER_AGENT, REQUEST_TIMEOUT, SKIP_SSL_VERIFY


class DetailPageCrawler:
    """详情页爬虫"""

    def __init__(self, db: Database):
        """
        初始化爬虫

        Args:
            db: 数据库实例
        """
        self.db = db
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
            response = requests.get(
                url,
                headers=self.headers,
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            response.encoding = 'utf-8'

            if response.status_code == 200:
                return response.text
            else:
                print(f"  ✗ HTTP {response.status_code}")
                return None
        except Exception as e:
            print(f"  ✗ 异常: {e}")
            return None

    def parse_detail_page(self, html: str, detail_url: str) -> Dict:
        """
        解析详情页，提取详细信息

        Args:
            html: 详情页HTML
            detail_url: 详情页URL（用于拼接图片URL）

        Returns:
            提取的信息字典
        """
        soup = BeautifulSoup(html, 'html.parser')
        data = {}

        # 提取 Quick Info 部分的信息
        # 格式：
        # <dt>Born</dt>
        # <dd>5 August 1802 <br/> Frindöe (near Stavanger), Norway</dd>

        # 提取出生信息
        born_dt = soup.find('dt', string='Born')
        if born_dt:
            born_dd = born_dt.find_next_sibling('dd')
            if born_dd:
                # 提取完整出生日期
                born_text = born_dd.get_text(strip=True, separator=' ')
                # 分割日期和地点（用br标签或换行分割）
                parts = re.split(r'\s{2,}', born_text)
                if len(parts) >= 1:
                    data['birth_date'] = parts[0].strip()
                if len(parts) >= 2:
                    data['birth_place_en'] = parts[1].strip()

        # 提取死亡信息
        died_dt = soup.find('dt', string='Died')
        if died_dt:
            died_dd = died_dt.find_next_sibling('dd')
            if died_dd:
                died_text = died_dd.get_text(strip=True, separator=' ')
                parts = re.split(r'\s{2,}', died_text)
                if len(parts) >= 1:
                    data['death_date'] = parts[0].strip()
                if len(parts) >= 2:
                    data['death_place_en'] = parts[1].strip()

        # 提取简介
        summary_dt = soup.find('dt', string='Summary')
        if summary_dt:
            summary_dd = summary_dt.find_next_sibling('dd')
            if summary_dd:
                # 提取纯文本，去掉HTML标签
                summary_text = summary_dd.get_text(strip=True)
                data['summary_en'] = summary_text

        # 提取图片URL
        thumbnail = soup.find('img', class_='biography-thumbnail')
        if thumbnail and thumbnail.get('src'):
            # 拼接完整URL
            # src="thumbnail.jpg" -> https://.../Abel/thumbnail.jpg
            img_src = thumbnail['src']
            if not img_src.startswith('http'):
                # 确保detail_url以/结尾
                base_url = detail_url if detail_url.endswith('/') else detail_url + '/'
                data['image_url'] = base_url + img_src

        # 保存原始HTML
        data['raw_html'] = html

        return data

    def crawl_one_mathematician(self, mathematician_id: int, detail_url: str) -> bool:
        """
        抓取一位数学家的详情页

        Args:
            mathematician_id: 数学家ID
            detail_url: 详情页URL

        Returns:
            是否成功
        """
        # 抓取页面
        html = self.fetch_page(detail_url)
        if not html:
            return False

        # 解析页面
        data = self.parse_detail_page(html, detail_url)

        # 更新数据库
        self.db.update_mathematician_detail(
            mathematician_id=mathematician_id,
            birth_date=data.get('birth_date'),
            birth_place_en=data.get('birth_place_en'),
            death_date=data.get('death_date'),
            death_place_en=data.get('death_place_en'),
            summary_en=data.get('summary_en'),
            image_url=data.get('image_url'),
            raw_html=data.get('raw_html')
        )

        return True

    def crawl_pending_mathematicians(self, limit: int = 10, delay: float = 2.0):
        """
        抓取所有待处理的数学家详情页

        Args:
            limit: 每次处理的数量
            delay: 每次请求之间的延迟（秒）
        """
        print(f"\n{'=' * 60}")
        print("阶段2：抓取详情页数据")
        print('=' * 60)

        # 获取待处理的记录
        pending = self.db.get_mathematicians_by_status('pending', limit=limit)

        if not pending:
            print("\n没有待处理的记录（状态：pending）")
            return

        total = len(pending)
        success_count = 0
        fail_count = 0

        print(f"\n找到 {total} 位待抓取详情页的数学家")

        for idx, mathematician in enumerate(pending, 1):
            mathematician_id = mathematician['id']
            name_en = mathematician['name_en']
            detail_url = mathematician['detail_url']

            print(f"\n[{idx}/{total}] {name_en}")
            print(f"  URL: {detail_url}")

            # 抓取详情页
            if self.crawl_one_mathematician(mathematician_id, detail_url):
                print("  ✓ 抓取成功")
                success_count += 1
            else:
                print("  ✗ 抓取失败")
                fail_count += 1

            # 延迟，避免请求过快
            if idx < total:
                time.sleep(delay)

        print(f"\n{'=' * 60}")
        print(f"阶段2完成！")
        print(f"  成功: {success_count}")
        print(f"  失败: {fail_count}")
        print('=' * 60)


def main():
    """
    主函数：执行阶段2爬虫
    """
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    # 连接数据库（使用config中的路径）
    db = Database()
    db.connect()

    # 创建爬虫实例
    crawler = DetailPageCrawler(db)

    # 抓取待处理的详情页
    # limit: 每次处理的数量，可以设置为较小的值进行测试
    # delay: 请求延迟（秒），避免请求过快
    crawler.crawl_pending_mathematicians(limit=1000, delay=0)

    # 关闭数据库连接
    db.close()

    print("\n✓ 阶段2完成！")
    print("  状态已更新为: pending_ai (待AI解析)")


if __name__ == '__main__':
    main()
