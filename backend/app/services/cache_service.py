"""
Redis缓存服务
用于缓存向量数据、chunk数据和LLM响应
"""

from typing import Optional, Any, List
from app.utils.db_redis import get_redis_client, RedisClient
from app.config import get_settings


class CacheService:
    """缓存服务"""

    def __init__(self):
        self.redis: RedisClient = get_redis_client()
        self.settings = get_settings()

    # Chunk缓存
    def get_chunk_cache(self, chunk_id: str) -> Optional[dict]:
        """获取chunk缓存"""
        key = f"chunk:{chunk_id}"
        return self.redis.get(key)

    def set_chunk_cache(self, chunk_id: str, chunk_data: dict):
        """设置chunk缓存"""
        key = f"chunk:{chunk_id}"
        self.redis.set(key, chunk_data, ttl=self.settings.CACHE_CHUNK_TTL)

    # 向量缓存
    def get_vector_cache(self, content: str) -> Optional[List[float]]:
        """获取向量缓存（基于内容hash）"""
        content_hash = RedisClient.generate_hash_key(content)
        key = f"vector:{content_hash}"
        return self.redis.get(key)

    def set_vector_cache(self, content: str, vector: List[float]):
        """设置向量缓存"""
        content_hash = RedisClient.generate_hash_key(content)
        key = f"vector:{content_hash}"
        self.redis.set(key, vector, ttl=self.settings.CACHE_VECTOR_TTL)

    # 标签缓存
    def get_tags_cache(self, chunk_id: str) -> Optional[dict]:
        """获取标签缓存"""
        key = f"tags:{chunk_id}"
        return self.redis.get(key)

    def set_tags_cache(self, chunk_id: str, tags: dict):
        """设置标签缓存"""
        key = f"tags:{chunk_id}"
        self.redis.set(key, tags, ttl=self.settings.CACHE_TAGS_TTL)

    # QA缓存
    def get_qa_cache(self, question: str, kb_id: str) -> Optional[str]:
        """获取问答缓存"""
        question_hash = RedisClient.generate_hash_key(f"{kb_id}:{question}")
        key = f"qa:{question_hash}"
        return self.redis.get(key)

    def set_qa_cache(self, question: str, kb_id: str, answer: str):
        """设置问答缓存"""
        question_hash = RedisClient.generate_hash_key(f"{kb_id}:{question}")
        key = f"qa:{question_hash}"
        self.redis.set(key, answer, ttl=self.settings.CACHE_QA_TTL)

    # 通用缓存操作
    def get(self, key: str) -> Optional[Any]:
        """通用获取缓存"""
        return self.redis.get(key)

    def set(self, key: str, value: Any, ttl: int = None):
        """通用设置缓存"""
        self.redis.set(key, value, ttl=ttl)

    def delete(self, key: str):
        """删除缓存"""
        self.redis.delete(key)

    def exists(self, key: str) -> bool:
        """检查缓存是否存在"""
        return self.redis.exists(key)

    def clear_kb_cache(self, kb_id: str):
        """清空指定知识库的所有缓存"""
        # 注意：这里需要遍历（使用Redis的SCAN命令来查找并删除所有相关key）
        # 此处暂时留空
        pass
