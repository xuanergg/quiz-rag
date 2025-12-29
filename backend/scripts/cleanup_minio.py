"""
MinIO 存储清理脚本

使用方法:
    # 查看存储信息
    python scripts/cleanup_minio.py info

    # 清理临时 OCR 文件
    python scripts/cleanup_minio.py cleanup temp_ocr/

    # 清理指定 quiz 的文件
    python scripts/cleanup_minio.py cleanup quiz_6950e3304fcd033e0abcee9e/
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.minio_client import get_minio_client


def print_storage_info():
    """打印存储信息"""
    minio_client = get_minio_client()
    info = minio_client.list_storage_info()

    print("\n" + "=" * 60)
    print("MinIO 存储信息")
    print("=" * 60)
    print(f"总文件数: {info['total_count']}")
    print(f"总大小: {info['total_size_mb']} MB")
    print()

    if info['prefix_stats']:
        print("按前缀统计:")
        for prefix, stats in sorted(info['prefix_stats'].items()):
            size_mb = round(stats['size'] / 1024 / 1024, 2)
            print(f"  {prefix}: {stats['count']} 文件, {size_mb} MB")
    print("=" * 60 + "\n")

    # 列出所有 quiz 前缀
    quiz_prefixes = [k for k in info['prefix_stats'] if k.startswith('quiz_')]
    if quiz_prefixes:
        print(f"发现 {len(quiz_prefixes)} 个 quiz 文件夹:")
        for q in sorted(quiz_prefixes):
            stats = info['prefix_stats'][q]
            size_mb = round(stats['size'] / 1024 / 1024, 2)
            print(f"  {q}: {stats['count']} 文件, {size_mb} MB")
        print()

    # 列出临时文件
    temp_prefixes = [k for k in info['prefix_stats'] if 'temp' in k.lower()]
    if temp_prefixes:
        print(f"发现临时文件文件夹:")
        for t in sorted(temp_prefixes):
            stats = info['prefix_stats'][t]
            size_mb = round(stats['size'] / 1024 / 1024, 2)
            print(f"  {t}: {stats['count']} 文件, {size_mb} MB")
        print()


def cleanup_prefix(prefix: str):
    """清理指定前缀的文件"""
    if not prefix.endswith('/'):
        prefix += '/'

    print(f"\n清理前缀: {prefix}")
    print("-" * 60)

    minio_client = get_minio_client()

    # 先查看要删除的文件
    files = minio_client.list_files(prefix=prefix)
    if not files:
        print("没有找到文件")
        return

    print(f"找到 {len(files)} 个文件:")
    for f in files[:10]:  # 只显示前10个
        print(f"  - {f}")
    if len(files) > 10:
        print(f"  ... 还有 {len(files) - 10} 个文件")

    # 确认删除
    confirm = input("\n确认删除这些文件? (yes/no): ")
    if confirm.lower() not in ['yes', 'y']:
        print("已取消")
        return

    # 执行删除
    count = minio_client.delete_files_by_prefix(prefix)
    print(f"\n已删除 {count} 个文件")


def cleanup_temp_files():
    """清理所有临时文件"""
    minio_client = get_minio_client()
    info = minio_client.list_storage_info()

    temp_prefixes = [k for k in info['prefix_stats'].keys() if 'temp' in k.lower()]

    if not temp_prefixes:
        print("没有找到临时文件")
        return

    print(f"找到 {len(temp_prefixes)} 个临时文件夹:")
    for t in temp_prefixes:
        stats = info['prefix_stats'][t]
        size_mb = round(stats['size'] / 1024 / 1024, 2)
        print(f"  {t}: {stats['count']} 文件, {size_mb} MB")

    confirm = input("\n确认删除所有临时文件? (yes/no): ")
    if confirm.lower() not in ['yes', 'y']:
        print("已取消")
        return

    total_deleted = 0
    for prefix in temp_prefixes:
        print(f"\n清理 {prefix}/")
        count = minio_client.delete_files_by_prefix(prefix + '/')
        total_deleted += count

    print(f"\n总共删除 {total_deleted} 个文件")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return

    command = sys.argv[1]

    if command == "info":
        print_storage_info()

    elif command == "cleanup":
        if len(sys.argv) < 3:
            print("请指定要清理的前缀，或使用 'temp' 清理所有临时文件")
            print("示例: python scripts/cleanup_minio.py cleanup temp_ocr/")
            print("      python scripts/cleanup_minio.py cleanup temp")
            return

        target = sys.argv[2]
        if target == "temp":
            cleanup_temp_files()
        else:
            cleanup_prefix(target)

    else:
        print("未知命令，使用: info 或 cleanup")
        print(__doc__)


if __name__ == "__main__":
    main()
