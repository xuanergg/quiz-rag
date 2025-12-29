"""
问答路由层
提供基于知识库的问答功能（同步和流式）
"""

from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse
from typing import Dict, AsyncIterator
from datetime import datetime
from bson import ObjectId
import json

from app.schemas.qa import QARequest, QAResponse, QAStreamChunk
from app.utils.db_mongo import get_db
from app.utils.jwt_utils import verify_token
from app.services.rag_engine import RAGEngine
from jose import JWTError

# 创建认证路由
router = APIRouter(
    tags=["问答"]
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


@router.post(
    "/ask",
    response_model=QAResponse,
    summary="同步问答",
    description="提出问题并获得完整答案"
)
async def ask_question(
    request: QARequest,
    current_user: dict = Depends(get_current_user)
) -> QAResponse:
    """
    同步问答接口

    Args:
        request: 问答请求包含知识库ID和问题
        current_user: 通过当前登录用户（从JWT令牌中提取）

    Returns:
        QAResponse: 包含答案和相关文本块ID列表

    Raises:
        HTTPException: 如果知识库不存在

    Example:
        POST /qa/ask
        {
            "kb_id": "kb_123456",
            "question": "什么是人工智能？"
        }

        Response:
        {
            "answer": "人工智能是...",
            "chunks_used": ["chunk_1", "chunk_2"],
            "created_at": "2024-01-01T12:00:00"
        }
    """
    db = get_db()
    kb_collection = db["knowledge_bases"]
    qa_history_collection = db["qa_history"]

    # 检查知识库是否存在
    if not ObjectId.is_valid(request.kb_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的知识库ID格式"
        )

    kb_doc = kb_collection.find_one({"_id": ObjectId(request.kb_id)})
    if not kb_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"知识库 {request.kb_id} 不存在"
        )

    try:
        # 调用RAG引擎生成答案
        rag_engine = RAGEngine()
        result = rag_engine.query(
            kb_id=request.kb_id,
            question=request.question
        )

        # 保存问答历史
        qa_doc = {
            "kb_id": request.kb_id,
            "question": request.question,
            "answer": result["answer"],
            "chunks_used": result.get("chunks_used", []),
            "user_id": current_user.get("user_id"),
            "created_at": datetime.utcnow()
        }
        qa_history_collection.insert_one(qa_doc)

        return QAResponse(
            answer=result["answer"],
            chunks_used=result.get("chunks_used", []),
            created_at=datetime.utcnow()
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"问答失败: {str(e)}"
        )


async def generate_streaming_response(
    kb_id: str,
    question: str,
    user_id: str
) -> AsyncIterator[str]:
    """
    流式响应生成器

    Args:
        kb_id: 知识库ID
        question: 用户问题
        user_id: 用户ID

    Yields:
        SSE格式的文本流式响应
    """
    db = get_db()
    qa_history_collection = db["qa_history"]

    try:
        # 调用RAG引擎流式生成答案
        rag_engine = RAGEngine()

        full_answer = ""
        chunks_used = []

        # 流式生成答案
        async for chunk_data in rag_engine.query_stream(
            kb_id=kb_id,
            question=question
        ):
            # chunk_data 可能包含 text 字段和可选的 chunks_used
            text = chunk_data.get("text", "")
            full_answer += text

            if "chunks_used" in chunk_data:
                chunks_used = chunk_data["chunks_used"]

            # 转换为SSE格式数据
            chunk_response = QAStreamChunk(text=text)
            yield f"data: {chunk_response.model_dump_json()}\n\n"

        # 发送结束标志
        yield "data: [DONE]\n\n"

        # 保存问答历史
        qa_doc = {
            "kb_id": kb_id,
            "question": question,
            "answer": full_answer,
            "chunks_used": chunks_used,
            "user_id": user_id,
            "is_streaming": True,
            "created_at": datetime.utcnow()
        }
        qa_history_collection.insert_one(qa_doc)

    except Exception as e:
        error_message = f"流式问答失败: {str(e)}"
        error_chunk = QAStreamChunk(text=error_message)
        yield f"data: {error_chunk.model_dump_json()}\n\n"
        yield "data: [ERROR]\n\n"


@router.post(
    "/ask-stream",
    summary="流式问答",
    description="提出问题并通过SSE流式接收答案"
)
async def ask_question_stream(
    request: QARequest,
    current_user: dict = Depends(get_current_user)
) -> StreamingResponse:
    """
    流式问答接口

    Args:
        request: 问答请求包含知识库ID和问题
        current_user: 通过当前登录用户（从JWT令牌中提取）

    Returns:
        StreamingResponse: SSE格式的流式响应

    Raises:
        HTTPException: 如果知识库不存在

    Example:
        POST /qa/stream
        {
            "kb_id": "kb_123456",
            "question": "什么是人工智能？"
        }

        Response (SSE stream):
        data: {"text": "人工"}
        data: {"text": "智"}
        data: {"text": "能"}
        data: [DONE]
    """
    db = get_db()
    kb_collection = db["knowledge_bases"]

    # 检查知识库是否存在
    if not ObjectId.is_valid(request.kb_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的知识库ID格式"
        )

    kb_doc = kb_collection.find_one({"_id": ObjectId(request.kb_id)})
    if not kb_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"知识库 {request.kb_id} 不存在"
        )

    # 返回流式响应
    return StreamingResponse(
        generate_streaming_response(
            kb_id=request.kb_id,
            question=request.question,
            user_id=current_user.get("user_id")
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # 禁用nginx缓冲
        }
    )
