#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用 PyMuPDF (fitz) 测试输出 cs3.pdf 的完整文本内容
"""

import fitz
from pathlib import Path


def main():
    pdf_path = Path("cs3.pdf")
    output_path = Path("cs3_fitz_output.txt")

    doc = fitz.open(pdf_path)

    print(f"📄 处理文件: {pdf_path}")
    print(f"   总页数: {len(doc)}")

    lines = []

    for page_idx, page in enumerate(doc):
        lines.append(f"\n{'='*60}")
        lines.append(f"第 {page_idx + 1} 页")
        lines.append(f"{'='*60}")

        # 获取页面尺寸
        lines.append(f"页面尺寸: {page.rect}")

        # 方法1: 获取完整文本
        text = page.get_text()
        lines.append(f"\n【完整文本】")
        lines.append(text)

        # 方法2: 按块获取文本（带坐标）
        lines.append(f"\n【文本块 (带 bbox)】")
        blocks = page.get_text("dict")["blocks"]
        for i, block in enumerate(blocks):
            if "lines" in block:  # 文本块
                bbox = block["bbox"]
                lines.append(f"\n--- 块 {i+1} bbox={bbox} ---")
                for line in block["lines"]:
                    for span in line["spans"]:
                        span_text = span["text"]
                        span_bbox = span["bbox"]
                        span_font = span.get("font", "")
                        lines.append(f"  bbox={span_bbox} font={span_font} | {repr(span_text)}")

            elif "image" in block:  # 图片块
                bbox = block["bbox"]
                lines.append(f"\n[图片] bbox={bbox}")

    # 写入文件
    output_path.write_text("\n".join(lines), encoding="utf-8")

    print(f"\n✅ 完成!")
    print(f"📝 输出文件: {output_path}")


if __name__ == "__main__":
    main()
