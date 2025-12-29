"""
知识库相关Pydantic模型
用于知识库创建、列表等API的请求响应
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class KBCreate(BaseModel):
    """创建知识库请求模型"""
    name: str = Field(..., description="知识库名称", min_length=1, max_length=100)
    description: Optional[str] = Field(None, description="知识库描述", max_length=500)

    class Config:
        json_schema_extra = {
            "example": {
                "name": "高中数学题库",
                "description": "包含高中数学各种试题和解析"
            }
        }


class KBResponse(BaseModel):
    """知识库响应模型"""
    id: str = Field(..., description="知识库ID")
    name: str = Field(..., description="知识库名称")
    description: Optional[str] = Field(None, description="知识库描述")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "kb_123456",
                "name": "高中数学题库",
                "description": "包含高中数学各种试题和解析",
                "created_at": "2024-01-01T12:00:00",
                "updated_at": "2024-01-01T12:00:00"
            }
        }


class KBList(BaseModel):
    """知识库列表响应模型"""
    items: List[KBResponse] = Field(default_factory=list, description="知识库列表")
    total: int = Field(..., description="总数量")

    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": "kb_123456",
                        "name": "高中数学题库",
                        "description": "包含高中数学各种试题和解析",
                        "created_at": "2024-01-01T12:00:00",
                        "updated_at": "2024-01-01T12:00:00"
                    }
                ],
                "total": 1
            }
        }
