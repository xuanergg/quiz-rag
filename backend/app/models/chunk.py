"""
知识块数据模型
用于MongoDB存储题目知识块信息
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field
from bson import ObjectId


class QuestionType(str, Enum):
    """题目类型枚举"""
    CHOICE = "单选题"
    MULTIPLE_CHOICE = "多选题"
    FILL_BLANK = "填空题"
    SHORT_ANSWER = "简答题"
    CALCULATION = "计算题"
    PROOF = "证明题"
    EXPERIMENT = "实验题"
    COMPREHENSIVE = "综合题"
    OTHER = "其他"


class Chunk(BaseModel):
    """
    知识块模型

    存储题目知识块信息，包括题目内容、类型、标签等元数据
    """

    id: Optional[str] = Field(None, alias="_id", description="知识块ID")
    dataset_id: str = Field(..., description="所属数据集ID")
    kb_id: str = Field(..., description="所属知识库ID")
    content: str = Field(..., description="内容")
    question_type: QuestionType = Field(default=QuestionType.OTHER, description="题目类型")
    question_number: Optional[str] = Field(None, description="题号（如'1''2.1''3(2)'）")
    parent_id: Optional[str] = Field(None, description="父题目ID（用于大题的小题）")
    tags: Dict[str, Any] = Field(default_factory=dict, description="标签信息（知识点、难度等）")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")

    # 可选字段
    answer: Optional[str] = Field(None, description="答案")
    solution: Optional[str] = Field(None, description="解析")
    difficulty: Optional[str] = Field(None, description="难度等级")
    score: Optional[float] = Field(None, description="分数")
    embedding_status: Optional[str] = Field(None, description="向量化状态")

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
            "dataset_id": self.dataset_id,
            "kb_id": self.kb_id,
            "content": self.content,
            "question_type": self.question_type.value if isinstance(self.question_type, QuestionType) else self.question_type,
            "question_number": self.question_number,
            "parent_id": self.parent_id,
            "tags": self.tags,
            "created_at": self.created_at,
        }

        # 添加可选字段
        if self.answer is not None:
            data["answer"] = self.answer
        if self.solution is not None:
            data["solution"] = self.solution
        if self.difficulty is not None:
            data["difficulty"] = self.difficulty
        if self.score is not None:
            data["score"] = self.score
        if self.embedding_status is not None:
            data["embedding_status"] = self.embedding_status

        # 如果存在ID则包含ID
        if self.id:
            data["_id"] = ObjectId(self.id) if isinstance(self.id, str) else self.id

        return data

    @classmethod
    def from_mongo(cls, data: dict) -> "Chunk":
        """
        从MongoDB数据创建模型实例

        Args:
            data: MongoDB数据集数据

        Returns:
            Chunk: 知识块模型实例
        """
        if not data:
            return None

        # 转换_id为字符串
        if "_id" in data:
            data["_id"] = str(data["_id"])

        # 转换parent_id为字符串（如果是ObjectId）
        if "parent_id" in data and isinstance(data["parent_id"], ObjectId):
            data["parent_id"] = str(data["parent_id"])

        return cls(**data)

    def add_tag(self, key: str, value: Any) -> None:
        """
        添加标签

        Args:
            key: 标签键
            value: 标签值
        """
        self.tags[key] = value

    def get_tag(self, key: str, default: Any = None) -> Any:
        """
        获取标签值

        Args:
            key: 标签键
            default: 默认值

        Returns:
            标签值或默认值
        """
        return self.tags.get(key, default)
