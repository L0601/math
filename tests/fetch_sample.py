#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
抓取样例页面用于分析格式
"""
import requests
import time
from pathlib import Path


def fetch_and_save(url, filename):
    """
    抓取页面并保存到本地
    """
    print(f"正在抓取: {url}")
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }

    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.encoding = 'utf-8'

        if response.status_code == 200:
            # 保存到samples目录
            samples_dir = Path('samples')
            samples_dir.mkdir(exist_ok=True)

            filepath = samples_dir / filename
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(response.text)

            print(f"✓ 已保存到: {filepath}")
            print(f"  文件大小: {len(response.text)} 字符")
            return True
        else:
            print(f"✗ 请求失败: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ 抓取失败: {e}")
        return False


def main():
    """
    抓取样例页面
    """
    # 抓取列表页
    print("=" * 60)
    print("1. 抓取列表页（letter-a）")
    print("=" * 60)
    fetch_and_save(
        'https://mathshistory.st-andrews.ac.uk/Biographies/letter-a/',
        'list_page_letter_a.html'
    )

    time.sleep(2)  # 礼貌性等待

    # 抓取一个详情页
    print("\n" + "=" * 60)
    print("2. 抓取详情页（Abel）")
    print("=" * 60)
    fetch_and_save(
        'https://mathshistory.st-andrews.ac.uk/Biographies/Abel/',
        'detail_page_abel.html'
    )

    print("\n" + "=" * 60)
    print("抓取完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()