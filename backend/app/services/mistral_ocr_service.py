"""Mistral AI OCR 服务 - PDF 转 Markdown"""

import os
import base64
import json
import re
from pathlib import Path
from typing import Optional, Dict, List
import logging

from mistralai import Mistral, DocumentURLChunk
from app.utils.minio_client import get_minio_client

logger = logging.getLogger(__name__)


class MistralOCRService:
    """使用 Mistral AI OCR 将 PDF 转换为 Markdown"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("MISTRAL_API_KEY")
        if not self.api_key:
            raise ValueError("请设置 MISTRAL_API_KEY 环境变量")
        self.client = Mistral(api_key=self.api_key)

    def pdf_to_markdown(
        self,
        pdf_path: str,
        output_dir: Optional[str] = None,
        extract_images: bool = True,
        page_separator: str = "\n\n---\n\n",
        quiz_id: Optional[str] = None
    ) -> Dict:
        """
        将 PDF 转换为 Markdown（图片自动上传到 MinIO）

        Args:
            pdf_path: PDF 文件路径
            output_dir: 输出目录（默认与 PDF 同目录）
            extract_images: 是否提取图片
            page_separator: 页面分隔符
            quiz_id: 试卷 ID（用于 MinIO 对象命名）

        Returns:
            dict: {
                'markdown': str,           # Markdown 内容（图片为 MinIO URL）
                'images': list,            # 图片信息列表（含 MinIO URL）
                'response': dict,          # 原始 API 响应
                'output_dir': str,         # 输出目录
                'metadata': dict           # 元数据
            }
        """
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF 文件不存在: {pdf_path}")

        # 设置输出目录
        if output_dir is None:
            output_dir = pdf_path.parent / f"{pdf_path.stem}_ocr_output"
        else:
            output_dir = Path(output_dir)

        output_dir.mkdir(parents=True, exist_ok=True)
        images_dir = output_dir / "images"
        images_dir.mkdir(exist_ok=True)

        logger.info(f"📄 处理: {pdf_path.name}")

        # 初始化 MinIO 客户端
        minio_client = get_minio_client()

        # 读取 PDF 文件
        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()

        # 上传 PDF 文件到 Mistral
        logger.info("📤 上传 PDF 到 Mistral...")
        uploaded_file = self.client.files.upload(
            file={
                "file_name": pdf_path.name,
                "content": pdf_bytes,
            },
            purpose="ocr"
        )

        # 获取签名 URL
        signed_url = self.client.files.get_signed_url(file_id=uploaded_file.id, expiry=1)

        # 调用 Mistral OCR API (使用 include_image_base64 获取图片)
        logger.info("🔍 调用 Mistral OCR API...")
        ocr_response = self.client.ocr.process(
            document=DocumentURLChunk(document_url=signed_url.url),
            model="mistral-ocr-latest",
            include_image_base64=True
        )

        # 解析结果
        logger.info("📝 生成 Markdown...")
        pages = ocr_response.pages

        markdown_lines = []
        extracted_images = []
        global_counter = 1
        total_pages = len(pages)

        for i, page in enumerate(pages):
            # 添加页面分隔符
            if i > 0 and page_separator:
                markdown_lines.append(page_separator)

            # 处理 markdown 内容
            md_text = page.markdown

            if extract_images:
                # 从 API 响应中提取图片
                for image_obj in page.images:
                    base64_str = image_obj.image_base64

                    # 处理 data URL 格式
                    if base64_str.startswith("data:"):
                        base64_str = base64_str.split(",", 1)[1]

                    # 解码 base64
                    image_bytes = base64.b64decode(base64_str)

                    # 获取扩展名
                    ext = Path(image_obj.id).suffix if Path(image_obj.id).suffix else ".png"

                    # 使用 quiz_id 或计数器命名图片，避免中文文件名
                    if quiz_id:
                        image_name = f"img_{global_counter}{ext}"
                        object_name = f"quiz_{quiz_id}/{image_name}"
                    else:
                        # 没有 quiz_id 时使用时间戳
                        import time
                        timestamp = int(time.time())
                        image_name = f"img_{timestamp}_{global_counter}{ext}"
                        object_name = f"temp_ocr/{image_name}"
                    global_counter += 1

                    # 本地保存（可选，用于调试）
                    image_output_path = images_dir / image_name
                    with open(image_output_path, "wb") as f:
                        f.write(image_bytes)

                    try:
                        minio_client.upload_file(
                            file_data=image_bytes,
                            object_name=object_name
                        )
                        image_url = minio_client.get_presigned_url(object_name)
                        logger.info(f"  ✓ 图片上传 MinIO: {object_name}")
                    except Exception as e:
                        logger.warning(f"  ⚠️ MinIO 上传失败: {e}")
                        image_url = None

                    extracted_images.append({
                        'local_path': image_name,
                        'full_path': str(image_output_path),
                        'object_name': object_name,
                        'url': image_url,
                        'original_id': image_obj.id,
                        'page': i + 1
                    })

                    # 替换 markdown 中的图片链接为 MinIO URL
                    if image_url:
                        md_text = md_text.replace(
                            f"![{image_obj.id}]({image_obj.id})",
                            f"![]({image_url})"
                        )
                    else:
                        # MinIO 上传失败，使用本地路径
                        md_text = md_text.replace(
                            f"![{image_obj.id}]({image_obj.id})",
                            f"![](images/{image_name})"
                        )

            markdown_lines.append(md_text)
            logger.info(f"  处理页面 {i+1}/{total_pages}")

        markdown_content = "\n".join(markdown_lines)

        # 保存结果
        output_md = output_dir / "output.md"
        output_md.write_text(markdown_content, encoding="utf-8")

        # 保存原始响应
        response_json = output_dir / "ocr_response.json"
        with open(response_json, 'w', encoding='utf-8') as f:
            json.dump(ocr_response.model_dump(), f, ensure_ascii=False, indent=2)

        logger.info(f"✅ 完成!")
        logger.info(f"   Markdown: {output_md}")
        logger.info(f"   图片数: {len(extracted_images)}")
        logger.info(f"   图片目录: {images_dir}")

        return {
            'markdown': markdown_content,
            'images': extracted_images,
            'response': ocr_response.model_dump(),
            'output_dir': str(output_dir),
            'markdown_path': str(output_md),
            'metadata': {
                'total_pages': total_pages,
                'total_images': len(extracted_images),
                'images_dir': str(images_dir),
                'ocr_model': 'mistral-ocr-latest'
            }
        }

    def parse_quiz(
        self,
        pdf_path: str,
        subject: str,
        exam_title: Optional[str] = None,
        quiz_id: Optional[str] = None
    ) -> Dict:
        """
        解析试卷 PDF（用于 quiz 结构化处理，图片自动上传 MinIO）

        Args:
            pdf_path: PDF 文件路径
            subject: 学科
            exam_title: 试卷标题（可选）
            quiz_id: 试卷 ID（可选，用于 MinIO 对象命名）

        Returns:
            dict: 解析结果，兼容 QuizParserService 的返回格式
        """
        pdf_path_obj = Path(pdf_path)

        # 使用 Mistral OCR 转换（图片自动上传 MinIO）
        result = self.pdf_to_markdown(
            pdf_path=str(pdf_path_obj),
            extract_images=True,
            quiz_id=quiz_id  # 传递 quiz_id 用于 MinIO 对象命名
        )

        markdown_content = result['markdown']
        images = result['images']

        # 提取试卷标题（如果没有提供）
        if not exam_title:
            exam_title = self._extract_exam_title(markdown_content, pdf_path_obj.stem)

        # 返回兼容格式的结果
        return {
            'content': markdown_content,
            'images': images,
            'exam_title': exam_title,
            'subject': subject,
            'metadata': {
                'file_name': pdf_path_obj.name,
                'total_pages': result['metadata']['total_pages'],
                'total_images': result['metadata']['total_images'],
                'ocr_method': 'mistral',
                'output_dir': result['output_dir']
            }
        }

    def _extract_exam_title(self, markdown_content: str, filename: str) -> str:
        """从内容中提取试卷标题"""
        # 尝试从 markdown 标题中提取
        for level in range(1, 7):
            pattern = r'^#{' + str(level) + r'}\s+(.+)$'
            match = re.search(pattern, markdown_content, re.MULTILINE)
            if match:
                title = match.group(1).strip()
                title = re.sub(r'^\*+|\*+$', '', title).strip()
                if len(title) > 2:
                    return title

        # 使用文件名作为后备
        title = filename.replace('_', ' ').replace('-', ' ')
        title = re.sub(r'\.(md|txt|docx?|pdf)$', '', title, flags=re.IGNORECASE)
        return title


def get_mistral_ocr_service() -> MistralOCRService:
    """获取 Mistral OCR 服务实例"""
    return MistralOCRService()
