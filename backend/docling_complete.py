#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Docling-First PDF → Markdown 终极版
==================================

铁律：
1. Docling 是唯一阅读顺序来源
2. 所有模型结果必须回写到 Docling block
3. 文本 ≠ OCR，公式 ≠ 文本
4. Pix2Text 只跑 TextBlock ROI
5. 图片按 bbox 归属到最近 block
"""

from pathlib import Path
from typing import List, Tuple, Dict, Optional
from dataclasses import dataclass, field

import fitz  # PyMuPDF
from PIL import Image

# ----------------------
# Docling
# ----------------------
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.types.doc import DocItemLabel

# ----------------------
# Pix2Text
# ----------------------
from pix2text import Pix2Text

# ----------------------
# YOLO (DocLayout)
# ----------------------
from doclayout_yolo import YOLOv10


# ======================
# 数据结构
# ======================

@dataclass
class Formula:
    latex: str
    inline: bool
    bbox: Tuple[int, int, int, int]


@dataclass
class ImageBlock:
    path: str
    bbox: Tuple[int, int, int, int]


@dataclass
class BlockEnhancement:
    formulas: List[Formula] = field(default_factory=list)
    images: List[ImageBlock] = field(default_factory=list)


# ======================
# 主类
# ======================

class DoclingFirstPDF2Markdown:

    def __init__(self, pdf_path: str, dpi: int = 200, images_dir: Optional[str] = None):
        self.pdf_path = Path(pdf_path)
        self.dpi = dpi
        self.images_dir = Path(images_dir or f"{self.pdf_path.stem}_images")
        self.images_dir.mkdir(exist_ok=True)

        self.fitz_doc = fitz.open(self.pdf_path)

        # Pix2Text
        self.p2t = Pix2Text.from_config(formulas_type="all")

        # YOLO
        yolo_model_path = (
                Path.home()
                / ".pix2text"
                / "1.1"
                / "layout-docyolo"
                / "doclayout_yolo_docstructbench_imgsz1024.pt"
        )
        self.yolo = YOLOv10(str(yolo_model_path))

    # ----------------------
    # 工具函数
    # ----------------------

    def page_image(self, page_idx: int) -> Image.Image:
        page = self.fitz_doc[page_idx]
        mat = fitz.Matrix(self.dpi / 72, self.dpi / 72)
        pix = page.get_pixmap(matrix=mat)
        return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)

    @staticmethod
    def overlap(a, b) -> bool:
        ax1, ay1, ax2, ay2 = a
        bx1, by1, bx2, by2 = b
        return not (ax2 < bx1 or ax1 > bx2 or ay2 < by1 or ay1 > by2)

    # ----------------------
    # Step 1: Docling 解析
    # ----------------------

    def parse_docling(self):
        pipeline = PdfPipelineOptions()
        pipeline.do_ocr = False
        pipeline.do_table_structure = True
        pipeline.do_formula_enrichment = False

        converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline)
            }
        )
        return converter.convert(str(self.pdf_path)).document

    # ----------------------
    # Step 2: Pix2Text on TextBlock ROI
    # ----------------------

    def extract_formulas_from_block(
            self, page_idx: int, bbox: Tuple[int, int, int, int]
    ) -> List[Formula]:

        page_img = self.page_image(page_idx)
        w, h = page_img.size

        # Convert PDF BOTTOMLEFT bbox to PIL TOPLEFT bbox
        # PDF: (l, t, r, b) where t > b (BOTTOMLEFT origin)
        # PIL: (left, top, right, bottom) where top < bottom
        l, t, r, b = bbox
        pil_bbox = (l, h - t, r, h - b)  # Flip Y coordinates
        roi = page_img.crop(pil_bbox)

        try:
            res = self.p2t.recognize(roi, return_text=False)
        except Exception:
            return []

        formulas = []
        # res can be a list of items directly or a dict with "items" key
        items = res if isinstance(res, list) else res.get("items", [])
        for item in items:
            if item.get("type") == "formula":
                latex = item.get("latex")
                if not latex:
                    continue
                formulas.append(
                    Formula(
                        latex=latex,
                        inline=item.get("inline", True),
                        bbox=tuple(item.get("bbox", bbox)),
                    )
                )
        return formulas

    # ----------------------
    # Step 3: YOLO 图片检测
    # ----------------------

    def detect_images(self, page_idx: int) -> List[ImageBlock]:
        img = self.page_image(page_idx)
        results = self.yolo.predict(img)
        image_blocks = []

        for i, box in enumerate(results[0].boxes.xyxy.tolist()):
            l, t, r, b = map(int, box)
            cropped = img.crop((l, t, r, b))
            name = f"page{page_idx+1}_img{i}.png"
            path = self.images_dir / name
            cropped.save(path)
            image_blocks.append(
                ImageBlock(path=str(path), bbox=(l, t, r, b))
            )

        return image_blocks

    # ----------------------
    # Step 4: 生成 Markdown
    # ----------------------

    def dump_docling_debug(self, output_path: str):
        """输出 Docling 识别内容到文件用于调试"""
        doc = self.parse_docling()
        lines = []

        for item, _ in doc.iterate_items():
            if not hasattr(item, "prov") or not item.prov:
                continue
            prov = item.prov[0]
            if not hasattr(prov, "bbox"):
                continue

            bbox = prov.bbox
            label = item.label.value if hasattr(item.label, "value") else str(item.label)

            # 获取文本内容
            text_repr = ""
            if hasattr(item, 'text'):
                text = item.text
                text_repr = repr(text[:150]) if text else ""
            elif item.label == DocItemLabel.TABLE:
                text_repr = f"[TABLE] {len(item.cells)} cells" if hasattr(item, 'cells') else "[TABLE]"
            elif item.label == DocItemLabel.PICTURE:
                text_repr = "[PICTURE]"

            lines.append(f"Page {prov.page_no} | {label:15} | bbox=({bbox.l:.1f},{bbox.t:.1f},{bbox.r:.1f},{bbox.b:.1f}) | {text_repr}")

        Path(output_path).write_text("\n".join(lines), encoding="utf-8")
        print(f"📝 Docling 调试信息已写入：{output_path}")

    def convert(self) -> str:
        doc = self.parse_docling()

        md: List[str] = [f"# {self.pdf_path.name}\n"]

        # 每页先做图片检测
        page_images: Dict[int, List[ImageBlock]] = {}
        for page_idx in range(len(self.fitz_doc)):
            page_images[page_idx] = self.detect_images(page_idx)

        # block 增强缓存
        enhancements: Dict[str, BlockEnhancement] = {}

        for item, _ in doc.iterate_items():
            # Get bbox from prov (provenance) instead of item.bbox
            if not hasattr(item, "prov") or not item.prov:
                continue
            prov = item.prov[0]
            if not hasattr(prov, "bbox"):
                continue

            page_idx = prov.page_no - 1
            block_bbox = prov.bbox
            # Convert to tuple of ints (l, t, r, b)
            block_bbox = (int(block_bbox.l), int(block_bbox.t), int(block_bbox.r), int(block_bbox.b))
            key = f"{prov.page_no}_{block_bbox}"

            enh = enhancements.setdefault(key, BlockEnhancement())

            # TextBlock → Pix2Text
            if item.label == DocItemLabel.TEXT:
                enh.formulas = self.extract_formulas_from_block(
                    page_idx, block_bbox
                )

            # 图片归属
            for img in page_images.get(page_idx, []):
                if self.overlap(block_bbox, img.bbox):
                    enh.images.append(img)

        # ---- 输出 Markdown（严格 Docling 顺序） ----
        used_images = set()  # 追踪已使用的图片

        # 需要输出文本的 label 类型
        text_labels = {
            DocItemLabel.TEXT,
            DocItemLabel.LIST_ITEM,
            DocItemLabel.SECTION_HEADER,
            DocItemLabel.PARAGRAPH,
            DocItemLabel.CAPTION,
        }

        for item, _ in doc.iterate_items():
            # Get bbox from prov (provenance) instead of item.bbox
            if not hasattr(item, "prov") or not item.prov:
                continue
            prov = item.prov[0]
            if not hasattr(prov, "bbox"):
                continue

            block_bbox = prov.bbox
            block_bbox = (int(block_bbox.l), int(block_bbox.t), int(block_bbox.r), int(block_bbox.b))
            key = f"{prov.page_no}_{block_bbox}"
            enh = enhancements.get(key, BlockEnhancement())

            # 处理所有文本类型
            if item.label in text_labels:
                text = item.text.strip() if hasattr(item, 'text') else ""
                if not text:
                    continue

                # 添加公式（仅对 TEXT 类型做 Pix2Text 公式识别）
                if item.label == DocItemLabel.TEXT:
                    for f in enh.formulas:
                        if f.inline:
                            text += f" ${f.latex}$"
                        else:
                            text += f"\n\n$$\n{f.latex}\n$$\n"

                # section_header 用 ## 标记
                if item.label == DocItemLabel.SECTION_HEADER:
                    md.append(f"\n## {text}\n")
                else:
                    md.append(text + "\n")

            elif item.label == DocItemLabel.TABLE:
                # TableItem 没有 text 属性，需要导出为 markdown，传入 doc 避免 warning
                table_md = item.export_to_markdown(doc=doc)
                md.append("\n" + table_md + "\n")

            # 图片紧跟 block（只插入一次）
            for img in enh.images:
                if img.path not in used_images:
                    md.append(f"\n![]({img.path})\n")
                    used_images.add(img.path)

        return "\n".join(md)


# ======================
# CLI
# ======================

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("pdf")
    parser.add_argument("-o", "--output", default="output.md")
    parser.add_argument("--dpi", type=int, default=200)
    parser.add_argument("--images-dir")
    parser.add_argument("--debug", help="输出 Docling 调试信息到指定文件")
    args = parser.parse_args()

    converter = DoclingFirstPDF2Markdown(
        args.pdf, dpi=args.dpi, images_dir=args.images_dir
    )

    # 如果指定了 --debug，先输出调试信息
    if args.debug:
        converter.dump_docling_debug(args.debug)

    md = converter.convert()

    Path(args.output).write_text(md, encoding="utf-8")
    print(f"✅ Docling-First Markdown 已生成：{args.output}")
