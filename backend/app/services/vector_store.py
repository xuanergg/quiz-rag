"""
向量存储服务
负责Milvus向量数据库操作和Redis缓存向量
"""

from typing import List, Dict, Optional
import hashlib
from app.utils.db_milvus import get_milvus_client, MilvusClient
from app.utils.llm_client import get_llm_client
from app.services.cache_service import CacheService
from app.config import get_settings


class VectorStoreService:
    """向量存储服务类"""

    def __init__(self):
        self.milvus_client: MilvusClient = get_milvus_client()
        self.llm_client = get_llm_client()
        self.cache_service = CacheService()
        self.settings = get_settings()
        # 连接Milvus数据库
        self.milvus_client.connect()

    def embed_text(self, text: str) -> List[float]:
        """
        将文本转换为向量嵌入

        Args:
            text: 待转换的文本

        Returns:
            向量列表
        """
        # 先检查缓存中是否有
        cached_vector = self.cache_service.get_vector_cache(text)
        if cached_vector is not None:
            print(f"从缓存获取向量: {text[:50]}...")
            return cached_vector

        # 缓存未命中，调用LLM获取向量
        try:
            vector = self.llm_client.get_embedding(text)

            # 缓存向量
            self.cache_service.set_vector_cache(text, vector)

            return vector
        except Exception as e:
            print(f"向量化失败: {e}")
            raise

    def store_vectors(self, kb_id: str, chunks: List[dict]) -> None:
        """
        批量存储向量到Milvus

        Args:
            kb_id: 知识库ID
            chunks: chunk数据列表，每个chunk包含：
                {
                    "chunk_id": str,      # 已经是完整的唯一ID
                    "content": str,
                    "metadata": dict      # 包含tags等其他信息
                }
        """
        if not chunks:
            print("没有需要存储的chunk")
            return

        # 使用kb_id作为collection名称
        collection_name = f"kb_{kb_id}"

        # 准备数据
        vectors_to_insert = []

        for chunk in chunks:
            chunk_id = chunk.get("chunk_id")
            content = chunk.get("content", "")
            metadata = chunk.get("metadata", {})

            if not content:
                print(f"chunk {chunk_id} 内容为空，跳过")
                continue

            try:
                # 向量嵌入
                vector = self.embed_text(content)

                # 准备插入数据
                # 注意：chunk_id 已经是完整的唯一ID（由调用方生成）
                vectors_to_insert.append({
                    "id": chunk_id,          # 直接使用传入的chunk_id作为主键
                    "chunk_id": chunk_id,    # 同时存储在chunk_id字段便于查询
                    "vector": vector,
                    "content": content[:65535],  # 限制长度
                    "metadata": metadata
                })

            except Exception as e:
                print(f"chunk {chunk_id} 向量化失败: {e}")
                continue

        # 批量插入到Milvus
        if vectors_to_insert:
            try:
                # 字典列表转换为列表的列表（按照schema字段顺序）
                data = [
                    [item["id"] for item in vectors_to_insert],
                    [item["chunk_id"] for item in vectors_to_insert],
                    [item["vector"] for item in vectors_to_insert],
                    [item["content"] for item in vectors_to_insert],
                    [item["metadata"] for item in vectors_to_insert]
                ]

                self.milvus_client.insert(collection_name, data)
                print(f"成功存储 {len(vectors_to_insert)} 个向量到 {collection_name}")
            except Exception as e:
                print(f"批量插入向量失败: {e}")
                raise
        else:
            print("没有有效的需要存储的向量")

    def search_similar(
        self,
        kb_id: str,
        query: str,
        top_k: int = 5,
        filter_metadata: Optional[Dict] = None
    ) -> List[dict]:
        """
        检索相似内容

        Args:
            kb_id: 知识库ID
            query: 查询文本
            top_k: 返回最相似的K个结果
            filter_metadata: 过滤条件（元数据匹配）

        Returns:
            相似chunk列表，每个包含：
            {
                "chunk_id": str,
                "content": str,
                "metadata": dict,
                "score": float  # 相似度分数
            }
        """
        # 使用kb_id作为collection名称
        collection_name = f"kb_{kb_id}"

        try:
            # 向量化查询
            query_vector = self.embed_text(query)

            # 执行向量检索
            results = self.milvus_client.search(
                collection_name=collection_name,
                query_vectors=[query_vector],
                top_k=top_k,
                output_fields=["chunk_id", "content", "metadata"]
            )

            # 处理检索结果
            similar_chunks = []

            if results and len(results) > 0:
                for hit in results[0]:  # results[0]因为只有一个查询向量
                    chunk_data = {
                        "chunk_id": hit.entity.get("chunk_id"),
                        "content": hit.entity.get("content"),
                        "metadata": hit.entity.get("metadata", {}),
                        "score": hit.score  # 相似度分数
                    }

                    # 如果有过滤条件（元数据匹配），则过滤
                    if filter_metadata:
                        metadata = chunk_data.get("metadata", {})
                        # 检查是否满足所有过滤条件
                        match = True
                        for key, value in filter_metadata.items():
                            if metadata.get(key) != value:
                                match = False
                                break

                        if match:
                            similar_chunks.append(chunk_data)
                    else:
                        similar_chunks.append(chunk_data)

            return similar_chunks

        except Exception as e:
            print(f"向量检索失败: {e}")
            return []

    def delete_kb_vectors(self, kb_id: str) -> None:
        """
        删除知识库的所有向量

        Args:
            kb_id: 知识库ID
        """
        collection_name = f"kb_{kb_id}"

        try:
            # 直接删除整个collection
            self.milvus_client.drop_collection(collection_name)
            print(f"已删除知识库 {kb_id} 的所有向量")
        except Exception as e:
            print(f"删除知识库向量失败: {e}")
            raise

    def delete_chunks(self, kb_id: str, chunk_ids: List[str]) -> None:
        """
        删除指定的chunks

        Args:
            kb_id: 知识库ID
            chunk_ids: 要删除的chunk ID列表（完整的ID）
        """
        if not chunk_ids:
            return

        collection_name = f"kb_{kb_id}"

        try:
            # 直接使用传入的chunk_ids（已经是完整ID）
            self.milvus_client.delete(collection_name, chunk_ids)
            print(f"已删除 {len(chunk_ids)} 个向量")
        except Exception as e:
            print(f"删除向量失败: {e}")
            raise

    def get_collection_stats(self, kb_id: str) -> Dict:
        """
        获取collection统计信息

        Args:
            kb_id: 知识库ID

        Returns:
            统计信息字典
        """
        collection_name = f"kb_{kb_id}"

        try:
            collection = self.milvus_client.get_collection(collection_name)
            collection.load()

            stats = {
                "collection_name": collection_name,
                "num_entities": collection.num_entities,
                "loaded": True
            }

            return stats
        except Exception as e:
            print(f"获取collection统计信息失败: {e}")
            return {
                "collection_name": collection_name,
                "num_entities": 0,
                "loaded": False,
                "error": str(e)
            }


# 单例模式
_vector_store_service_instance = None


def get_vector_store_service() -> VectorStoreService:
    """获取向量存储服务单例"""
    global _vector_store_service_instance
    if _vector_store_service_instance is None:
        _vector_store_service_instance = VectorStoreService()
    return _vector_store_service_instance
