#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用 DocLayout-YOLO 识别 PDF 中的图片，输出 bbox 信息
"""

from pathlib import Path
import fitz  # PyMuPDF
from PIL import Image
from doclayout_yolo import YOLOv10


def main():
    pdf_path = Path("cs3.pdf")
    images_dir = Path("cs3_images")
    images_dir.mkdir(exist_ok=True)
    bbox_output = Path("cs3_yolo_bbox.txt")

    # 初始化 YOLO 模型
    yolo_model_path = (
        Path.home()
        / ".pix2text"
        / "1.1"
        / "layout-docyolo"
        / "doclayout_yolo_docstructbench_imgsz1024.pt"
    )

    print(f"加载模型: {yolo_model_path}")
    yolo = YOLOv10(str(yolo_model_path))

    # 打开 PDF
    doc = fitz.open(pdf_path)
    dpi = 200

    print(f"PDF 共 {len(doc)} 页")

    # 收集所有 bbox 信息
    all_bbox_lines = []

    for page_idx in range(len(doc)):
        page = doc[page_idx]
        mat = fitz.Matrix(dpi / 72, dpi / 72)
        pix = page.get_pixmap(matrix=mat)
        page_img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)

        # 获取页面尺寸（用于坐标转换）
        page_rect = page.rect
        page_height = page_rect.height
        img_width, img_height = page_img.size
        scale_x = img_width / page_rect.width
        scale_y = img_height / page_rect.height

        # YOLO 检测
        results = yolo.predict(page_img)

        # 按阅读顺序排序：先按 y (上到下)，再按 x (左到右)
        boxes_data = []
        for i, box in enumerate(results[0].boxes.xyxy.tolist()):
            l, t, r, b = map(int, box)
            cls_idx = int(results[0].boxes.cls[i])
            conf = float(results[0].boxes.conf[i])
            label = yolo.names[cls_idx]

            # 转换到 PDF 坐标系
            pdf_l = l / scale_x
            pdf_t = page_height - (t / scale_y)  # Y 轴翻转
            pdf_r = r / scale_x
            pdf_b = page_height - (b / scale_y)

            boxes_data.append({
                'bbox': (l, t, r, b),
                'pdf_bbox': (pdf_l, pdf_t, pdf_r, pdf_b),
                'label': label,
                'conf': conf,
                'center_y': (t + b) / 2,
                'center_x': (l + r) / 2
            })

        # 排序：先 y 后 x
        boxes_data.sort(key=lambda x: (x['center_y'], x['center_x']))

        print(f"\n第 {page_idx + 1} 页:")
        print(f"  图片尺寸: {img_width}x{img_height}")
        print(f"  PDF尺寸: {page_rect.width:.1f}x{page_rect.height:.1f}")
        print(f"  缩放比例: {scale_x:.2f}x, {scale_y:.2f}y")

        for i, item in enumerate(boxes_data):
            l, t, r, b = item['bbox']
            pdf_l, pdf_t, pdf_r, pdf_b = item['pdf_bbox']
            label = item['label']
            conf = item['conf']

            print(f"  [{i+1}] {label:20} conf={conf:.3f}")
            print(f"      图片bbox=({l},{t},{r},{b})")
            print(f"      PDF bbox=({pdf_l:.1f},{pdf_t:.1f},{pdf_r:.1f},{pdf_b:.1f})")

            # 写入文件
            all_bbox_lines.append(
                f"Page {page_idx+1} | {label:15} | "
                f"img_bbox=({l},{t},{r},{b}) | "
                f"pdf_bbox=({pdf_l:.1f},{pdf_t:.1f},{pdf_r:.1f},{pdf_b:.1f}) | "
                f"conf={conf:.3f}"
            )

            # 裁剪并保存
            cropped = page_img.crop((l, t, r, b))
            name = f"page{page_idx+1}_{label}_{i}.png"
            path = images_dir / name
            cropped.save(path)

    # 写入 bbox 文件
    bbox_output.write_text("\n".join(all_bbox_lines), encoding="utf-8")

    print(f"\n完成!")
    print(f"  图片保存在: {images_dir}")
    print(f"  B信息保存在: {bbox_output}")


if __name__ == "__main__":
    main()
