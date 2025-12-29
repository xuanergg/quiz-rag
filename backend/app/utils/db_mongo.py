"""
MongoDB数据库客户端封装
"""

from pymongo import MongoClient
from pymongo.database import Database
from functools import lru_cache
from app.config import get_settings


class MongoDBClient:
    """MongoDB客户端封装类"""

    _instance = None
    _client: MongoClient = None
    _db: Database = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        """连接到MongoDB"""
        if self._client is None:
            settings = get_settings()
            self._client = MongoClient(
                host=settings.MONGO_HOST,
                port=settings.MONGO_PORT,
                username=settings.MONGO_USERNAME,
                password=settings.MONGO_PASSWORD,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=10000,
                socketTimeoutMS=None,
                maxPoolSize=10,
                minPoolSize=1,
                maxIdleTimeMS=300000,
                retryWrites=True,
                retryReads=True,
            )
            self._db = self._client[settings.MONGO_DATABASE]
            print(f"已连接到MongoDB数据库: {settings.MONGO_HOST}:{settings.MONGO_PORT}")

    def get_database(self) -> Database:
        """获取数据库实例"""
        if self._db is None:
            self.connect()
        return self._db

    def close(self):
        """关闭连接"""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
            print("已关闭MongoDB数据库连接")

    def reconnect(self):
        """重新连接"""
        self.close()
        self.connect()


@lru_cache()
def get_mongo_client() -> MongoDBClient:
    """获取MongoDB客户端封装实例"""
    return MongoDBClient()


def get_db() -> Database:
    """获取数据库实例（用于依赖注入）"""
    client = get_mongo_client()
    return client.get_database()


def get_fresh_db() -> Database:
    """获取新鲜的数据库连接（用于长时间任务后）"""
    client = get_mongo_client()
    client.reconnect()
    return client.get_database()