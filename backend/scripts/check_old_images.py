"""
检查旧的 images/ 和 files/ 文件夹是否还在使用
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.db_mongo import get_db
from app.utils.minio_client import get_minio_client


def check_old_folders():
    """检查旧文件夹的使用情况"""
    minio_client = get_minio_client()
    db = get_db()
    quizzes = db["structured_quizzes"]

    # 获取旧文件夹中的文件
    info = minio_client.list_storage_info()

    print("\n" + "=" * 60)
    print("旧文件夹检查")
    print("=" * 60)

    # 检查 images 文件夹
    if 'images' in info['prefix_stats']:
        images_files = minio_client.list_files(prefix="images/")
        print(f"\nimages/ 文件夹: {len(images_files)} 文件")

        # 检查数据库中是否有引用
        # 检查 structured_content 和 original_content 中是否包含这些文件名
        used_count = 0
        for img_file in images_files[:20]:  # 只检查前20个
            img_name = img_file.split('/')[-1]
            # 检查是否有 quiz 引用此图片
            count = quizzes.count_documents({
                "$or": [
                    {"original_content": {"$regex": img_name}},
                    {"structured_content": {"$regex": img_name}},
                    {"images.url": {"$regex": img_name}}
                ]
            })
            if count > 0:
                used_count += 1
                print(f"  - {img_name}: 被 {count} 个 quiz 引用")

        print(f"检查了前 20 个文件，{used_count} 个被引用")

    # 检查 files 文件夹
    if 'files' in info['prefix_stats']:
        files_list = minio_client.list_files(prefix="files/")
        print(f"\nfiles/ 文件夹: {len(files_list)} 文件")
        for f in files_list:
            print(f"  - {f}")

    print("\n" + "=" * 60)

    # 询问是否清理
    if 'images' in info['prefix_stats']:
        confirm = input("\n是否清理 images/ 文件夹? (yes/no): ")
        if confirm.lower() in ['yes', 'y']:
            count = minio_client.delete_files_by_prefix("images/")
            print(f"已删除 {count} 个文件")

    if 'files' in info['prefix_stats']:
        confirm = input("\n是否清理 files/ 文件夹? (yes/no): ")
        if confirm.lower() in ['yes', 'y']:
            count = minio_client.delete_files_by_prefix("files/")
            print(f"已删除 {count} 个文件")


if __name__ == "__main__":
    check_old_folders()
