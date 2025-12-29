"""
RAG引擎核心服务
负责问答流程、向量检索和对话管理
"""

from typing import List, Dict, AsyncGenerator, Optional
from datetime import datetime
from langchain_openai import ChatOpenAI
from app.utils.llm_client import get_llm_client
from app.services.vector_store import VectorStoreService
from app.services.cache_service import CacheService
from app.utils.db_mongo import get_db
from app.config import get_settings


class RAGEngine:
    """RAG引擎类"""

    def __init__(self):
        self.llm_client = get_llm_client()
        self.vector_store = VectorStoreService()
        self.cache_service = CacheService()
        self.settings = get_settings()
        self.db = get_db()

        # 初始化LangChain ChatOpenAI实例
        self.chat_model = ChatOpenAI(
            api_key=self.settings.SILICONFLOW_API_KEY,
            base_url=self.settings.SILICONFLOW_BASE_URL,
            model=self.settings.LIGHT_MODEL,
            temperature=0.7
        )

    async def answer_question(self, question: str, kb_id: str) -> str:
        """
        同步回答问题

        Args:
            question: 用户问题
            kb_id: 知识库ID

        Returns:
            答案字符串
        """
        # 1. 检查缓存
        cached_answer = self.cache_service.get_qa_cache(question, kb_id)
        if cached_answer:
            print(f"从缓存返回答案: {question[:50]}...")
            # 保存对话记录到缓存
            await self._save_conversation(
                kb_id=kb_id,
                question=question,
                answer=cached_answer,
                context_chunks=[],
                from_cache=True
            )
            return cached_answer

        # 2. 获取问题向量
        try:
            question_embedding = self.llm_client.get_embedding(question)
        except Exception as e:
            print(f"向量化失败: {e}")
            raise Exception(f"向量化失败: {str(e)}")

        # 3. 从Milvus检索相关chunks
        try:
            similar_chunks = self.vector_store.search_similar(
                kb_id=kb_id,
                query=question,
                top_k=10  # 增加检索数量，提高找到相关题目的概率
            )

            if not similar_chunks:
                no_context_answer = "抱歉，我在知识库中没有找到相关内容。请尝试重新表述您的问题，或者补充更多知识库内容。"
                # 保存对话记录
                await self._save_conversation(
                    kb_id=kb_id,
                    question=question,
                    answer=no_context_answer,
                    context_chunks=[],
                    from_cache=False
                )
                return no_context_answer

        except Exception as e:
            print(f"检索失败: {e}")
            raise Exception(f"检索相关内容失败: {str(e)}")

        # 4. 构建提示词
        prompt = self._build_prompt(question, similar_chunks)

        # 5. 调用LLM生成答案
        try:
            messages = [
                {"role": "system", "content": "你是一个专业的试题问答助手。你的任务是帮助用户理解和回答试题。当用户询问题目时，你必须完整引用原题内容，包括所有图片（![图片](URL)格式）和LaTeX公式（$...$格式）。不要修改、省略或用文字描述代替图片和公式。"},
                {"role": "user", "content": prompt}
            ]

            answer = self.llm_client.chat_completion(
                messages=messages,
                temperature=0.7,
                max_tokens=2000
            )

        except Exception as e:
            print(f"LLM生成答案失败: {e}")
            raise Exception(f"生成答案失败: {str(e)}")

        # 6. 缓存答案
        try:
            self.cache_service.set_qa_cache(question, kb_id, answer)
        except Exception as e:
            print(f"缓存答案失败（非致命错误）: {e}")

        # 7. 保存对话记录到MongoDB
        await self._save_conversation(
            kb_id=kb_id,
            question=question,
            answer=answer,
            context_chunks=similar_chunks,
            from_cache=False
        )

        return answer

    async def stream_answer(
        self,
        question: str,
        kb_id: str
    ) -> AsyncGenerator[str, None]:
        """
        流式回答问题

        Args:
            question: 用户问题
            kb_id: 知识库ID

        Yields:
            答案的文本片段
        """
        # 1. 检查缓存
        cached_answer = self.cache_service.get_qa_cache(question, kb_id)
        if cached_answer:
            print(f"从缓存返回答案（流式）: {question[:50]}...")
            # 流式返回缓存的答案，模拟流式效果
            # 将答案分割成小块，每次返回20个字符
            chunk_size = 20
            for i in range(0, len(cached_answer), chunk_size):
                chunk = cached_answer[i:i + chunk_size]
                yield chunk

            # 保存对话记录
            await self._save_conversation(
                kb_id=kb_id,
                question=question,
                answer=cached_answer,
                context_chunks=[],
                from_cache=True
            )
            return

        # 2. 获取问题向量
        try:
            question_embedding = self.llm_client.get_embedding(question)
        except Exception as e:
            error_msg = f"向量化失败: {str(e)}"
            print(f"向量化失败: {e}")
            yield error_msg
            return

        # 3. 从Milvus检索相关chunks
        try:
            similar_chunks = self.vector_store.search_similar(
                kb_id=kb_id,
                query=question,
                top_k=10  # 增加检索数量，提高找到相关题目的概率
            )

            if not similar_chunks:
                no_context_answer = "抱歉，我在知识库中没有找到相关内容。请尝试重新表述您的问题，或者补充更多知识库内容。"
                yield no_context_answer

                # 保存对话记录
                await self._save_conversation(
                    kb_id=kb_id,
                    question=question,
                    answer=no_context_answer,
                    context_chunks=[],
                    from_cache=False
                )
                return

        except Exception as e:
            error_msg = f"检索相关内容失败: {str(e)}"
            print(f"检索失败: {e}")
            yield error_msg
            return

        # 4. 构建提示词
        prompt = self._build_prompt(question, similar_chunks)

        # 5. 调用LLM流式生成答案
        try:
            messages = [
                {"role": "system", "content": "你是一个专业的试题问答助手。你的任务是帮助用户理解和回答试题。当用户询问题目时，你必须完整引用原题内容，包括所有图片（![图片](URL)格式）和LaTeX公式（$...$格式）。不要修改、省略或用文字描述代替图片和公式。"},
                {"role": "user", "content": prompt}
            ]

            # 收集完整答案用于缓存
            full_answer = ""

            # 流式生成
            for chunk in self.llm_client.stream_completion(
                messages=messages,
                temperature=0.7,
                max_tokens=2000
            ):
                full_answer += chunk
                yield chunk

        except Exception as e:
            error_msg = f"生成答案失败: {str(e)}"
            print(f"LLM流式失败: {e}")
            yield error_msg
            return

        # 6. 缓存完整答案
        try:
            self.cache_service.set_qa_cache(question, kb_id, full_answer)
        except Exception as e:
            print(f"缓存答案失败（非致命错误）: {e}")

        # 7. 保存对话记录到MongoDB
        await self._save_conversation(
            kb_id=kb_id,
            question=question,
            answer=full_answer,
            context_chunks=similar_chunks,
            from_cache=False
        )

    def _build_prompt(self, question: str, context_chunks: List[dict]) -> str:
        """
        构建提示词模板

        Args:
            question: 用户问题
            context_chunks: 相关知识chunk列表

        Returns:
            组装好的提示词
        """
        # 组装context文本
        context_texts = []
        for i, chunk in enumerate(context_chunks, 1):
            content = chunk.get("content", "")
            score = chunk.get("score", 0)
            metadata = chunk.get("metadata", {})
            question_number = metadata.get("question_number", "")
            question_type = metadata.get("question_type", "")

            # 添加序号、题号、题型和相似度分数
            header = f"[相关内容 {i}]"
            if question_number:
                header += f" [题号: {question_number}]"
            if question_type:
                header += f" [题型: {question_type}]"
            header += f" (相似度: {score:.3f})"

            context_texts.append(f"{header}\n{content}")

        # 合并所有上下文
        context = "\n\n".join(context_texts)

        # 构建提示词
        prompt = f"""你是一个专业的试题问答助手。请基于提供的试题内容准确回答用户问题。

以下是相关的试题内容，请仔细阅读：

{context}

用户问题：
{question}

回答要求：
1. **必须完整引用原题内容**：如果用户询问某道题，请完整引用题目原文，包括题干、选项、图片和公式
2. **保留所有Markdown格式**：特别是图片 `![图片](URL)` 和LaTeX公式 `$...$` 或 `$$...$$`
3. **保持原有格式**：不要修改或省略任何内容，包括换行、缩进等
4. **如果有图片**：必须保留完整的图片Markdown语法，不要用文字描述代替
5. **如果有公式**：必须保留完整的LaTeX公式，不要转换为文字
6. **准确回答问题**：在引用原题后，可以补充必要的说明或答案
7. **如果找不到相关题目**：诚实说明在提供的内容中没有找到对应题目

请开始回答："""

        return prompt

    async def _save_conversation(
        self,
        kb_id: str,
        question: str,
        answer: str,
        context_chunks: List[dict],
        from_cache: bool = False
    ):
        """
        保存对话记录到MongoDB

        Args:
            kb_id: 知识库ID
            question: 问题
            answer: 答案
            context_chunks: 使用的相关chunks
            from_cache: 是否来自缓存
        """
        try:
            # 准备对话数据
            conversation_data = {
                "kb_id": kb_id,
                "question": question,
                "answer": answer,
                "from_cache": from_cache,
                "context_chunks": [
                    {
                        "chunk_id": chunk.get("chunk_id"),
                        "content": chunk.get("content", "")[:500],  # 只保存前500字符
                        "score": chunk.get("score", 0),
                        "metadata": chunk.get("metadata", {})
                    }
                    for chunk in context_chunks
                ],
                "timestamp": datetime.utcnow(),
                "created_at": datetime.utcnow()
            }

            # 插入到conversations集合
            collection = self.db["conversations"]
            result = collection.insert_one(conversation_data)

            print(f"对话记录已保存: {result.inserted_id}")

        except Exception as e:
            print(f"保存对话记录失败（非致命错误）: {e}")
            # 不抛出异常，避免影响主流程

    async def get_conversation_history(
        self,
        kb_id: str,
        limit: int = 10,
        skip: int = 0
    ) -> List[Dict]:
        """
        获取对话历史

        Args:
            kb_id: 知识库ID
            limit: 返回数量限制
            skip: 跳过数量

        Returns:
            对话记录列表
        """
        try:
            collection = self.db["conversations"]

            # 查询指定知识库的对话记录，按时间倒序
            cursor = collection.find(
                {"kb_id": kb_id}
            ).sort("timestamp", -1).skip(skip).limit(limit)

            # 转换为列表
            conversations = []
            for doc in cursor:
                # 转换ObjectId为字符串
                doc["_id"] = str(doc["_id"])
                # 转换datetime为ISO格式字符串
                if "timestamp" in doc:
                    doc["timestamp"] = doc["timestamp"].isoformat()
                if "created_at" in doc:
                    doc["created_at"] = doc["created_at"].isoformat()

                conversations.append(doc)

            return conversations

        except Exception as e:
            print(f"获取对话历史失败: {e}")
            return []

    async def clear_conversation_history(self, kb_id: str) -> int:
        """
        清空指定知识库的对话历史

        Args:
            kb_id: 知识库ID

        Returns:
            已删除的历史数量
        """
        try:
            collection = self.db["conversations"]
            result = collection.delete_many({"kb_id": kb_id})
            deleted_count = result.deleted_count

            print(f"已删除 {deleted_count} 条对话记录")
            return deleted_count

        except Exception as e:
            print(f"清空对话历史失败: {e}")
            raise

    def query(self, kb_id: str, question: str) -> Dict:
        """
        同步问答（兼容接口）

        Args:
            kb_id: 知识库ID
            question: 用户问题

        Returns:
            包含answer和chunks_used的字典
        """
        import asyncio

        # 创建或获取事件循环
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

        # 调用异步方法
        answer = loop.run_until_complete(self.answer_question(question, kb_id))

        return {
            "answer": answer,
            "chunks_used": []  # 可以扩展返回实际使用的chunk IDs
        }

    async def query_stream(self, kb_id: str, question: str) -> AsyncGenerator[Dict, None]:
        """
        流式问答（兼容接口）

        Args:
            kb_id: 知识库ID
            question: 用户问题

        Yields:
            包含text字段的字典
        """
        async for chunk in self.stream_answer(question, kb_id):
            yield {"text": chunk}


# 全局单例
_rag_engine_instance = None


def get_rag_engine() -> RAGEngine:
    """获取RAG引擎单例"""
    global _rag_engine_instance
    if _rag_engine_instance is None:
        _rag_engine_instance = RAGEngine()
    return _rag_engine_instance
