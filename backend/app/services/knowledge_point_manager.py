"""Knowledge Point Management - Handles querying and ranking knowledge points"""

import logging
import re
from typing import Dict, List

from pymilvus import utility

from app.utils.llm_client import get_llm_client
from app.utils.db_milvus import get_milvus_client
from app.config import get_settings

logger = logging.getLogger(__name__)


class KnowledgePointManager:
    """Handles knowledge point querying and management for quiz parsing"""

    def __init__(self, quiz_parser_service):
        self.quiz_parser_service = quiz_parser_service
        self.llm_client = get_llm_client()
        self.milvus_client = get_milvus_client()
        self.settings = get_settings()
        self.knowledge_points_collection = "knowledge_points"

    def query_knowledge_points_for_question(
        self,
        question_stem: str,
        subject: str,
        use_rerank: bool = True
    ) -> List[str]:
        """为单道题目查询相关知识点"""
        try:
            content_sample = question_stem[:300]
            query_vector = self.llm_client.get_embedding(content_sample)

            if not utility.has_collection(self.knowledge_points_collection):
                logger.warning(f"Milvus知识点集合不存在，使用LLM生成知识点")
                return self._generate_knowledge_point_by_llm(question_stem, subject, candidates=[])

            top_k = 10 if use_rerank else 5
            search_results = self.milvus_client.search(
                collection_name=self.knowledge_points_collection,
                query_vectors=[query_vector],
                top_k=top_k,
                output_fields=["content", "metadata"]
            )

            candidates = []
            similarity_threshold = 0.4 if use_rerank else 0.5

            if search_results and len(search_results) > 0:
                for hit in search_results[0]:
                    similarity = hit.distance
                    if similarity >= similarity_threshold:
                        knowledge_tag = hit.entity.get('content')
                        metadata = hit.entity.get('metadata')
                        candidates.append({
                            'tag': knowledge_tag,
                            'similarity': similarity,
                            'module': metadata.get('module', ''),
                            'block': metadata.get('block', '')
                        })

            if use_rerank and candidates:
                reranked = self._rerank_knowledge_points(content_sample, candidates)
                if reranked:
                    return reranked
                # Rerank后无结果，使用LLM生成
                return self._generate_knowledge_point_by_llm(question_stem, subject, candidates)
            elif candidates:
                return [c['tag'] for c in candidates]
            else:
                # Milvus无匹配结果，使用LLM生成
                return self._generate_knowledge_point_by_llm(question_stem, subject, candidates=[])

        except Exception as e:
            logger.error(f"单题知识点检索失败: {e}，使用LLM生成")
            return self._generate_knowledge_point_by_llm(question_stem, subject, candidates=[])

    def _generate_knowledge_point_by_llm(
        self,
        question_stem: str,
        subject: str,
        candidates: List[Dict]
    ) -> List[str]:
        """使用LLM生成知识点（当Milvus无结果时的降级方案）"""
        try:
            # 构建候选知识点参考
            if candidates:
                candidates_text = "\n".join([
                    f"- {c['tag']} (相似度: {c.get('similarity', 0):.2f})"
                    for c in candidates[:5]
                ])
                context_prompt = f"""
参考以下相似知识点（虽然相似度不够高）：
{candidates_text}

请根据题目内容选择最接近的一个，或者生成一个新的知识点。
"""
            else:
                context_prompt = "\n请根据题目内容直接生成一个合适的知识点。"

            prompt = f"""你是{subject}学科的专家。请为以下题目确定一个知识点。

题目内容：
{question_stem}
{context_prompt}

要求：
1. 知识点应该简洁明确，通常是2-8个字
2. 知识点应该是{subject}学科的标准知识点名称
3. 只输出知识点名称，不要其他内容

知识点："""

            messages = [
                {"role": "system", "content": f"你是{subject}学科的教学专家，熟悉所有知识点。"},
                {"role": "user", "content": prompt}
            ]

            response = self.llm_client.chat_completion(
                messages=messages,
                model=self.settings.LIGHT_MODEL,
                temperature=0.3,
                max_tokens=50
            )

            kp = response.strip()
            # 清理可能的格式
            kp = re.sub(r'^知识点[：:]\s*', '', kp)
            kp = re.sub(r'[""「」『』\[\]（）()]', '', kp).strip()

            if kp:
                logger.info(f"    LLM生成知识点: {kp}")
                return [kp]
            else:
                return []

        except Exception as e:
            logger.error(f"LLM生成知识点失败: {e}")
            return []

    def _rerank_knowledge_points(self, content_sample: str, candidates: List[Dict]) -> List[str]:
        """使用 Reranker 模型重排候选知识点"""
        documents = []
        for c in candidates:
            doc_text = f"{c['tag']}"
            if c.get('module'):
                doc_text += f" ({c['module']})"
            documents.append(doc_text)

        query_text = content_sample[:500]

        rerank_results = self.llm_client.rerank(
            query=query_text,
            documents=documents,
            top_k=15
        )

        knowledge_points = []
        relevance_threshold = 0.3

        for result in rerank_results:
            relevance_score = result.get('relevance_score', 0)
            if relevance_score >= relevance_threshold:
                original_index = result.get('index', 0)
                if 0 <= original_index < len(candidates):
                    knowledge_points.append(candidates[original_index]['tag'])

        if not knowledge_points and rerank_results:
            top_score = rerank_results[0].get('relevance_score', 0)
            if top_score >= 0.1:
                original_index = rerank_results[0].get('index', 0)
                if 0 <= original_index < len(candidates):
                    knowledge_points.append(candidates[original_index]['tag'])

        return knowledge_points
