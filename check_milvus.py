"""
验证 Milvus 知识点导入结果
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "backend"))

from app.utils.db_milvus import get_milvus_client
from pymilvus import Collection

def check_knowledge_points():
    """检查知识点集合"""
    client = get_milvus_client()
    collection_name = "knowledge_points"

    # 获取集合统计信息
    try:
        collection = client.get_collection(collection_name)
        collection.load()

        # 获取记录数
        num_entities = collection.num_entities

        print(f"\n{'='*60}")
        print(f"Collection: {collection_name}")
        print(f"{'='*60}")
        print(f"总记录数: {num_entities}")
        print(f"{'='*60}\n")

        # 查询一些样例数据（使用简单查询）
        # 创建一个查询向量（全零向量）
        query_vectors = [[0.0] * 1024]

        # 查询所有知识点样例
        results = client.search(
            collection_name=collection_name,
            query_vectors=query_vectors,
            top_k=10,
            output_fields=["content", "metadata"]
        )

        print("知识点样例（前10条）:")
        print("-" * 60)

        physics_count = 0
        chemistry_count = 0

        for i, hit in enumerate(results[0], 1):
            content = hit.entity.get('content')
            metadata = hit.entity.get('metadata')
            subject = metadata.get('subject', 'unknown')

            if subject == 'physics':
                physics_count += 1
            elif subject == 'chemistry':
                chemistry_count += 1

            print(f"{i}. [{subject}] {content}")
            print(f"   模块: {metadata.get('module', 'N/A')}")
            print(f"   知识块: {metadata.get('block', 'N/A')}")
            print()

        print(f"\n统计信息:")
        print(f"物理知识点: {physics_count} 条（样例）")
        print(f"化学知识点: {chemistry_count} 条（样例）")
        print(f"总计: {num_entities} 条")

    except Exception as e:
        print(f"❌ 查询失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    check_knowledge_points()
