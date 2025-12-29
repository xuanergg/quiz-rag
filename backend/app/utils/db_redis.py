"""
Redis缓存客户端封装
"""

import redis
import hashlib
import json
from typing import Any, Optional
from functools import lru_cache
from app.config import get_settings


class RedisClient:
    """Redis客户端封装类"""

    _instance = None
    _client: redis.Redis = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        """连接到Redis"""
        if self._client is None:
            settings = get_settings()
            self._client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                decode_responses=True,
            )
            # 测试连接
            self._client.ping()
            print(f"已连接到Redis数据库: {settings.REDIS_HOST}:{settings.REDIS_PORT}")

    def get_client(self) -> redis.Redis:
        """获取Redis客户端"""
        if self._client is None:
            self.connect()
        return self._client

    def set(self, key: str, value: Any, ttl: int = None):
        """设置缓存"""
        client = self.get_client()
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        if ttl:
            client.setex(key, ttl, value)
        else:
            client.set(key, value)

    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        client = self.get_client()
        value = client.get(key)
        if value:
            try:
                return json.loads(value)
            except:
                return value
        return None

    def delete(self, key: str):
        """删除缓存"""
        client = self.get_client()
        client.delete(key)

    def exists(self, key: str) -> bool:
        """检查key是否存在"""
        client = self.get_client()
        return client.exists(key) > 0

    @staticmethod
    def generate_hash_key(content: str) -> str:
        """生成内容hash key"""
        return hashlib.md5(content.encode()).hexdigest()

    def close(self):
        """关闭连接"""
        if self._client:
            self._client.close()
            self._client = None
            print("已关闭Redis数据库连接")


@lru_cache()
def get_redis_client() -> RedisClient:
    """获取Redis客户端封装实例"""
    return RedisClient()
