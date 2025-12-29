#!/usr/bin/env python3
"""检查MongoDB中的试卷数据"""

import re
import json

def main():
    # 使用同步的pymongo
    try:
        from pymongo import MongoClient
    except ImportError:
        print("❌ 需要安装 pymongo: pip install pymongo")
        return

    # 连接到远程MongoDB
    MONGO_HOST = "115.190.233.159"
    MONGO_PORT = 27017
    MONGO_USERNAME = "root"
    MONGO_PASSWORD = "xuan1234"
    MONGO_DATABASE = "quiz_rag"

    connection_string = f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}@{MONGO_HOST}:{MONGO_PORT}/"
    client = MongoClient(connection_string)
    db = client[MONGO_DATABASE]

    # 先列出最近的试卷
    print("\n最近的5条试卷记录:")
    recent_quizzes = db["quizzes"].find().sort("created_at", -1).limit(5)
    for i, q in enumerate(recent_quizzes, 1):
        print(f"  {i}. ID: {q.get('_id')}, 标题: {q.get('exam_title', 'N/A')[:50]}")

    # 尝试查找指定ID的试卷
    quiz = db["quizzes"].find_one({"_id": "6937c4f9d75cb213ac6c2a3d"})

    if not quiz:
        # 如果找不到,使用最新的
        print("\n⚠️  未找到指定ID的试卷,使用最新的试卷")
        quiz = db["quizzes"].find_one(sort=[("created_at", -1)])

    if not quiz:
        print("❌ 数据库中没有试卷")
        return

    print(f"\n当前检查的试卷ID: {quiz.get('_id')}")

    print("=" * 70)
    print("📋 试卷数据检查")
    print("=" * 70)

    # 检查原始内容
    original_content = quiz.get("original_content", "")
    print(f"\n1. 原始内容 (original_content):")
    print(f"   长度: {len(original_content)} 字符")

    # 检查图片
    images_in_original = re.findall(r'!\[.*?\]\((http[s]?://[^\)]+)\)', original_content)
    print(f"   图片数量: {len(images_in_original)}")

    if len(images_in_original) > 0:
        print(f"\n   前3个图片URL:")
        for i, url in enumerate(images_in_original[:3], 1):
            print(f"     {i}. {url[:80]}...")

    # 检查结构化内容
    structured_content = quiz.get("structured_content", "")
    print(f"\n2. 结构化内容 (structured_content):")
    print(f"   长度: {len(structured_content)} 字符")

    images_in_structured = re.findall(r'!\[.*?\]\((http[s]?://[^\)]+)\)', structured_content)
    print(f"   图片数量: {len(images_in_structured)}")

    if len(images_in_structured) > 0:
        print(f"\n   前3个图片URL:")
        for i, url in enumerate(images_in_structured[:3], 1):
            print(f"     {i}. {url[:80]}...")

    # 检查问题
    print(f"\n3. 问题分析:")
    if len(images_in_original) == 0:
        print(f"   ⚠️  原始内容中没有图片URL！")
        print(f"   这说明 document_parser.parse_document() 没有正确处理图片")
    elif len(images_in_structured) < len(images_in_original):
        print(f"   ⚠️  结构化内容丢失了 {len(images_in_original) - len(images_in_structured)} 张图片!")
        print(f"   这说明 LLM 在结构化时没有保留所有图片")
    elif len(images_in_structured) == 0:
        print(f"   ⚠️  两处都没有图片URL!")
    else:
        print(f"   ✓ 图片数量一致")

    # 显示原始内容的前500字符
    print(f"\n4. 原始内容前500字符:")
    print("=" * 70)
    print(original_content[:500])
    print("=" * 70)

    client.close()

if __name__ == '__main__':
    main()
