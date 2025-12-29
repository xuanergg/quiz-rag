"""
问答相关Pydantic模型
用于RAG问答系统的请求响应
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class QARequest(BaseModel):
    """问答请求模型"""
    kb_id: str = Field(..., description="知识库ID")
    question: str = Field(..., description="用户问题", min_length=1, max_length=1000)

    class Config:
        json_schema_extra = {
            "example": {
                "kb_id": "kb_123456",
                "question": "请解释一下二次函数的定义"
            }
        }


class QAResponse(BaseModel):
    """问答响应模型"""
    answer: str = Field(..., description="答案")
    chunks_used: List[str] = Field(default_factory=list, description="使用的知识块ID列表")
    created_at: datetime = Field(..., description="问答时间")

    class Config:
        json_schema_extra = {
            "example": {
                "answer": "二次函数的定义：二次函数是指形如 y=f(x)=ax²+bx+c (a≠0) 的函数。其中f'(x)的性质：当y=f(x)在点(x₀, f(x₀))处的导数...",
                "chunks_used": ["chunk_345678", "chunk_345679"],
                "created_at": "2024-01-01T12:00:00"
            }
        }


class QAStreamChunk(BaseModel):
    """流式问答响应知识块模型"""
    text: str = Field(..., description="流式输出的文本知识块")

    class Config:
        json_schema_extra = {
            "example": {
                "text": "二次函数的定义"
            }
        }
