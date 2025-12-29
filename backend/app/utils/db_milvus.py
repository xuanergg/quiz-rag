"""
Milvus向量数据库客户端封装
"""

from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
from typing import List, Dict
from functools import lru_cache
from app.config import get_settings


class MilvusClient:
    """Milvus客户端封装类"""

    _instance = None
    _connected = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        """连接到Milvus"""
        if not self._connected:
            settings = get_settings()
            connections.connect(
                alias="default",
                host=settings.MILVUS_HOST,
                port=settings.MILVUS_PORT,
                user=settings.MILVUS_USERNAME,
                password=settings.MILVUS_PASSWORD,
            )
            self._connected = True
            print(f"已连接到Milvus数据库: {settings.MILVUS_HOST}:{settings.MILVUS_PORT}")

    def create_collection(self, collection_name: str, dim: int = 1024):
        """创建Collection（如果不存在）"""
        self.connect()

        if utility.has_collection(collection_name):
            print(f"Collection '{collection_name}' 已存在")
            return Collection(collection_name)

        # 定义字段
        fields = [
            FieldSchema(name="id", dtype=DataType.VARCHAR, max_length=100, is_primary=True),
            FieldSchema(name="chunk_id", dtype=DataType.VARCHAR, max_length=100),
            FieldSchema(name="vector", dtype=DataType.FLOAT_VECTOR, dim=dim),
            FieldSchema(name="content", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="metadata", dtype=DataType.JSON),
        ]

        schema = CollectionSchema(fields=fields, description=f"Collection for {collection_name}")
        collection = Collection(name=collection_name, schema=schema)

        # 创建索引（使用IVF_FLAT）
        index_params = {
            "metric_type": "COSINE",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 128}
        }
        collection.create_index(field_name="vector", index_params=index_params)

        print(f"已创建Collection '{collection_name}'")
        return collection

    def get_collection(self, collection_name: str) -> Collection:
        """获取Collection"""
        self.connect()
        if not utility.has_collection(collection_name):
            return self.create_collection(collection_name)
        return Collection(collection_name)

    def search(
        self,
        collection_name: str,
        query_vectors: List[List[float]],
        top_k: int = 5,
        output_fields: List[str] = None
    ) -> List[Dict]:
        """向量搜索"""
        collection = self.get_collection(collection_name)
        collection.load()

        search_params = {
            "metric_type": "COSINE",
            "params": {"nprobe": 10}
        }

        if output_fields is None:
            output_fields = ["chunk_id", "content", "metadata"]

        results = collection.search(
            data=query_vectors,
            anns_field="vector",
            param=search_params,
            limit=top_k,
            output_fields=output_fields
        )

        return results

    def insert(self, collection_name: str, data):
        """
        插入数据到向量数据库

        Args:
            collection_name: 集合名称
            data: 可以是字典列表 List[Dict] 或列表的列表 List[List]
                  List[List] 格式: [[field1_values], [field2_values], ...]
                  按照schema中字段的顺序排列
        """
        collection = self.get_collection(collection_name)
        collection.insert(data)
        collection.flush()

    def delete(self, collection_name: str, ids: List[str]):
        """删除数据"""
        collection = self.get_collection(collection_name)
        expr = f"id in {ids}"
        collection.delete(expr)

    def drop_collection(self, collection_name: str):
        """删除Collection"""
        if utility.has_collection(collection_name):
            utility.drop_collection(collection_name)
            print(f"已删除Collection '{collection_name}'")

    def close(self):
        """关闭连接"""
        if self._connected:
            connections.disconnect("default")
            self._connected = False
            print("已关闭Milvus数据库连接")


@lru_cache()
def get_milvus_client() -> MilvusClient:
    """获取Milvus客户端封装实例"""
    return MilvusClient()
