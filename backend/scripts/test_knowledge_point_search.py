"""
测试知识点检索功能
验证 Milvus 向量检索是否正常工作
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.llm_client import get_llm_client
from app.utils.db_milvus import get_milvus_client
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_knowledge_point_search():
    """测试知识点检索"""

    logger.info("="*60)
    logger.info("开始测试知识点检索功能")
    logger.info("="*60)

    # 初始化客户端
    llm_client = get_llm_client()
    milvus_client = get_milvus_client()
    collection_name = "knowledge_points"

    # 测试查询列表
    test_queries = [
        "一个物体做匀加速直线运动，初速度为零，加速度为2m/s²",
        "光电效应实验中，用波长为λ的光照射某金属表面",
        "两个小球发生完全弹性碰撞",
        "简谐运动的振幅和周期",
        "电场强度的定义和计算方法",
    ]

    print("\n" + "="*60)
    print("测试不同题目的知识点匹配效果")
    print("="*60 + "\n")

    for i, query in enumerate(test_queries, 1):
        print(f"\n【测试 {i}】")
        print(f"题目描述: {query}")
        print("-" * 60)

        try:
            # 步骤1: 向量化查询
            logger.info(f"正在向量化查询 {i}...")
            query_vector = llm_client.get_embedding(query)

            # 步骤2: 在 Milvus 中检索
            logger.info(f"在 Milvus 中检索...")
            search_results = milvus_client.search(
                collection_name=collection_name,
                query_vectors=[query_vector],
                top_k=10,  # 返回前10个
                output_fields=["content", "metadata"]
            )

            # 步骤3: 显示结果
            similarity_threshold = 0.5

            if search_results and len(search_results) > 0:
                matched_count = 0
                print(f"检索结果 (相似度阈值: {similarity_threshold}):")

                for rank, hit in enumerate(search_results[0], 1):
                    similarity = hit.distance
                    knowledge_tag = hit.entity.get('content')
                    metadata = hit.entity.get('metadata')

                    if similarity >= similarity_threshold:
                        matched_count += 1
                        print(f"  {rank}. {knowledge_tag}")
                        print(f"     相似度: {similarity:.3f}")
                        print(f"     模块: {metadata.get('module', 'N/A')}")
                        print(f"     知识块: {metadata.get('block', 'N/A')}")

                if matched_count == 0:
                    print(f"  未找到相似度 >= {similarity_threshold} 的知识点")
            else:
                print("  未找到匹配结果")

        except Exception as e:
            logger.error(f"测试查询 {i} 失败: {e}")
            print(f"  ✗ 检索失败: {e}")

    print("\n" + "="*60)
    print("测试完成")
    print("="*60)


def test_collection_stats():
    """测试 collection 统计信息"""

    logger.info("="*60)
    logger.info("查询 Collection 统计信息")
    logger.info("="*60)

    milvus_client = get_milvus_client()
    collection_name = "knowledge_points"

    try:
        from pymilvus import utility, Collection

        # 检查 collection 是否存在
        if not utility.has_collection(collection_name):
            logger.error(f"Collection '{collection_name}' 不存在，请先运行导入脚本")
            return

        # 获取 collection
        collection = Collection(collection_name)
        collection.load()

        # 获取统计信息
        num_entities = collection.num_entities
        logger.info(f"✓ Collection: {collection_name}")
        logger.info(f"✓ 知识点数量: {num_entities}")

        print(f"\n{'='*60}")
        print(f"Collection: {collection_name}")
        print(f"知识点数量: {num_entities}")
        print(f"{'='*60}\n")

    except Exception as e:
        logger.error(f"查询统计信息失败: {e}")


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='测试知识点检索功能')
    parser.add_argument(
        '--stats',
        action='store_true',
        help='只显示统计信息'
    )

    args = parser.parse_args()

    if args.stats:
        test_collection_stats()
    else:
        test_collection_stats()
        test_knowledge_point_search()
