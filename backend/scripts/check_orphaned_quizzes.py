"""
检查并清理孤立的 MinIO quiz 文件

查找 MinIO 中存在但数据库中不存在的 quiz 文件夹
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.db_mongo import get_db
from app.utils.minio_client import get_minio_client


def check_orphaned_quizzes():
    """检查孤立的 quiz 文件"""
    minio_client = get_minio_client()
    db = get_db()
    quiz_collection = db["structured_quizzes"]

    # 获取 MinIO 中的 quiz 前缀
    info = minio_client.list_storage_info()
    minio_quizzes = set(k for k in info['prefix_stats'].keys() if k.startswith('quiz_'))

    # 获取数据库中的 quiz IDs
    db_quiz_ids = set()
    for doc in quiz_collection.find({}, {"_id": 1}):
        quiz_id = str(doc["_id"])
        db_quiz_ids.add(f"quiz_{quiz_id}")

    # 找出孤立的 quiz
    orphaned = minio_quizzes - db_quiz_ids

    print("\n" + "=" * 60)
    print("孤立 Quiz 检查")
    print("=" * 60)
    print(f"MinIO 中的 quiz: {len(minio_quizzes)}")
    print(f"数据库中的 quiz: {len(db_quiz_ids)}")
    print(f"孤立的 quiz: {len(orphaned)}")
    print()

    if orphaned:
        print("可删除的孤立 quiz 文件夹:")
        total_size = 0
        for q in sorted(orphaned):
            stats = info['prefix_stats'][q]
            size_mb = round(stats['size'] / 1024 / 1024, 2)
            total_size += stats['size']
            print(f"  {q}: {stats['count']} 文件, {size_mb} MB")

        print(f"\n可释放空间: {round(total_size / 1024 / 1024, 2)} MB")

        confirm = input("\n确认删除这些孤立文件? (yes/no): ")
        if confirm.lower() in ['yes', 'y']:
            for prefix in orphaned:
                print(f"删除 {prefix}/")
                minio_client.delete_files_by_prefix(prefix + '/')
            print(f"\n已删除 {len(orphaned)} 个孤立 quiz 文件夹")
    else:
        print("没有发现孤立文件")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    check_orphaned_quizzes()
