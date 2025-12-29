#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Docling 识别 cs3.pdf 调试脚本（不开启 OCR）
"""

from pathlib import Path

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.types.doc import DocItemLabel


def main():
    pdf_path = Path("cs3.pdf")
    debug_path = Path("cs3_docling_debug.txt")
    md_path = Path("cs3_output.md")

    # 配置 Docling：开启 OCR 以识别选项标记
    pipeline = PdfPipelineOptions()
    pipeline.do_ocr = False
    pipeline.do_table_structure = True
    pipeline.do_formula_enrichment = False

    print(f"📄 处理文件: {pdf_path}")
    print(f"   do_ocr = {pipeline.do_ocr}")
    print(f"   do_table_structure = {pipeline.do_table_structure}")
    print(f"   do_formula_enrichment = {pipeline.do_formula_enrichment}")

    # 创建转换器
    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline)
        }
    )

    # 解析 PDF
    print("\n⏳ 正在解析...")
    doc = converter.convert(str(pdf_path)).document

    # 收集调试信息
    lines = []

    for item, _ in doc.iterate_items():
        # if not hasattr(item, "prov") or not item.prov:
        #     continue
        prov = item.prov[0]
        # if not hasattr(prov, "bbox"):
        #     continue

        bbox = prov.bbox
        label = item.label.value if hasattr(item.label, "value") else str(item.label)

        # 获取文本内容
        text_repr = ""
        if hasattr(item, 'text'):
            text = item.text
            text_repr = repr(text[:150]) if text else ""
        elif item.label == DocItemLabel.TABLE:
            text_repr = "[TABLE]"
        elif item.label == DocItemLabel.PICTURE:
            text_repr = "[PICTURE]"

        lines.append(f"Page {prov.page_no} | {label:15} | bbox=({bbox.l:.1f},{bbox.t:.1f},{bbox.r:.1f},{bbox.b:.1f}) | {text_repr}")

    # 写入调试信息
    debug_path.write_text("\n".join(lines), encoding="utf-8")

    # 生成 Markdown
    md_lines = []
    text_labels = {
        DocItemLabel.TEXT,
        DocItemLabel.LIST_ITEM,
        DocItemLabel.SECTION_HEADER,
        DocItemLabel.PARAGRAPH,
        DocItemLabel.CAPTION,
    }

    for item, _ in doc.iterate_items():
        # if not hasattr(item, "prov") or not item.prov:
        #     continue
        prov = item.prov[0]
        # if not hasattr(prov, "bbox"):
        #     continue

        # 文本类型
        if item.label in text_labels:
            text = item.text.strip() if hasattr(item, 'text') else ""
            if not text:
                continue

            # section_header 用 ## 标记
            if item.label == DocItemLabel.SECTION_HEADER:
                md_lines.append(f"\n## {text}\n")
            else:
                md_lines.append(text + "\n")

        elif item.label == DocItemLabel.TABLE:
            table_md = item.export_to_markdown(doc=doc)
            md_lines.append("\n" + table_md + "\n")

        elif item.label == DocItemLabel.PICTURE:
            md_lines.append(f"\n[图片: Page {prov.page_no}]\n")

    # 写入 Markdown
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    # 统计信息
    total = len(lines)
    pictures = sum(1 for line in lines if "picture" in line.lower())
    tables = sum(1 for line in lines if "table" in line.lower())
    text_items = sum(1 for line in lines if "text" in line.lower() or "list" in line.lower())

    print(f"\n✅ 完成!")
    print(f"   总元素: {total}")
    print(f"   图片: {pictures}")
    print(f"   表格: {tables}")
    print(f"   文本: {text_items}")
    print(f"\n📝 调试信息: {debug_path}")
    print(f"📄 Markdown: {md_path}")


if __name__ == "__main__":
    main()
