"""
知识块相关Pydantic模型
用于返回知识块列表等API响应
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class ChunkResponse(BaseModel):
    """知识块响应模型"""
    id: str = Field(..., description="知识块ID")
    content: str = Field(..., description="知识块内容")
    question_type: Optional[str] = Field(None, description="题目类型（如：选择题、填空题、简答题等）")
    tags: List[str] = Field(default_factory=list, description="标签列表（如：数学、二次函数、难度等）")
    created_at: datetime = Field(..., description="创建时间")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "chunk_345678",
                "content": "已知函数f(x)=x²+2x+1，求f(x)的最小值",
                "question_type": "简答题",
                "tags": ["数学", "二次函数", "最小值"],
                "created_at": "2024-01-01T12:00:00"
            }
        }


class ChunkList(BaseModel):
    """知识块列表响应模型"""
    items: List[ChunkResponse] = Field(default_factory=list, description="知识块列表")
    total: int = Field(..., description="总数量")

    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": "chunk_345678",
                        "content": "已知函数f(x)=x²+2x+1，求f(x)的最小值",
                        "question_type": "简答题",
                        "tags": ["数学", "二次函数", "最小值"],
                        "created_at": "2024-01-01T12:00:00"
                    }
                ],
                "total": 1
            }
        }
