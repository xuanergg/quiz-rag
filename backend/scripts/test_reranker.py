"""
测试 Reranker 模型功能
验证 SiliconFlow 的 Rerank API 是否正常工作
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.llm_client import get_llm_client
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_rerank_api():
    """测试 Rerank API"""

    print("\n" + "="*80)
    print("测试 Reranker 模型功能")
    print("="*80 + "\n")

    llm_client = get_llm_client()

    # 测试案例：物理题目
    query = "一个物体从静止开始做匀加速直线运动，加速度为2m/s²，求5秒后的速度和位移"

    # 候选知识点（模拟向量检索结果）
    candidates = [
        "加速度",
        "匀变速直线运动推论",
        "速度时间公式",
        "平均速度、瞬时速度",
        "竖直上抛",  # 不相关
        "光电效应",  # 不相关
        "位移、路程",
        "质点、参考系",
        "自由落体",  # 不太相关
        "圆周运动的运动学问题",  # 不相关
    ]

    print(f"查询：{query}\n")
    print("候选知识点：")
    for i, doc in enumerate(candidates, 1):
        print(f"  {i}. {doc}")

    print("\n" + "-"*80)
    print("调用 Reranker 模型重排...")
    print("-"*80 + "\n")

    try:
        # 调用 Rerank API
        results = llm_client.rerank(
            query=query,
            documents=candidates,
            top_k=5  # 返回前5个
        )

        if results:
            print("重排结果：\n")
            for i, result in enumerate(results, 1):
                index = result.get('index', -1)
                doc = result.get('document', '')
                score = result.get('relevance_score', 0)

                print(f"{i}. {doc}")
                print(f"   原始位置: #{index+1}")
                print(f"   相关性分数: {score:.4f}")
                print()

            # 分析
            print("-"*80)
            print("分析：")

            relevant = ["加速度", "匀变速直线运动推论", "速度时间公式", "位移、路程"]
            top_docs = [r.get('document', '') for r in results[:5]]

            matched = sum(1 for doc in top_docs if any(rel in doc for rel in relevant))
            print(f"  预期相关知识点: {len(relevant)} 个")
            print(f"  Top5 中匹配: {matched} 个")
            print(f"  准确率: {matched/len(relevant)*100:.1f}%")

            # 检查是否过滤掉不相关的
            irrelevant = ["竖直上抛", "光电效应", "圆周运动"]
            filtered_out = sum(1 for doc in irrelevant if doc not in top_docs)
            print(f"  不相关知识点被过滤: {filtered_out}/{len(irrelevant)}")

        else:
            print("⚠️  未返回结果")

    except Exception as e:
        logger.error(f"Rerank 测试失败: {e}")
        print(f"\n❌ 测试失败: {e}")
        print("\n可能的原因：")
        print("1. Rerank API endpoint 不正确")
        print("2. 模型名称配置错误")
        print("3. API 权限问题")
        print("\n降级方案：系统会自动使用 LLM 进行重排")

    print("\n" + "="*80)
    print("测试完成")
    print("="*80)


def test_with_different_models():
    """测试不同的 Reranker 模型"""

    print("\n" + "="*80)
    print("测试不同 Reranker 模型的效果")
    print("="*80 + "\n")

    llm_client = get_llm_client()

    query = "光电效应实验中，用波长为λ的光照射某金属表面"
    documents = [
        "光电效应",
        "逸出功",
        "光的干涉",  # 不相关
        "波粒二象性",
        "光的衍射",  # 不相关
        "电场强度",  # 不相关
    ]

    models = [
        "BAAI/bge-reranker-v2-m3",  # 推荐
        "Qwen/Qwen3-Reranker-0.6B",  # 轻量级
    ]

    for model in models:
        print(f"\n测试模型: {model}")
        print("-"*80)

        try:
            results = llm_client.rerank(
                query=query,
                documents=documents,
                model=model,
                top_k=3
            )

            if results:
                print("Top 3 结果：")
                for i, result in enumerate(results[:3], 1):
                    doc = result.get('document', '')
                    score = result.get('relevance_score', 0)
                    print(f"  {i}. {doc} ({score:.4f})")
            else:
                print("  未返回结果")

        except Exception as e:
            print(f"  ❌ 失败: {e}")


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='测试 Reranker 模型')
    parser.add_argument(
        '--compare',
        action='store_true',
        help='对比不同模型'
    )

    args = parser.parse_args()

    if args.compare:
        test_with_different_models()
    else:
        test_rerank_api()
