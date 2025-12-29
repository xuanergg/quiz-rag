#!/usr/bin/env python3
"""
测试 WMF 转 PNG 功能
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.db_mongo import get_db
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_wmf_conversion():
    """测试最新上传的试卷中的 WMF 图片转换情况"""

    print("\n" + "="*80)
    print("测试 WMF 转 PNG 功能")
    print("="*80 + "\n")

    db = get_db()
    latest = db['structured_quizzes'].find_one(sort=[('created_at', -1)])

    if not latest:
        print("❌ 未找到任何结构化试卷")
        return

    print(f"✓ 找到最新试卷: {latest.get('exam_title', 'Unknown')}")
    print(f"  上传时间: {latest.get('created_at', 'Unknown')}")
    print()

    images = latest.get('images', [])
    if not images:
        print("❌ 该试卷没有图片")
        return

    print(f"总图片数: {len(images)}")
    print("-"*80)

    wmf_count = 0
    png_count = 0
    other_count = 0

    for img in images:
        url = img.get('url', '')
        index = img.get('index', '?')

        if not url:
            print(f"  图片 {index}: ❌ 未上传")
            continue

        ext = url.split('.')[-1].lower()

        if ext in ['wmf', 'x-wmf', 'emf', 'x-emf']:
            wmf_count += 1
            print(f"  图片 {index}: ⚠️  WMF (未转换) - {url}")
        elif ext == 'png':
            png_count += 1
            # 检查是否是从 WMF 转换来的（通过文件名判断）
            if 'wmf' in url.lower() or img.get('original_format', '').lower() in ['wmf', 'x-wmf']:
                print(f"  图片 {index}: ✅ PNG (从WMF转换) - {url}")
            else:
                print(f"  图片 {index}: ✅ PNG (原始) - {url}")
        else:
            other_count += 1
            print(f"  图片 {index}: ✓ {ext.upper()} - {url}")

    print("-"*80)
    print(f"\n统计:")
    print(f"  PNG 图片: {png_count}")
    print(f"  未转换的 WMF: {wmf_count}")
    print(f"  其他格式: {other_count}")

    if wmf_count > 0:
        print(f"\n⚠️  警告: 仍有 {wmf_count} 个 WMF 文件未能转换为 PNG")
        print(f"  建议: 确保 ImageMagick 已正确安装并支持 WMF 格式")
        print(f"  测试命令: convert -list format | grep WMF")
    else:
        print(f"\n✅ 所有 WMF 文件已成功转换为 PNG!")

    print("\n" + "="*80)


if __name__ == '__main__':
    test_wmf_conversion()
