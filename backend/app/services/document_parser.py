"""
文档解析服务
用于解析非试卷的通用文档（用于 process_document 流程）
"""

from pathlib import Path
from typing import Dict, List
import hashlib
from datetime import datetime
import logging

from app.utils.minio_client import get_minio_client

logger = logging.getLogger(__name__)


class DocumentParserService:
    """文档解析服务 - 用于通用文档处理"""

    def __init__(self):
        self.minio_client = get_minio_client()

    def parse_document(self, file_path: str, subject: str, quiz_id: str = None) -> Dict:
        """
        解析 PDF 文档，返回 Markdown 内容和图片信息
        注意：此方法用于 process_document 流程，非试卷解析使用
        """
        try:
            path = Path(file_path)
            if not path.exists():
                raise FileNotFoundError(f"文件不存在: {file_path}")

            if not quiz_id:
                quiz_id = hashlib.md5(f"{path.name}_{datetime.now().timestamp()}".encode()).hexdigest()[:16]

            logger.info(f"解析文档: {path.name}, 学科: {subject}, quiz_id: {quiz_id}")

            # 简化实现：只返回基本信息
            # 实际使用中可以根据需要扩展

            return {
                'content': f"# {path.name}\n\n文档内容待解析...",
                'images': [],
                'subject': subject,
                'metadata': {
                    'filename': path.name,
                    'file_size': path.stat().st_size,
                    'parsed_at': datetime.now().isoformat(),
                    'content_length': 0,
                    'images_count': 0,
                    'inline_formulas_count': 0,
                    'block_formulas_count': 0,
                }
            }

        except FileNotFoundError:
            raise
        except Exception as e:
            logger.error(f"文档解析失败: {e}")
            raise Exception(f"文档解析失败: {str(e)}")
