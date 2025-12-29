"""
对比测试：向量检索 vs 向量检索+LLM重排
展示两种方案的准确性差异
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.llm_client import get_llm_client
from app.utils.db_milvus import get_milvus_client
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_with_and_without_rerank():
    """对比测试：有无重排的效果"""

    print("\n" + "="*80)
    print("对比测试：向量检索 vs 向量检索+LLM重排")
    print("="*80 + "\n")

    llm_client = get_llm_client()
    milvus_client = get_milvus_client()
    collection_name = "knowledge_points"

    # 测试用例：故意包含一些可能误匹配的题目
    test_cases = [
        {
            "title": "测试1：匀加速直线运动",
            "content": "一个物体从静止开始做匀加速直线运动，加速度为2m/s²，求5秒后的速度和位移。",
            "expected": ["加速度", "匀变速直线运动推论", "速度时间公式"]
        },
        {
            "title": "测试2：光电效应",
            "content": "用波长为λ的光照射某金属表面，测得遏止电压为U，已知普朗克常量为h，求该金属的逸出功。",
            "expected": ["光电效应", "逸出功"]
        },
        {
            "title": "测试3：圆周运动",
            "content": "一个小球在竖直平面内做圆周运动，在最高点时绳子的拉力为零，求小球的速度。",
            "expected": ["圆周运动的动力学问题", "竖直面内的圆周"]
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*80}")
        print(f"{test_case['title']}")
        print(f"{'='*80}")
        print(f"题目内容：{test_case['content']}")
        print(f"预期知识点：{', '.join(test_case['expected'])}")
        print(f"\n{'-'*80}")

        # 向量化
        query_vector = llm_client.get_embedding(test_case['content'])

        # 向量检索
        search_results = milvus_client.search(
            collection_name=collection_name,
            query_vectors=[query_vector],
            top_k=30,
            output_fields=["content", "metadata"]
        )

        # 方案1: 仅向量检索 + 阈值过滤
        print("\n【方案1：向量检索 + 阈值过滤 (threshold=0.5)】")
        vector_only_results = []
        if search_results and len(search_results) > 0:
            for rank, hit in enumerate(search_results[0][:10], 1):
                similarity = hit.distance
                if similarity >= 0.5:
                    knowledge_tag = hit.entity.get('content')
                    vector_only_results.append(knowledge_tag)
                    print(f"  {rank}. {knowledge_tag} (相似度: {similarity:.3f})")

        if not vector_only_results:
            print("  未找到相似度 >= 0.5 的知识点")

        # 方案2: 向量检索 + LLM重排
        print("\n【方案2：向量检索 + LLM重排】")

        # 准备候选
        candidates = []
        if search_results and len(search_results) > 0:
            for hit in search_results[0]:
                similarity = hit.distance
                if similarity >= 0.4:  # 重排模式下阈值放宽
                    knowledge_tag = hit.entity.get('content')
                    metadata = hit.entity.get('metadata')
                    candidates.append({
                        'tag': knowledge_tag,
                        'similarity': similarity,
                        'module': metadata.get('module', ''),
                        'block': metadata.get('block', '')
                    })

        print(f"  召回候选：{len(candidates)} 个")

        # LLM 重排
        if candidates:
            candidates_text = "\n".join([
                f"{i+1}. {c['tag']} (相似度: {c['similarity']:.3f})"
                for i, c in enumerate(candidates[:15])  # 只展示前15个给LLM
            ])

            prompt = f"""你是一个物理知识点匹配专家。请判断以下候选知识点中，哪些与题目内容真正相关。

## 题目内容
{test_case['content']}

## 候选知识点
{candidates_text}

## 任务
从候选中筛选出真正相关的知识点（必须是题目会考到的）。排除那些只是字面相似但实际不相关的。

## 输出格式
只输出相关知识点的标签，每行一个，不要编号，不要解释。如果没有相关的，输出"无"。
"""

            messages = [
                {
                    "role": "system",
                    "content": "你是一个严格的知识点匹配专家，只选择真正相关的知识点，宁缺毋滥。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]

            try:
                response = llm_client.chat_completion(
                    messages=messages,
                    temperature=0.1,
                    max_tokens=500
                )

                rerank_results = []
                if response.strip() != "无":
                    for line in response.split('\n'):
                        line = line.strip().lstrip('0123456789.、 ')
                        if line and line != "无":
                            rerank_results.append(line)

                print(f"  LLM 重排结果：")
                if rerank_results:
                    for rank, kp in enumerate(rerank_results, 1):
                        print(f"    {rank}. {kp}")
                else:
                    print("    无相关知识点")

            except Exception as e:
                print(f"  LLM 重排失败: {e}")
                rerank_results = []

        # 对比分析
        print(f"\n{'-'*80}")
        print("对比分析：")
        print(f"  方案1 结果数量: {len(vector_only_results)}")
        print(f"  方案2 结果数量: {len(rerank_results) if 'rerank_results' in locals() else 0}")

        # 检查是否包含预期知识点
        if vector_only_results:
            matched_1 = sum(1 for exp in test_case['expected']
                          if any(exp in r for r in vector_only_results))
            print(f"  方案1 匹配预期: {matched_1}/{len(test_case['expected'])}")

        if 'rerank_results' in locals() and rerank_results:
            matched_2 = sum(1 for exp in test_case['expected']
                          if any(exp in r for r in rerank_results))
            print(f"  方案2 匹配预期: {matched_2}/{len(test_case['expected'])}")

    print("\n" + "="*80)
    print("测试完成")
    print("="*80 + "\n")

    print("总结：")
    print("- 方案1（仅向量检索）：速度快，但可能包含不相关的知识点")
    print("- 方案2（向量+重排）：准确度高，能过滤误匹配，但多一次LLM调用")
    print("\n推荐：使用方案2（已默认启用）")


if __name__ == '__main__':
    test_with_and_without_rerank()
