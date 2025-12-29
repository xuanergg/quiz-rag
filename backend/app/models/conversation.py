"""
对话历史数据模型
用于MongoDB存储问答历史记录
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from bson import ObjectId


class ChunkReference(BaseModel):
    """
    用于知识块引用

    记录问答中使用的知识块
    """
    chunk_id: str = Field(..., description="知识块ID")
    content: str = Field(..., description="知识块内容摘要")
    relevance_score: Optional[float] = Field(None, description="相关性分数")

    class Config:
        populate_by_name = True


class Conversation(BaseModel):
    """
    对话历史模型

    存储用户问答历史记录、答案、使用的知识块引用等
    """

    id: Optional[str] = Field(None, alias="_id", description="对话ID")
    kb_id: str = Field(..., description="所属知识库ID")
    user_id: str = Field(..., description="用户ID")
    question: str = Field(..., description="用户问题")
    answer: str = Field(..., description="AI答案")
    chunks_used: List[ChunkReference] = Field(default_factory=list, description="使用的知识块列表")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")

    # 可选字段
    session_id: Optional[str] = Field(None, description="会话ID（用于关联多轮对话）")
    model_name: Optional[str] = Field(None, description="使用的模型名称")
    tokens_used: Optional[int] = Field(None, description="消耗的token数量")
    response_time: Optional[float] = Field(None, description="响应时间（秒）")
    feedback: Optional[str] = Field(None, description="用户反馈（good/bad）")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="其他元数据")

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
            "kb_id": self.kb_id,
            "user_id": self.user_id,
            "question": self.question,
            "answer": self.answer,
            "chunks_used": [chunk.dict() for chunk in self.chunks_used],
            "created_at": self.created_at,
        }

        # 添加可选字段
        if self.session_id is not None:
            data["session_id"] = self.session_id
        if self.model_name is not None:
            data["model_name"] = self.model_name
        if self.tokens_used is not None:
            data["tokens_used"] = self.tokens_used
        if self.response_time is not None:
            data["response_time"] = self.response_time
        if self.feedback is not None:
            data["feedback"] = self.feedback
        if self.metadata:
            data["metadata"] = self.metadata

        # 如果存在ID则包含ID
        if self.id:
            data["_id"] = ObjectId(self.id) if isinstance(self.id, str) else self.id

        return data

    @classmethod
    def from_mongo(cls, data: dict) -> "Conversation":
        """
        从MongoDB数据创建模型实例

        Args:
            data: MongoDB数据集数据

        Returns:
            Conversation: 对话模型实例
        """
        if not data:
            return None

        # 转换_id为字符串
        if "_id" in data:
            data["_id"] = str(data["_id"])

        # 转换chunks_used为ChunkReference对象列表
        if "chunks_used" in data and data["chunks_used"]:
            data["chunks_used"] = [
                ChunkReference(**chunk) if isinstance(chunk, dict) else chunk
                for chunk in data["chunks_used"]
            ]

        return cls(**data)

    def add_chunk_reference(self, chunk_id: str, content: str, relevance_score: Optional[float] = None) -> None:
        """
        添加知识块引用

        Args:
            chunk_id: 知识块ID
            content: 知识块内容摘要
            relevance_score: 相关性分数
        """
        chunk_ref = ChunkReference(
            chunk_id=chunk_id,
            content=content,
            relevance_score=relevance_score
        )
        self.chunks_used.append(chunk_ref)

    def set_feedback(self, feedback: str) -> None:
        """
        设置用户反馈

        Args:
            feedback: 反馈内容（good/bad）
        """
        if feedback.lower() in ["good", "bad"]:
            self.feedback = feedback.lower()
