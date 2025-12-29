"""试卷结构化解析服务"""

import logging

from app.utils.llm_client import get_llm_client
from app.utils.db_mongo import get_db
from app.utils.db_milvus import get_milvus_client
from app.utils.minio_client import get_minio_client
from app.config import get_settings
from app.services.knowledge_point_manager import KnowledgePointManager
from app.services.content_processor import ContentProcessor
from app.services.question_parser import QuestionParser

logger = logging.getLogger(__name__)


class QuizParserService:
    """试卷结构化解析服务"""

    def __init__(self):
        self.llm_client = get_llm_client()
        self.db = get_db()
        self.milvus_client = get_milvus_client()
        self.minio_client = get_minio_client()
        self.settings = get_settings()
        self.knowledge_points_collection = "knowledge_points"

        self.kp_manager = KnowledgePointManager(self)
        self.content_processor = ContentProcessor(self)
        self.question_parser = QuestionParser(self)


def get_quiz_parser() -> QuizParserService:
    """获取试卷解析服务实例"""
    return QuizParserService()
