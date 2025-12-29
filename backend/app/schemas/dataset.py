"""
数据集相关Pydantic模型
用于数据集创建、列表等API的请求响应
"""
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class DatasetCreate(BaseModel):
    """创建数据集请求模型"""
    kb_id: str = Field(..., description="所属知识库ID")
    name: str = Field(..., description="数据集名称", min_length=1, max_length=100)
    file: str = Field(..., description="文件上传后的路径")

    class Config:
        json_schema_extra = {
            "example": {
                "kb_id": "kb_123456",
                "name": "2024年数学试卷",
                "file": "uploads/math_exam_2024.pdf"
            }
        }


class DatasetResponse(BaseModel):
    """数据集响应模型"""
    id: str = Field(..., description="数据集ID")
    kb_id: str = Field(..., description="所属知识库ID")
    name: str = Field(..., description="数据集名称")
    file_name: str = Field(..., description="文件名")
    subject: Optional[str] = Field(None, description="学科分类（如：数学、化学等）")
    upload_status: str = Field(..., description="上传状态（pending/uploading/completed/failed）")
    parsed_status: str = Field(..., description="文档解析状态（pending/parsing/completed/failed）")
    created_at: datetime = Field(..., description="创建时间")

    class Config:
        json_schema_extra = {
            "example": {
                "id": "ds_789012",
                "kb_id": "kb_123456",
                "name": "2024年数学试卷",
                "file_name": "math_exam_2024.pdf",
                "subject": "数学",
                "upload_status": "completed",
                "parsed_status": "completed",
                "created_at": "2024-01-01T12:00:00"
            }
        }


class DatasetList(BaseModel):
    """数据集列表响应模型"""
    items: List[DatasetResponse] = Field(default_factory=list, description="数据集列表")
    total: int = Field(..., description="总数量")

    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": "ds_789012",
                        "kb_id": "kb_123456",
                        "name": "2024年数学试卷",
                        "file_name": "math_exam_2024.pdf",
                        "subject": "数学",
                        "upload_status": "completed",
                        "parsed_status": "completed",
                        "created_at": "2024-01-01T12:00:00"
                    }
                ],
                "total": 1
            }
        }
