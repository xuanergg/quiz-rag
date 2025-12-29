"""Question Parser Module - Handles parsing structured questions into fields"""

import logging
import re
from typing import Dict, List

logger = logging.getLogger(__name__)


class QuestionParser:
    """Handles parsing of structured questions into fields"""

    def __init__(self, quiz_parser_service):
        self.quiz_parser_service = quiz_parser_service

    def _validate_subtopic_completeness(self, question_block: str) -> bool:
        """验证子题干是否完整（包含所有小问）"""
        mother_match = re.search(r'【母题干】', question_block)
        if not mother_match:
            return True

        child_match = re.search(r'【子题干】(.*?)(?=【|$)', question_block, re.DOTALL)
        if not child_match:
            logger.warning("    ⚠️  发现母题干但无子题干")
            return False

        child_content = child_match.group(1).strip()

        numbers = re.findall(r'[（\(](\d+)[）\)]', child_content)
        if not numbers:
            logger.warning("    ⚠️  子题干中未找到小问编号 (1)、(2) 等")
            return False

        expected_count = max(int(n) for n in numbers)
        actual_count = len(set(numbers))

        if actual_count < expected_count:
            logger.warning(f"    ⚠️  子题干缺少小问: 期望 {expected_count} 个, 实际 {actual_count} 个")
            return False

        return True

    def parse_questions_from_structured_content(self, structured_content: str) -> List[Dict]:
        """从结构化内容中解析出每道题目"""
        questions = []
        question_blocks = [block.strip() for block in structured_content.split('---') if block.strip()]

        for idx, block in enumerate(question_blocks, 1):
            if len(block) < 50:
                continue

            stem = ""
            stem_match = re.search(r'【题干】(.*?)(?=【|$)', block, re.DOTALL)
            if stem_match:
                stem = stem_match.group(1).strip()

            if not stem:
                mother_match = re.search(r'【母题干】(.*?)(?=【|$)', block, re.DOTALL)
                if mother_match:
                    stem = mother_match.group(1).strip()

            if not stem:
                child_match = re.search(r'【子题干】(.*?)(?=【|$)', block, re.DOTALL)
                if child_match:
                    stem = child_match.group(1).strip()

            if not stem or len(stem) < 10:
                continue

            is_complete = self._validate_subtopic_completeness(block)

            questions.append({
                'question_number': str(idx),
                'question_content': block,
                'stem': stem,
                'block_index': idx - 1,
                'subtopic_complete': is_complete
            })

        return questions

    def update_questions_knowledge_points(self, structured_content: str, subject: str) -> str:
        """为每道题单独检索知识点并更新结构化内容

        优化点：
        1. 每道题单独检索知识点（更精确）
        2. 添加进度日志
        3. 处理无知识点字段的情况
        4. 使用置信度筛选知识点
        """
        questions = self.parse_questions_from_structured_content(structured_content)

        if not questions:
            logger.info("  未找到题目，跳过知识点更新")
            return structured_content

        logger.info(f"  开始为 {len(questions)} 道题检索知识点...")

        blocks = [block.strip() for block in structured_content.split('---') if block.strip()]
        updated_count = 0
        empty_kp_count = 0

        for i, question in enumerate(questions, 1):
            block_index = question['block_index']
            stem = question['stem']

            if block_index >= len(blocks):
                logger.warning(f"  题目 {i} 的 block_index ({block_index}) 超出范围，跳过")
                continue

            logger.info(f"  [{i}/{len(questions)}] 检索题目 {question['question_number']} 的知识点...")

            # 调用知识点检索
            knowledge_points = self.quiz_parser_service.kp_manager.query_knowledge_points_for_question(
                question_stem=stem,
                subject=subject,
                use_rerank=True
            )

            # 选择第一个匹配的知识点（最相关的）
            kp_text = knowledge_points[0] if knowledge_points else ''

            if kp_text:
                logger.info(f"    ✓ 知识点: {kp_text}")
            else:
                empty_kp_count += 1
                logger.info(f"    - 未找到匹配的知识点")

            # 更新 block 中的知识点字段
            block_content = blocks[block_index]

            if '【知识点】' in block_content:
                blocks[block_index] = re.sub(
                    r'【知识点】[^\n【]*',
                    f'【知识点】{kp_text}',
                    block_content
                )
                updated_count += 1
            else:
                # 如果没有知识点字段，添加一个
                # 在【题干】或【母题干】之后插入
                if '【题干】' in block_content:
                    blocks[block_index] = re.sub(
                        r'(【题干】[^\n【]*\n)',
                        r'\1【知识点】' + kp_text + '\n',
                        block_content
                    )
                    updated_count += 1
                elif '【母题干】' in block_content:
                    blocks[block_index] = re.sub(
                        r'(【母题干】[^\n【]*\n)',
                        r'\1【知识点】' + kp_text + '\n',
                        block_content
                    )
                    updated_count += 1

        logger.info(f"  知识点更新完成: {updated_count}/{len(questions)} 道题已更新，{empty_kp_count} 道题无匹配知识点")

        return '\n---\n'.join(blocks)
