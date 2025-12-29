"""
知识库路由层
提供知识库的CRUD操作接口
"""

from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import List
from datetime import datetime
from bson import ObjectId

from app.schemas.knowledge_base import KBCreate, KBResponse, KBList
from app.utils.db_mongo import get_db
from app.utils.jwt_utils import verify_token
from jose import JWTError

# 创建认证路由
router = APIRouter(
    tags=["知识库"]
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
    response_model=KBList,
    summary="获取知识库列表",
    description="获取所有知识库的列表"
)
async def list_knowledge_bases(
    current_user: dict = Depends(get_current_user)
) -> KBList:
    """
    获取知识库列表

    Args:
        current_user: 通过当前登录用户（从JWT令牌中提取）

    Returns:
        KBList: 知识库列表及总数
    """
    db = get_db()
    kb_collection = db["knowledge_bases"]

    # 获取所有知识库
    cursor = kb_collection.find({})
    items = []

    for doc in cursor:
        items.append(KBResponse(
            id=str(doc["_id"]),
            name=doc["name"],
            description=doc.get("description"),
            created_at=doc["created_at"],
            updated_at=doc["updated_at"]
        ))

    return KBList(
        items=items,
        total=len(items)
    )


@router.post(
    "/",
    response_model=KBResponse,
    status_code=status.HTTP_201_CREATED,
    summary="创建知识库",
    description="创建一个新的知识库"
)
async def create_knowledge_base(
    kb_data: KBCreate,
    current_user: dict = Depends(get_current_user)
) -> KBResponse:
    """
    创建知识库

    Args:
        kb_data: 知识库创建请求数据
        current_user: 通过当前登录用户（从JWT令牌中提取）

    Returns:
        KBResponse: 创建的知识库信息
    """
    db = get_db()
    kb_collection = db["knowledge_bases"]

    # 检查知识库名称是否已存在
    existing = kb_collection.find_one({"name": kb_data.name})
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"知识库名称 '{kb_data.name}' 已存在"
        )

    # 创建知识库文档
    now = datetime.utcnow()
    kb_doc = {
        "name": kb_data.name,
        "description": kb_data.description,
        "created_at": now,
        "updated_at": now,
        "created_by": current_user.get("user_id")
    }

    # 插入到数据库
    result = kb_collection.insert_one(kb_doc)

    return KBResponse(
        id=str(result.inserted_id),
        name=kb_doc["name"],
        description=kb_doc["description"],
        created_at=kb_doc["created_at"],
        updated_at=kb_doc["updated_at"]
    )


@router.get(
    "/{kb_id}",
    response_model=KBResponse,
    summary="获取知识库详情",
    description="根据ID获取知识库的详细信息"
)
async def get_knowledge_base(
    kb_id: str,
    current_user: dict = Depends(get_current_user)
) -> KBResponse:
    """
    获取知识库详情

    Args:
        kb_id: 知识库ID
        current_user: 通过当前登录用户（从JWT令牌中提取）

    Returns:
        KBResponse: 知识库详细信息

    Raises:
        HTTPException: 如果知识库不存在
    """
    db = get_db()
    kb_collection = db["knowledge_bases"]

    # 验证ObjectId格式
    if not ObjectId.is_valid(kb_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的知识库ID格式"
        )

    # 查询知识库
    kb_doc = kb_collection.find_one({"_id": ObjectId(kb_id)})

    if not kb_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"知识库 {kb_id} 不存在"
        )

    return KBResponse(
        id=str(kb_doc["_id"]),
        name=kb_doc["name"],
        description=kb_doc.get("description"),
        created_at=kb_doc["created_at"],
        updated_at=kb_doc["updated_at"]
    )


@router.delete(
    "/{kb_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="删除知识库",
    description="根据ID删除知识库及其关联的所有数据"
)
async def delete_knowledge_base(
    kb_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    删除知识库

    Args:
        kb_id: 知识库ID
        current_user: 通过当前登录用户（从JWT令牌中提取）

    Raises:
        HTTPException: 如果知识库不存在
    """
    db = get_db()
    kb_collection = db["knowledge_bases"]
    dataset_collection = db["datasets"]

    # 验证ObjectId格式
    if not ObjectId.is_valid(kb_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的知识库ID格式"
        )

    # 检查知识库是否存在
    kb_doc = kb_collection.find_one({"_id": ObjectId(kb_id)})
    if not kb_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"知识库 {kb_id} 不存在"
        )

    # 删除其关联的所有数据
    dataset_collection.delete_many({"kb_id": kb_id})

    # 删除知识库
    kb_collection.delete_one({"_id": ObjectId(kb_id)})

    # 注意：实际生产环境中还应该删除Milvus中的向量数据、MinIO中的文件等
    # 这里只删除了MongoDB中的基础数据
