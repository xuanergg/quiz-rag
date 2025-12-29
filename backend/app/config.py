"""
应用配置文件
使用pydantic-settings管理配置
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置"""

    # MongoDB配置
    MONGO_HOST: str
    MONGO_PORT: int
    MONGO_USERNAME: str
    MONGO_PASSWORD: str
    MONGO_DATABASE: str

    # Redis配置
    REDIS_HOST: str
    REDIS_PORT: int
    REDIS_PASSWORD: str

    # MinIO配置
    MINIO_ENDPOINT: str
    MINIO_ACCESS_KEY: str
    MINIO_SECRET_KEY: str
    MINIO_BUCKET: str

    # Milvus配置
    MILVUS_HOST: str
    MILVUS_PORT: int
    MILVUS_USERNAME: str
    MILVUS_PASSWORD: str

    # LLM配置
    BIGMODEL_API_KEY: str
    BIGMODEL_BASE_URL: str = "https://open.bigmodel.cn/api/paas/v4"
    LIGHT_MODEL: str  # 轻量级模型（嵌入）
    LARGE_MODEL: str  # 大型模型（问答）
    EMBEDDING_MODEL: str  # 嵌入模型
    RERANK_MODEL: str  # 重排序模型

    # Mistral OCR配置
    MISTRAL_API_KEY: str = ""

    # JWT配置
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int

    # 应用配置
    BACKEND_HOST: str
    BACKEND_PORT: int
    FRONTEND_URL: str

    # 缓存TTL配置
    CACHE_CHUNK_TTL: int = 86400
    CACHE_VECTOR_TTL: int = 86400
    CACHE_TAGS_TTL: int = 86400
    CACHE_QA_TTL: int = 3600

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()