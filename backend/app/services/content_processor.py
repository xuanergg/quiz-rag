"""Content Processing Module - Handles quiz structuring and placeholder protection"""

import logging
import re
from typing import Dict, List, Tuple

from app.prompts.quiz_structurizer import build_quiz_structurizer_prompt
from app.config import get_settings

logger = logging.getLogger(__name__)


class ContentProcessor:
    """Handles content processing and structuring for quiz parsing"""

    def __init__(self, quiz_parser_service):
        self.quiz_parser_service = quiz_parser_service
        self.settings = get_settings()

    def structurize_quiz_by_questions(
        self,
        markdown_content: str,
        subject: str,
        exam_title: str,
        knowledge_points: List[str]
    ) -> str:
        """按题目分片进行结构化处理"""
        content_step1, image_map = self._replace_images_with_placeholders(markdown_content)
        protected_content, latex_map = self._replace_latex_with_placeholders(content_step1)
        logger.info(f"  保护: {len(image_map)} 图片, {len(latex_map)} 公式")

        questions = self._split_questions(protected_content)

        if len(questions) < 3:
            logger.info(f"  题目分割({len(questions)}道)不足，按字符分批")
            chunks = self._split_by_length(protected_content, max_chars=8000)
        else:
            logger.info(f"  分割为 {len(questions)} 道题")
            batch_size = 3  # 每批次最多3道题，避免内容混淆
            chunks = ["\n\n".join(questions[i:i + batch_size]) for i in range(0, len(questions), batch_size)]

        logger.info(f"  共 {len(chunks)} 个批次")
        structured_chunks = []

        for idx, chunk in enumerate(chunks, 1):
            logger.info(f"  处理批次 {idx}/{len(chunks)} ({len(chunk)} 字符)...")
            try:
                result = self._structurize_chunk(
                    markdown_content=chunk,
                    subject=subject,
                    exam_title=exam_title,
                    knowledge_points=knowledge_points
                )
                structured_chunks.append(result)
                logger.info(f"  ✓ 批次 {idx} 完成")
            except Exception as e:
                logger.error(f"  批次 {idx} 失败: {e}")
                structured_chunks.append(chunk)

        merged = "\n\n---\n\n".join(structured_chunks)
        merged = self._restore_latex_placeholders(merged, latex_map)
        merged = self._restore_placeholders_to_images(merged, image_map)
        return merged

    def _structurize_chunk(
        self,
        markdown_content: str,
        subject: str,
        exam_title: str,
        knowledge_points: List[str]
    ) -> str:
        """对单个批次进行结构化"""
        prompt = build_quiz_structurizer_prompt(
            markdown_content=markdown_content,
            subject=subject,
            exam_title=exam_title,
            knowledge_points=knowledge_points
        )

        messages = [
            {"role": "system", "content": "你是一个专业的试卷结构化分析专家。"},
            {"role": "user", "content": prompt}
        ]

        selected_model = self.settings.LIGHT_MODEL
        model_max_seq_len = 32768

        input_tokens_estimate = len(markdown_content) * 2
        prompt_tokens_estimate = len(prompt) * 2
        available_output_tokens = int((model_max_seq_len - prompt_tokens_estimate) * 0.9)
        # 结构化输出通常比输入长3-4倍
        ideal_max_tokens = int(input_tokens_estimate * 4)
        suggested_max_tokens = max(8000, min(ideal_max_tokens, available_output_tokens))

        response = self.quiz_parser_service.llm_client.chat_completion(
            messages=messages,
            model=selected_model,
            temperature=0.1,
            max_tokens=suggested_max_tokens
        )

        return response.strip()

    def _split_by_length(self, content: str, max_chars: int = 8000) -> List[str]:
        """按字符长度分割内容"""
        if len(content) <= max_chars:
            return [content]

        chunks = []
        lines = content.split('\n')
        current_chunk = []
        current_len = 0

        for line in lines:
            line_len = len(line) + 1
            if current_len + line_len > max_chars and current_chunk:
                chunks.append('\n'.join(current_chunk))
                current_chunk = [line]
                current_len = line_len
            else:
                current_chunk.append(line)
                current_len += line_len

        if current_chunk:
            chunks.append('\n'.join(current_chunk))

        return chunks

    def _split_questions(self, markdown_content: str) -> List[str]:
        """将试卷按题目分割

        核心规则：
        1. 只在"主题目"边界分割（如 1. 2. 3. 或 21. 22. 23.）
        2. 子题号 (1)(2)(3)①②③ 是题目内容的一部分，不作为分割点
        3. 包含子题的完整题目保持在一起

        主题目特征：
        - 数字+点号：1. 2. 3. 或 21. 22. 23.
        - 可能带分值：1.(5分) 或 21.(12分)
        - 数字+顿号：1、2、3、
        """
        lines = markdown_content.split('\n')
        split_positions = []

        # 主题目识别模式（只匹配真正的主题目，不匹配子题）
        # 格式：数字. 或 数字(分值) 或 数字、
        main_question_pattern = re.compile(r'^\s*(\d{1,2})[．.、]')

        # 排除模式 - 这些行即使匹配也不是题目开始
        exclude_patterns = [
            r'^\d{4}年',  # 年份
            r'^\s*第\s*\d+\s*页',  # 页码
            r'^\s*Page\s*\d+',
            r'^\s*\d+/\d+\s*$',  # 分数
            r'^\s*[（\(]?[一二三四五六七八九十]+[）)]?\s*[的]*答[题案]',  # 答题说明
            r'^答卷前|回答|考试结束|注意事项',
            r'^\s*第[一二三四五六七八九十]+[卷部分册集]',
        ]

        for i, line in enumerate(lines):
            line_stripped = line.strip()
            if not line_stripped or len(line_stripped) < 2:
                continue

            # 检查是否在排除列表
            if any(re.match(pat, line_stripped) for pat in exclude_patterns):
                continue

            # 只匹配主题目格式：数字+点号/顿号
            match = main_question_pattern.match(line_stripped)
            if match:
                num = int(match.group(1))
                # 题号范围 1-99
                if 1 <= num <= 99:
                    split_positions.append((i, num))

        # 按行号排序
        split_positions.sort(key=lambda x: x[0])

        if len(split_positions) < 1:
            logger.warning("    未识别到主题目，尝试按字符分块")
            return []

        # 提取题目内容（包含所有子题）
        questions = []
        for i in range(len(split_positions)):
            start = split_positions[i][0]
            end = split_positions[i + 1][0] if i + 1 < len(split_positions) else len(lines)
            question_text = '\n'.join(lines[start:end]).strip()

            # 过滤掉过短的题目
            if question_text and len(question_text) > 20:
                questions.append(question_text)

        question_nums = [p[1] for p in split_positions[:len(questions)]]
        logger.info(f"    识别到 {len(questions)} 道主题目（题号: {question_nums}）")
        return questions

    def _replace_latex_with_placeholders(self, content: str) -> Tuple[str, dict]:
        """将LaTeX公式替换为占位符"""
        placeholder_map = {}
        placeholder_id = 1

        # 收集所有匹配（先在原始内容上）
        all_matches = []

        # 块级公式（使用 DOTALL 匹配换行）
        block_pattern = r'\$\$(.*?)\$\$'
        for match in re.finditer(block_pattern, content, re.DOTALL):
            all_matches.append(('block', match))

        # 行内公式
        inline_pattern = r'\$([^\$]+?)\$'
        for match in re.finditer(inline_pattern, content):
            # 排除已经被块级公式匹配的
            is_inside_block = False
            for block_type, block_match in all_matches:
                if block_type == 'block':
                    if block_match.start() <= match.start() < block_match.end():
                        is_inside_block = True
                        break
            if not is_inside_block:
                all_matches.append(('inline', match))

        # 按位置排序，从后向前替换
        all_matches.sort(key=lambda x: x[1].start())

        protected_content = content
        for match_type, match in reversed(all_matches):
            full_text = match.group(0)
            placeholder = f"[[[LATEX_{placeholder_id}]]]"
            placeholder_map[placeholder] = full_text
            protected_content = protected_content[:match.start()] + placeholder + protected_content[match.end():]
            placeholder_id += 1

        return protected_content, placeholder_map

    def _restore_latex_placeholders(self, content: str, placeholder_map: dict) -> str:
        """将占位符还原为LaTeX公式"""
        restored_content = content

        def get_num(p):
            m = re.search(r'LATEX[_\s]*(\d+)', p)
            return int(m.group(1)) if m else 0

        for placeholder in sorted(placeholder_map.keys(), key=get_num):
            restored_content = restored_content.replace(placeholder, placeholder_map[placeholder])

        return restored_content

    def _replace_images_with_placeholders(self, content: str) -> Tuple[str, dict]:
        """将图片替换为占位符

        支持两种格式：
        - ![图片](path) 或 ![公式](path) - 原有格式
        - ![](path) - Mistral OCR 格式
        """
        # 匹配两种图片格式
        image_patterns = [
            r'!\[(?:图片|公式)([^\]]*)\]\(([^)]+)\)',  # ![图片/公式](path)
            r'!\[\]\(([^)]+)\)',  # ![](path) - Mistral OCR 格式
        ]

        all_matches = []
        for pattern in image_patterns:
            for match in re.finditer(pattern, content):
                all_matches.append(match)

        # 按位置排序
        all_matches.sort(key=lambda m: m.start())

        placeholder_map = {}
        protected_content = content

        # 从后向前替换，避免位置偏移
        for idx, match in enumerate(reversed(all_matches)):
            placeholder_id = len(all_matches) - idx
            placeholder = f"[[[IMAGE_{placeholder_id}]]]"
            placeholder_map[placeholder] = match.group(0)
            protected_content = protected_content[:match.start()] + placeholder + protected_content[match.end():]

        self.quiz_parser_service.original_image_count = len(all_matches)
        return protected_content, placeholder_map

    def _restore_placeholders_to_images(self, content: str, placeholder_map: dict) -> str:
        """将占位符替换回图片"""
        restored_content = content

        def get_num(p):
            m = re.search(r'IMAGE[_\s]*(\d+)', p)
            return int(m.group(1)) if m else 0

        for placeholder in sorted(placeholder_map.keys(), key=get_num):
            restored_content = restored_content.replace(placeholder, placeholder_map[placeholder])

        return restored_content
