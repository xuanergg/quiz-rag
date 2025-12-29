"""
详细检查 Milvus 知识点数据
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "backend"))

from app.utils.db_milvus import get_milvus_client
from pymilvus import Collection

def check_knowledge_points_detail():
    """详细检查知识点集合"""
    client = get_milvus_client()
    collection_name = "knowledge_points"

    try:
        collection = client.get_collection(collection_name)
        collection.load()

        # 获取记录数
        num_entities = collection.num_entities
        print(f"总记录数: {num_entities}\n")

        # 查询所有数据，按 subject 统计
        query_vectors = [[0.0] * 1024]

        # 查询更多样例
        results = client.search(
            collection_name=collection_name,
            query_vectors=query_vectors,
            top_k=50,
            output_fields=["id", "content", "metadata"]
        )

        # 统计不同 subject
        subject_counts = {}
        sample_data = {}

        for hit in results[0]:
            metadata = hit.entity.get('metadata')
            subject = metadata.get('subject', 'unknown')

            if subject not in subject_counts:
                subject_counts[subject] = 0
                sample_data[subject] = []

            subject_counts[subject] += 1

            # 保存前3个样例
            if len(sample_data[subject]) < 3:
                sample_data[subject].append({
                    'id': hit.entity.get('id'),
                    'content': hit.entity.get('content'),
                    'metadata': metadata
                })

        print("按学科统计（样例50条）:")
        print("-" * 60)
        for subject, count in subject_counts.items():
            print(f"{subject}: {count} 条")

        print("\n各学科样例数据:")
        print("=" * 60)
        for subject, samples in sample_data.items():
            print(f"\n【{subject}】")
            print("-" * 60)
            for i, sample in enumerate(samples, 1):
                print(f"{i}. ID: {sample['id']}")
                print(f"   内容: {sample['content']}")
                print(f"   模块: {sample['metadata'].get('module', 'N/A')}")
                print(f"   知识块: {sample['metadata'].get('block', 'N/A')}")
                print()

    except Exception as e:
        print(f"❌ 查询失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    check_knowledge_points_detail()
