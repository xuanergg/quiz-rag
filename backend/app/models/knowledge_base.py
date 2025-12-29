"""
知识库数据模型
用于MongoDB存储知识库信息
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from bson import ObjectId


class KnowledgeBase(BaseModel):
    """
    知识库模型

    存储知识库的名称、描述、创建者等基本信息
    """

    id: Optional[str] = Field(None, alias="_id", description="知识库ID")
    name: str = Field(..., description="知识库名称")
    description: Optional[str] = Field(None, description="知识库描述")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")
    user_id: str = Field(..., description="所属用户ID")

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {
            ObjectId: str,
            datetime: lambda v: v.isoformat()
        }

    def to_dict(self) -> dict:
        """
        转换成字典格式用于MongoDB存储

        Returns:
            dict: 包含所有字段的字典
        """
        data = {
            "name": self.name,
            "description": self.description,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "user_id": self.user_id
        }

        # 如果存在ID则包含ID
        if self.id:
            data["_id"] = ObjectId(self.id) if isinstance(self.id, str) else self.id

        return data

    @classmethod
    def from_mongo(cls, data: dict) -> "KnowledgeBase":
        """
        从MongoDB数据创建模型实例

        Args:
            data: MongoDB数据集数据

        Returns:
            KnowledgeBase: 知识库模型实例
        """
        if not data:
            return None

        # 转换_id为字符串
        if "_id" in data:
            data["_id"] = str(data["_id"])

        return cls(**data)
