#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF to Markdown using Mistral AI OCR API

Based on: https://github.com/diegomarzaa/pdf-ocr-obsidian

Requirements:
    pip install mistralai python-dotenv

Set MISTRAL_API_KEY in .env file or environment variable
"""

import os
import base64
import json
from pathlib import Path
from typing import Optional

try:
    from mistralai import Mistral, DocumentURLChunk
except ImportError:
    print("Please install: pip install mistralai")
    raise


class MistralOCR:
    """使用 Mistral AI OCR 将 PDF 转换为 Markdown"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("MISTRAL_API_KEY")
        if not api_key:
            api_key = "jAI570Izsnu1rW1O8I5FlrhQL1fZm14A"
        if not self.api_key:
            raise ValueError("请设置 MISTRAL_API_KEY 环境变量")
        self.client = Mistral(api_key=self.api_key)

    def pdf_to_markdown(
        self,
        pdf_path: str,
        output_dir: Optional[str] = None,
        extract_images: bool = True,
        page_separator: str = "\n\n---\n\n"
    ) -> dict:
        """
        将 PDF 转换为 Markdown

        Args:
            pdf_path: PDF 文件路径
            output_dir: 输出目录（默认与 PDF 同目录）
            extract_images: 是否提取图片
            page_separator: 页面分隔符

        Returns:
            dict: {
                'markdown': str,      # Markdown 内容
                'images': list,       # 图片路径列表
                'response': dict      # 原始 API 响应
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

        print(f"📄 处理: {pdf_path.name}")

        # 读取 PDF 文件
        with open(pdf_path, "rb") as f:
            pdf_bytes = f.read()

        # 上传 PDF 文件到 Mistral
        print("📤 上传 PDF 到 Mistral...")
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
        print("🔍 调用 Mistral OCR API...")
        ocr_response = self.client.ocr.process(
            document=DocumentURLChunk(document_url=signed_url.url),
            model="mistral-ocr-latest",
            include_image_base64=True
        )

        # 解析结果
        print("📝 生成 Markdown...")
        pages = ocr_response.pages

        markdown_lines = []
        extracted_images = []
        global_counter = 1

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
                    new_image_name = f"{pdf_path.stem}_img_{global_counter}{ext}"
                    global_counter += 1

                    # 保存图片
                    image_output_path = images_dir / new_image_name
                    with open(image_output_path, "wb") as f:
                        f.write(image_bytes)

                    extracted_images.append({
                        'local_path': new_image_name,
                        'original_id': image_obj.id
                    })

                    # 替换 markdown 中的图片链接
                    md_text = md_text.replace(
                        f"![{image_obj.id}]({image_obj.id})",
                        f"![](images/{new_image_name})"
                    )

            markdown_lines.append(md_text)

        markdown_content = "\n".join(markdown_lines)

        # 保存结果
        output_md = output_dir / "output.md"
        output_md.write_text(markdown_content, encoding="utf-8")

        # 保存原始响应
        response_json = output_dir / "ocr_response.json"
        with open(response_json, 'w', encoding='utf-8') as f:
            json.dump(ocr_response.model_dump(), f, ensure_ascii=False, indent=2)

        print(f"✅ 完成!")
        print(f"   Markdown: {output_md}")
        print(f"   图片数: {len(extracted_images)}")
        print(f"   图片目录: {images_dir}")

        return {
            'markdown': markdown_content,
            'images': extracted_images,
            'response': ocr_response.model_dump(),
            'output_dir': str(output_dir)
        }


def main():
    import argparse

    parser = argparse.ArgumentParser(description="PDF to Markdown using Mistral AI OCR")
    parser.add_argument("pdf", help="PDF 文件路径")
    parser.add_argument("-o", "--output", help="输出目录")
    parser.add_argument("--no-images", action="store_true", help="不提取图片")
    parser.add_argument("--separator", default="\n\n---\n\n", help="页面分隔符")
    args = parser.parse_args()

    ocr = MistralOCR()

    result = ocr.pdf_to_markdown(
        args.pdf,
        output_dir=args.output,
        extract_images=not args.no_images,
        page_separator=args.separator
    )

    # 打印预览
    print("\n" + "=" * 50)
    print("Markdown 预览 (前 1000 字符):")
    print("=" * 50)
    print(result['markdown'][:1000])
    if len(result['markdown']) > 1000:
        print("...")
    print("=" * 50)


if __name__ == "__main__":
    main()
