"""
数据集数据模型
用于MongoDB存储数据集的信息
"""

from datetime import datetime
from typing import Optional
from enum import Enum
from pydantic import BaseModel, Field
from bson import ObjectId


class UploadStatus(str, Enum):
    """文件上传状态"""
    PENDING = "pending"  # 待上传
    UPLOADING = "uploading"  # 上传中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"  # 上传失败


class ParsedStatus(str, Enum):
    """文档解析状态"""
    PENDING = "pending"  # 待解析
    PARSING = "parsing"  # 解析中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"  # 解析失败


class Subject(str, Enum):
    """学科类别"""
    MATH = "数学"
    CHEMISTRY = "化学"
    PHYSICS = "物理"
    BIOLOGY = "生物"
    CHINESE = "语文"
    ENGLISH = "英语"
    OTHER = "其他"


class Dataset(BaseModel):
    """
    数据集数据模型

    存储数据集的基本信息、文件信息、文档解析和上传状态等
    """

    id: Optional[str] = Field(None, alias="_id", description="数据集ID")
    kb_id: str = Field(..., description="所属知识库ID")
    name: str = Field(..., description="数据集名称")
    file_name: str = Field(..., description="文件名称")
    file_path: str = Field(..., description="文件存储在MinIO中的路径")
    subject: Subject = Field(default=Subject.OTHER, description="学科分类")
    upload_status: UploadStatus = Field(default=UploadStatus.PENDING, description="上传状态")
    parsed_status: ParsedStatus = Field(default=ParsedStatus.PENDING, description="文档解析状态")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")

    # 可选字段
    file_size: Optional[int] = Field(None, description="文件大小（字节）")
    file_type: Optional[str] = Field(None, description="文件类型（如pdf, docx）")
    error_message: Optional[str] = Field(None, description="错误信息")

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
            "name": self.name,
            "file_name": self.file_name,
            "file_path": self.file_path,
            "subject": self.subject.value if isinstance(self.subject, Subject) else self.subject,
            "upload_status": self.upload_status.value if isinstance(self.upload_status, UploadStatus) else self.upload_status,
            "parsed_status": self.parsed_status.value if isinstance(self.parsed_status, ParsedStatus) else self.parsed_status,
            "created_at": self.created_at,
        }

        # 添加可选字段
        if self.file_size is not None:
            data["file_size"] = self.file_size
        if self.file_type is not None:
            data["file_type"] = self.file_type
        if self.error_message is not None:
            data["error_message"] = self.error_message

        # 如果存在ID则包含ID
        if self.id:
            data["_id"] = ObjectId(self.id) if isinstance(self.id, str) else self.id

        return data

    @classmethod
    def from_mongo(cls, data: dict) -> "Dataset":
        """
        从MongoDB数据创建模型实例

        Args:
            data: MongoDB数据集数据

        Returns:
            Dataset: 数据集模型实例
        """
        if not data:
            return None

        # 转换_id为字符串
        if "_id" in data:
            data["_id"] = str(data["_id"])

        return cls(**data)
