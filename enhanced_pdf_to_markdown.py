#!/usr/bin/env python3
"""
增强版PDF到Markdown转换脚本
确保完美识别PDF并转换为Markdown格式，包含图片、公式和表格
"""

import os
import cv2
import layoutparser as lp
import numpy as np
import pdfplumber
import fitz  # PyMuPDF
from pathlib import Path
from pix2text import Pix2Text
from PIL import Image
import traceback
import sys
import json


class EnhancedPDFToMarkdown:
    def __init__(self):
        """初始化增强版PDF到Markdown转换器"""
        print("正在初始化增强版PDF处理工具...")

        # 初始化Pix2Text，启用GPU加速
        try:
            # 检查可用设备
            import torch
            device = 'cpu'
            if torch.cuda.is_available():
                device = 'cuda'
            elif torch.backends.mps.is_available():
                device = 'mps'
            
            self.p2t = Pix2Text.from_config(device=device)
            print(f"✓ Pix2Text: 已就绪 (设备: {device})")
        except Exception as e:
            print(f"✗ Pix2Text初始化失败: {e}")
            raise

        # 初始化layout-parser模型
        self.layout_engine = "basic"  # 默认使用基础布局
        self.layout_model = self._init_layout_model()

        # 创建图片目录
        self.images_dir = Path("images")
        self.images_dir.mkdir(exist_ok=True)

        print("✓ 初始化完成")

    def _init_layout_model(self):
        """初始化布局模型，只使用Detectron2LayoutModel"""
        # 只使用Detectron2LayoutModel，不降级
        print("正在加载Detectron2LayoutModel...")
        # 使用本地模型文件
        model = lp.models.Detectron2LayoutModel(
            config_path="lp://PubLayNet/faster_rcnn_R_50_FPN_3x/config",
            model_path="/Users/xuan-mac/.torch/iopath_cache/s/dgy9c10wykk4lq4/model_final.pth",
            extra_config=["MODEL.ROI_HEADS.SCORE_THRESH_TEST", 0.5],
            label_map={0: "Text", 1: "Title", 2: "List", 3: "Table", 4: "Figure"}
        )
        if model is not None and hasattr(model, 'detect'):
            print("✓ Layout-Parser (Detectron2LayoutModel): 已就绪")
            self.layout_engine = "detectron2"
            return model
        else:
            print("⚠️ Detectron2LayoutModel加载返回None")
            raise RuntimeError("Detectron2LayoutModel加载失败")

    def extract_images_from_pdf(self, pdf_path):
        """从PDF中提取所有图片 - 已弃用"""
        print(f"⚠️ 此方法已弃用，不再单独提取图片")
        return []

    def process_page_layout(self, cv_image):
        """处理页面布局"""
        if self.layout_model and self.layout_engine != "basic":
            try:
                if self.layout_engine == "doclayout_yolo":
                    # 使用doclayout_yolo处理
                    import numpy as np
                    results = self.layout_model(cv_image)
                    layout_blocks = []
                    for result in results:
                        # 将YOLO结果转换为layoutparser格式
                        box = result.boxes.xyxy[0].cpu().numpy()  # xyxy format
                        x1, y1, x2, y2 = box
                        block = lp.TextBlock(
                            block=lp.Rectangle(x1, y1, x2, y2),
                            type="Text"
                        )
                        layout_blocks.append(block)
                    return layout_blocks
                else:
                    # 使用layoutparser处理
                    layout = self.layout_model.detect(cv_image)
                    return layout
            except Exception as e:
                print(f"  ⚠️ 布局分析失败: {str(e)[:50]}...")

        # 返回基础布局（整页作为一个文本块）
        height, width = cv_image.shape[:2]
        block = lp.TextBlock(
            block=lp.Rectangle(0, 0, width, height),
            type="Text"
        )
        return [block]

    def recognize_text_with_p2t(self, pil_image, is_formula=False):
        """使用Pix2Text识别文本或公式"""
        try:
            if is_formula:
                # 专门识别数学公式
                result = self.p2t.recognize_formula(pil_image)
            else:
                # 通用文本识别
                result = self.p2t.recognize(pil_image)
            return result if result else ""
        except Exception as e:
            print(f"  ⚠️ OCR识别失败: {str(e)[:50]}...")
            return ""

    def convert_page_to_markdown(self, page, page_num):
        """将单个页面转换为Markdown"""
        try:
            print(f"  正在处理第 {page_num + 1} 页...")

            # 获取页面图像
            page_image = page.to_image(resolution=200).original

            # 转换为OpenCV格式
            cv_image = cv2.cvtColor(np.array(page_image), cv2.COLOR_RGB2BGR)

            # 处理布局
            layout_blocks = self.process_page_layout(cv_image)

            # 排序布局块
            if len(layout_blocks) > 1 and self.layout_engine != "basic":
                try:
                    layout_blocks = lp.Layout([b for b in layout_blocks]).sort(key=lambda x: x.coordinates[1])
                except:
                    pass

            markdown_content = [f"\n<!-- Page {page_num + 1} -->\n"]

            # 如果使用基础布局（无布局分析），则整个页面作为一个块处理
            if self.layout_engine == "basic" or len(layout_blocks) <= 1:
                # 整页作为一张图片处理
                pil_image = Image.fromarray(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB))
                text_result = self.recognize_text_with_p2t(pil_image)
                if text_result.strip():
                    markdown_content.append(f"{text_result}\n")
            else:
                # 处理每个布局块
                for block_idx, block in enumerate(layout_blocks):
                    try:
                        # 提取块区域
                        coords = block.coordinates
                        y1, y2 = int(coords[1]), int(coords[3])
                        x1, x2 = int(coords[0]), int(coords[2])

                        # 确保坐标有效
                        if y1 >= y2 or x1 >= x2 or (y2-y1) < 5 or (x2-x1) < 5:
                            continue

                        segment_image = cv_image[y1:y2, x1:x2]

                        # 检查图像区域是否有效
                        if segment_image.size == 0:
                            continue

                        # 转换为PIL图像
                        pil_image = Image.fromarray(cv2.cvtColor(segment_image, cv2.COLOR_BGR2RGB))

                        # 根据块类型决定识别方式
                        block_type = getattr(block, 'type', 'Text') if hasattr(block, 'type') else 'Text'
                        is_formula_block = block_type == 'Formula' or block_type == 'Equation'

                        # 识别内容
                        text_result = self.recognize_text_with_p2t(pil_image, is_formula_block)

                        if not text_result.strip():
                            continue

                        # 根据块类型添加Markdown格式
                        if block_type == 'Title':
                            lines = [line for line in text_result.split('\n') if line.strip()]
                            if lines:
                                markdown_content.append(f"# {lines[0]}\n")
                                if len(lines) > 1:
                                    markdown_content.append('\n'.join(lines[1:]) + '\n')
                        elif block_type == 'List':
                            lines = text_result.split('\n')
                            for line in lines:
                                if line.strip():
                                    markdown_content.append(f"- {line}\n")
                        elif block_type == 'Table':
                            # 表格特殊处理
                            markdown_content.append(f"```\n{text_result}\n```\n")
                        elif block_type == 'Figure':
                            # 保存图片并添加引用
                            image_filename = f"page_{page_num + 1}_figure_{block_idx + 1}.png"
                            image_path = self.images_dir / image_filename
                            pil_image.save(image_path)
                            markdown_content.append(f"![Figure]({image_path})\n")
                            if text_result.strip():
                                markdown_content.append(f"{text_result}\n")
                        elif is_formula_block:
                            # 数学公式使用LaTeX格式
                            markdown_content.append(f"$${text_result}$$\n")
                        else:
                            if text_result.strip():
                                markdown_content.append(f"{text_result}\n")

                        markdown_content.append("\n")

                    except Exception as e:
                        continue

            return ''.join(markdown_content)

        except Exception as e:
            print(f"  ⚠️ 页面处理失败: {str(e)[:50]}...")
            return ""

    def convert(self, pdf_path, output_path):
        """转换PDF到Markdown"""
        print(f"📄 开始处理: {pdf_path}")

        # 检查输入文件
        if not Path(pdf_path).exists():
            raise FileNotFoundError(f"输入文件不存在: {pdf_path}")

        # 不再单独提取图片，因为会在页面处理中处理图片
        extracted_images = []

        # 处理PDF页面
        print("正在转换PDF页面为Markdown...")
        markdown_content = [f"# {Path(pdf_path).stem}\n\n"]

        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                try:
                    page_md = self.convert_page_to_markdown(page, page_num)
                    if page_md:
                        markdown_content.append(page_md)
                except Exception as e:
                    print(f"  ⚠️ 页面处理失败 (页{page_num + 1}): {str(e)[:50]}...")
                    continue

        # 写入输出文件
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(''.join(markdown_content))

        print(f"✅ 转换完成!")
        print(f"  输出文件: {output_file}")
        if extracted_images:
            print(f"  提取图片: {len(extracted_images)} 张")
            print(f"  图片目录: {self.images_dir.absolute()}")


def main():
    """主函数"""
    # 设置环境变量
    os.environ['P2T_HOME'] = '/models/p2t'

    # 解析命令行参数
    if len(sys.argv) > 2:
        input_pdf = sys.argv[1]
        output_md = sys.argv[2]
    elif len(sys.argv) > 1:
        input_pdf = sys.argv[1]
        output_md = Path(input_pdf).with_suffix('.md')
    else:
        # 默认文件
        input_pdf = "cs2.pdf"
        output_md = "enhanced_output.md"

    # 检查默认文件路径
    if not Path(input_pdf).exists() and input_pdf == "cs2.pdf":
        input_pdf = "/Users/xuan-mac/Downloads/quiz-RAG/backend/scripts/cs2.pdf"
        output_md = "/Users/xuan-mac/Downloads/quiz-RAG/enhanced_output.md"

    try:
        # 创建转换器并执行转换
        converter = EnhancedPDFToMarkdown()
        converter.convert(input_pdf, output_md)
    except Exception as e:
        print(f"❌ 转换失败: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()