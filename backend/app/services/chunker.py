"""
文档分块服务
针对试卷题目进行智能分块，每个chunk不超过500 tokens
"""

import re
import logging
from typing import List, Dict, Optional, Tuple
from app.utils.token_counter import count_tokens, split_by_tokens

# 配置日志
logger = logging.getLogger(__name__)


class ChunkerService:
    """
    文档分块服务类
    实现基于题号的智能分块和token限制
    """

    def __init__(self, max_tokens: int = 500):
        """
        初始化分块器

        Args:
            max_tokens: 单个chunk的最大token数，默认500
        """
        self.max_tokens = max_tokens

        # 题号正则表达式（匹配 1. 、1、 1）等格式）
        self.question_number_pattern = re.compile(
            r'^[\s]*(?:第?(\d+)[题\.\、\)]|[\(](\d+)[\)\、]|(\d+)[\.\、])\s*',
            re.MULTILINE
        )

        # 选择题选项正则表达式
        self.multiple_choice_pattern = re.compile(
            r'[\(]?\s*[A-D]\s*[\)\、\.]',
            re.MULTILINE
        )

        # 子题号正则表达式（匹配 (1) 、① 等格式）
        self.sub_question_pattern = re.compile(
            r'[\(](\d+)[\)\、]|[①②③④⑤⑥⑦⑧⑨]',
            re.MULTILINE
        )

        # 非选择题关键词
        self.non_choice_keywords = [
            '简答', '论述', '证明', '计算', '填空', '解答', '分析',
            '说明', '画图', '解答题', '综合题', '应用'
        ]

    def chunk_document(self, content: str, subject: str) -> List[Dict]:
        """
        对文档内容进行智能分块

        Args:
            content: 文档内容（markdown格式）
            subject: 学科名称（如数学、物理等）

        Returns:
            分块结果列表，每个chunk包含:
            - content: 题目文本
            - question_type: 题型（选择题/非选择题/未知）
            - question_number: 题号
            - parent_id: 父题ID（子题使用）
            - tokens: token数量
            - metadata: 元数据（学科、是否有图片/公式等）
        """
        logger.info(f"    [ChunkerService] 开始分块处理...")
        logger.info(f"    [ChunkerService] 文档长度: {len(content)} 字符")
        logger.info(f"    [ChunkerService] 学科: {subject}")

        chunks = []

        # 按题号分割
        logger.info(f"    [ChunkerService] 按题号分割...")
        questions = self._split_by_question_number(content)
        logger.info(f"    [ChunkerService] 识别到 {len(questions)} 道题目")

        if not questions:
            raise ValueError("未识别到任何题号，无法进行分块处理")

        # 处理每道题目
        logger.info(f"    [ChunkerService] 开始处理 {len(questions)} 道题目...")
        for idx, (question_number, question_text) in enumerate(questions, 1):
            logger.info(f"    [ChunkerService]   处理题目 {idx}/{len(questions)}: 题号={question_number}")

            # 识别题型
            question_type = self._identify_question_type(question_text)
            logger.info(f"    [ChunkerService]     题型: {question_type}")

            # 根据题型处理
            if question_type == "选择题":
                # 选择题作为一个整体放入一个chunk
                chunk_data = self._process_multiple_choice(
                    question_text, question_number, subject
                )
                chunks.append(chunk_data)
                logger.info(f"    [ChunkerService]     ✓ 生成1个选择题分块 ({chunk_data['tokens']} tokens)")

            elif question_type == "非选择题":
                # 非选择题可能包含多个子题
                sub_chunks = self._process_non_multiple_choice(
                    question_text, question_number, subject
                )
                chunks.extend(sub_chunks)
                logger.info(f"    [ChunkerService]     ✓ 生成{len(sub_chunks)}个非选择题分块")

            else:
                # 未知题型，按token限制分块
                chunk_data = self._process_unknown_type(
                    question_text, question_number, subject
                )
                chunks.extend(chunk_data)
                logger.info(f"    [ChunkerService]     ✓ 生成{len(chunk_data)}个未知类型分块")

        logger.info(f"    [ChunkerService] ✓ 分块完成，共 {len(chunks)} 个分块")
        return chunks

    def _split_by_question_number(self, text: str) -> List[Tuple[str, str]]:
        """
        按题号分割文本

        Args:
            text: 原文文本

        Returns:
            [(题号, 题目内容), ...] 的列表
        """
        questions = []

        # 找到所有题号的位置
        matches = list(self.question_number_pattern.finditer(text))

        if not matches:
            return []

        for i, match in enumerate(matches):
            # 获取题号（从任意一个捕获组中提取，因为正则有多种模式）
            question_num = match.group(1) or match.group(2) or match.group(3)

            # 确定题目的起始和结束位置
            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)

            question_text = text[start:end].strip()
            questions.append((question_num, question_text))

        return questions

    def _identify_question_type(self, text: str) -> str:
        """
        识别题型

        Args:
            text: 题目文本

        Returns:
            题型（选择题/非选择题/未知）
        """
        # 检查是否有选择题选项（A/B/C/D）
        has_options = bool(self.multiple_choice_pattern.search(text))

        # 检查是否有非选择题关键词
        has_non_choice_keywords = any(
            keyword in text for keyword in self.non_choice_keywords
        )

        if has_options and not has_non_choice_keywords:
            return "选择题"
        elif has_non_choice_keywords or self.sub_question_pattern.search(text):
            return "非选择题"
        else:
            return "未知"

    def _process_multiple_choice(
        self, question_text: str, question_number: str, subject: str
    ) -> Dict:
        """
        处理选择题（作为一个整体放入一个chunk）

        Args:
            question_text: 题目文本
            question_number: 题号
            subject: 学科

        Returns:
            chunk数据字典
        """
        # 检查是否超过token限制
        token_count = count_tokens(question_text)

        if token_count > self.max_tokens:
            # 即使超过限制也不能分割选择题（破坏题目完整性）
            truncated_chunks = self._ensure_token_limit(question_text, self.max_tokens)
            question_text = truncated_chunks[0]  # 只取第一段
            token_count = count_tokens(question_text)

        return {
            "content": question_text,
            "question_type": "选择题",
            "question_number": question_number,
            "parent_id": None,
            "tokens": token_count,
            "metadata": {
                "subject": subject,
                "has_image": "<!-- image -->" in question_text or "![" in question_text,
                "has_formula": "$" in question_text or "$$" in question_text,
            }
        }

    def _process_non_multiple_choice(
        self, question_text: str, question_number: str, subject: str
    ) -> List[Dict]:
        """
        处理非选择题（可能包含多个子题，需要分配父题ID）

        Args:
            question_text: 题目文本
            question_number: 题号
            subject: 学科

        Returns:
            chunk列表
        """
        chunks = []

        # 尝试按子题分割
        sub_questions = self._split_by_sub_question(question_text)

        if len(sub_questions) <= 1:
            # 没有子题，作为一个chunk
            token_count = count_tokens(question_text)

            if token_count > self.max_tokens:
                # 超过限制，按token分割
                split_texts = self._ensure_token_limit(question_text, self.max_tokens)
                for idx, text in enumerate(split_texts):
                    chunks.append({
                        "content": text,
                        "question_type": "非选择题",
                        "question_number": f"{question_number}-{idx+1}",
                        "parent_id": question_number,
                        "tokens": count_tokens(text),
                        "metadata": {
                            "subject": subject,
                            "has_image": "<!-- image -->" in text or "![" in text,
                            "has_formula": "$" in text or "$$" in text,
                        }
                    })
            else:
                chunks.append({
                    "content": question_text,
                    "question_type": "非选择题",
                    "question_number": question_number,
                    "parent_id": None,
                    "tokens": token_count,
                    "metadata": {
                        "subject": subject,
                        "has_image": "<!-- image -->" in question_text or "![" in question_text,
                        "has_formula": "$" in question_text or "$$" in question_text,
                    }
                })
        else:
            # 有多个子题
            for sub_num, sub_text in sub_questions:
                token_count = count_tokens(sub_text)

                if token_count > self.max_tokens:
                    # 子题超过限制，分割
                    split_texts = self._ensure_token_limit(sub_text, self.max_tokens)
                    for idx, text in enumerate(split_texts):
                        chunks.append({
                            "content": text,
                            "question_type": "非选择题",
                            "question_number": f"{question_number}-{sub_num}-{idx+1}",
                            "parent_id": question_number,
                            "tokens": count_tokens(text),
                            "metadata": {
                                "subject": subject,
                                "has_image": "<!-- image -->" in text or "![" in text,
                                "has_formula": "$" in text or "$$" in text,
                            }
                        })
                else:
                    chunks.append({
                        "content": sub_text,
                        "question_type": "非选择题",
                        "question_number": f"{question_number}-{sub_num}",
                        "parent_id": question_number,
                        "tokens": token_count,
                        "metadata": {
                            "subject": subject,
                            "has_image": "<!-- image -->" in sub_text or "![" in sub_text,
                            "has_formula": "$" in sub_text or "$$" in sub_text,
                        }
                    })

        return chunks

    def _split_by_sub_question(self, text: str) -> List[Tuple[str, str]]:
        """
        按子题号分割题目

        Args:
            text: 题目文本

        Returns:
            [(子题号, 内容), ...] 的列表
        """
        sub_questions = []

        # 找到所有子题号的位置
        matches = list(self.sub_question_pattern.finditer(text))

        if not matches:
            return [(text, text)]  # 没有子题号，整体返回

        # 提取题干（第一个子题号之前的内容）
        stem = text[:matches[0].start()].strip()

        for i, match in enumerate(matches):
            # 获取子题号
            sub_num_raw = match.group(1) or match.group(0)

            # 转换为数字或保持原样
            circle_nums = "①②③④⑤⑥⑦⑧⑨"
            if sub_num_raw in circle_nums:
                sub_num = str(circle_nums.index(sub_num_raw) + 1)
            else:
                sub_num = sub_num_raw.strip("()\、")

            # 确定子题的起始和结束位置
            start = match.start()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)

            # 合并题干和子题
            sub_text = stem + "\n" + text[start:end].strip()
            sub_questions.append((sub_num, sub_text))

        return sub_questions

    def _process_unknown_type(
        self, question_text: str, question_number: str, subject: str
    ) -> List[Dict]:
        """
        处理未知题型，按token限制分块

        Args:
            question_text: 题目文本
            question_number: 题号
            subject: 学科

        Returns:
            chunk列表
        """
        chunks = []
        token_count = count_tokens(question_text)

        if token_count <= self.max_tokens:
            # 不超过限制，整体作为一个chunk
            chunks.append({
                "content": question_text,
                "question_type": "未知",
                "question_number": question_number,
                "parent_id": None,
                "tokens": token_count,
                "metadata": {
                    "subject": subject,
                    "has_image": "<!-- image -->" in question_text or "![" in question_text,
                    "has_formula": "$" in question_text or "$$" in question_text,
                }
            })
        else:
            # 超过限制，按token分割
            split_texts = self._ensure_token_limit(question_text, self.max_tokens)
            for idx, text in enumerate(split_texts):
                chunks.append({
                    "content": text,
                    "question_type": "未知",
                    "question_number": f"{question_number}-{idx+1}",
                    "parent_id": question_number,
                    "tokens": count_tokens(text),
                    "metadata": {
                        "subject": subject,
                        "has_image": "<!-- image -->" in text or "![" in text,
                        "has_formula": "$" in text or "$$" in text,
                    }
                })

        return chunks

    def _ensure_token_limit(self, text: str, max_tokens: int) -> List[str]:
        """
        确保文本不超过token限制，如果超过则智能分割

        Args:
            text: 原文文本
            max_tokens: 最大token数

        Returns:
            分割后的文本列表
        """
        current_tokens = count_tokens(text)

        if current_tokens <= max_tokens:
            return [text]

        # 使用token_counter的split_by_tokens函数进行分割
        # 设置10%的overlap以保证上下文连续性
        overlap = int(max_tokens * 0.1)
        chunks = split_by_tokens(text, max_tokens, overlap)

        return chunks


# 全局单例实例
chunker_service = ChunkerService()
