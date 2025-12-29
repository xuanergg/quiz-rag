"""
数据集路由层
提供数据集的CRUD操作接口
"""

from fastapi import APIRouter, HTTPException, status, Depends, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from datetime import datetime
from bson import ObjectId

from app.schemas.dataset import DatasetResponse, DatasetList
from app.utils.db_mongo import get_db
from app.utils.jwt_utils import verify_token
from jose import JWTError

# 创建认证路由
router = APIRouter(
    tags=["数据集"]
)

# JWT认证依赖
security = HTTPBearer()


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    JWT令牌验证依赖函数

    Args:
        credentials: HTTP Bearer令牌

    Returns:
        用户信息字典

    Raises:
        HTTPException: 如果令牌无效或过期
    """
    try:
        token = credentials.credentials
        payload = verify_token(token)
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效或过期的令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.get(
    "/",
    response_model=DatasetList,
    summary="获取数据集列表",
    description="获取所有数据集的列表，可选择按知识库ID过滤"
)
async def list_datasets(
    kb_id: Optional[str] = Query(None, description="知识库ID（可选过滤）"),
    current_user: dict = Depends(get_current_user)
) -> DatasetList:
    """
    获取数据集列表

    Args:
        kb_id: 可选的知识库ID（用于过滤返回该知识库的数据集）
        current_user: 通过当前登录用户（从JWT令牌中提取）

    Returns:
        DatasetList: 数据集列表及总数
    """
    db = get_db()
    dataset_collection = db["datasets"]

    # 构建查询条件
    query = {}
    if kb_id:
        query["kb_id"] = kb_id

    # 获取数据集
    cursor = dataset_collection.find(query)
    items = []

    for doc in cursor:
        items.append(DatasetResponse(
            id=str(doc["_id"]),
            kb_id=doc["kb_id"],
            name=doc["name"],
            file_name=doc["file_name"],
            subject=doc.get("subject"),
            upload_status=doc.get("upload_status", "pending"),
            parsed_status=doc.get("parsed_status", "pending"),
            created_at=doc["created_at"]
        ))

    return DatasetList(
        items=items,
        total=len(items)
    )


@router.get(
    "/{dataset_id}",
    response_model=DatasetResponse,
    summary="获取数据集详情",
    description="根据ID获取数据集的详细信息"
)
async def get_dataset(
    dataset_id: str,
    current_user: dict = Depends(get_current_user)
) -> DatasetResponse:
    """
    获取数据集详情

    Args:
        dataset_id: 数据集ID
        current_user: 通过当前登录用户（从JWT令牌中提取）

    Returns:
        DatasetResponse: 数据集详细信息

    Raises:
        HTTPException: 如果数据集不存在
    """
    db = get_db()
    dataset_collection = db["datasets"]

    # 验证ObjectId格式
    if not ObjectId.is_valid(dataset_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的数据集ID格式"
        )

    # 获取数据集
    dataset_doc = dataset_collection.find_one({"_id": ObjectId(dataset_id)})

    if not dataset_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"数据集 {dataset_id} 不存在"
        )

    return DatasetResponse(
        id=str(dataset_doc["_id"]),
        kb_id=dataset_doc["kb_id"],
        name=dataset_doc["name"],
        file_name=dataset_doc["file_name"],
        subject=dataset_doc.get("subject"),
        upload_status=dataset_doc.get("upload_status", "pending"),
        parsed_status=dataset_doc.get("parsed_status", "pending"),
        created_at=dataset_doc["created_at"]
    )


@router.delete(
    "/{dataset_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="删除数据集",
    description="根据ID删除数据集及其关联的所有数据"
)
async def delete_dataset(
    dataset_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    删除数据集

    Args:
        dataset_id: 数据集ID
        current_user: 通过当前登录用户（从JWT令牌中提取）

    Raises:
        HTTPException: 如果数据集不存在
    """
    db = get_db()
    dataset_collection = db["datasets"]
    chunks_collection = db["chunks"]

    # 验证ObjectId格式
    if not ObjectId.is_valid(dataset_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的数据集ID格式"
        )

    # 检查数据集是否存在
    dataset_doc = dataset_collection.find_one({"_id": ObjectId(dataset_id)})
    if not dataset_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"数据集 {dataset_id} 不存在"
        )

    # 删除其关联的所有文本块
    chunks_collection.delete_many({"dataset_id": dataset_id})

    # 删除数据集
    dataset_collection.delete_one({"_id": ObjectId(dataset_id)})

    # 注意：实际生产环境中还应该删除：
    # 1. Milvus中的向量数据
    # 2. MinIO中的原始文件
    # 3. Redis中的缓存数据
    # 这里只删除了MongoDB中的基础数据
