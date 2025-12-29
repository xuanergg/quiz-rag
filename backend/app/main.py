"""
FastAPI主应用
包含路由注册、中间件配置、数据库初始化等启动逻辑
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.routers import auth, knowledge_base, dataset, upload, qa
from app.utils.db_mongo import get_mongo_client
from app.utils.db_redis import get_redis_client
from app.utils.db_milvus import get_milvus_client
from app.utils.minio_client import get_minio_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    在应用启动和关闭时进行必要的初始化和清理
    """
    # 启动时连接所有数据库
    settings = get_settings()
    print("\n=== 正在启动 Quiz RAG API ===")

    # 连接核心数据库（失败时终止启动）
    try:
        # 连接 MongoDB
        mongo_client = get_mongo_client()
        mongo_client.connect()

        # 连接 Redis
        redis_client = get_redis_client()
        redis_client.connect()

        # 连接 Milvus
        milvus_client = get_milvus_client()
        milvus_client.connect()

        print("=== 核心数据库连接成功 ===")
    except Exception as e:
        print(f"核心数据库连接失败: {e}")
        raise

    # 连接 MinIO（失败时仅警告，不终止启动）
    try:
        minio_client = get_minio_client()
        minio_client.connect()
        print("=== MinIO 存储连接成功 ===\n")
    except Exception as e:
        print(f"⚠️  MinIO 存储连接失败: {e}")
        print("⚠️  文件上传功能将不可用，但其他功能正常\n")

    yield

    # 关闭时断开所有数据库连接
    print("\n=== 正在关闭 Quiz RAG API ===")

    try:
        mongo_client.close()
        redis_client.close()
        milvus_client.close()
        # MinIO客户端不需要显式关闭
        print("=== 所有数据库连接已关闭 ===\n")
    except Exception as e:
        print(f"关闭数据库连接时出错: {e}")


# 创建 FastAPI 应用实例
app = FastAPI(
    title="Quiz RAG API",
    description="基于RAG技术的智能问答系统API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# 配置 CORS 中间件
settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境允许所有来源
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有HTTP方法
    allow_headers=["*"],  # 允许所有请求头
    expose_headers=["*"],  # 暴露所有响应头
)

# 注册路由
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(knowledge_base.router, prefix="/api/v1/knowledge-base", tags=["知识库"])
app.include_router(dataset.router, prefix="/api/v1/dataset", tags=["数据集"])
app.include_router(upload.router, prefix="/api/v1/upload", tags=["文件上传"])
app.include_router(qa.router, prefix="/api/v1/qa", tags=["问答"])


@app.get("/", summary="API根路径", description="返回API的基本信息")
async def root():
    """
    API根路径
    返回API的基本信息和文档链接
    """
    return {
        "name": "Quiz RAG API",
        "version": "1.0.0",
        "description": "基于RAG技术的智能问答系统API",
        "docs": "/docs",
        "redoc": "/redoc",
        "status": "running"
    }


@app.get("/health", summary="健康检查", description="检查API及各项服务的健康状态")
async def health_check():
    """
    健康检查端点
    用于监控工具检测API是否正常运行
    """
    # 检查各个数据库连接
    health_status = {
        "status": "healthy",
        "services": {}
    }

    try:
        # 检查 MongoDB
        mongo_client = get_mongo_client()
        mongo_db = mongo_client.get_database()
        mongo_client._client.server_info()  # 验证连接
        health_status["services"]["mongodb"] = "healthy"
    except Exception as e:
        health_status["services"]["mongodb"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"

    try:
        # 检查 Redis
        redis_client = get_redis_client()
        redis_conn = redis_client.get_client()
        redis_conn.ping()
        health_status["services"]["redis"] = "healthy"
    except Exception as e:
        health_status["services"]["redis"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"

    try:
        # 检查 Milvus
        milvus_client = get_milvus_client()
        # Milvus连接通过_connected属性检查
        if milvus_client._connected:
            health_status["services"]["milvus"] = "healthy"
        else:
            health_status["services"]["milvus"] = "not connected"
            health_status["status"] = "degraded"
    except Exception as e:
        health_status["services"]["milvus"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"

    try:
        # 检查 MinIO
        minio_client = get_minio_client()
        minio_conn = minio_client.get_client()
        # 通过bucket是否存在验证连接
        settings = get_settings()
        minio_conn.bucket_exists(settings.MINIO_BUCKET)
        health_status["services"]["minio"] = "healthy"
    except Exception as e:
        health_status["services"]["minio"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"

    return health_status
