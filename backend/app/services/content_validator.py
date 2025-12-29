"""
内容完整性验证服务
用于验证试卷解析和结构化过程中的内容完整性
"""

import re
import logging
from typing import Dict, List, Optional


logger = logging.getLogger(__name__)


class ContentValidator:
    """内容完整性验证器"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def validate_all(
        self,
        original_content: str,
        structured_content: str,
        original_images: List[Dict],
        metadata: Dict
    ) -> Dict:
        """
        综合验证内容完整性

        Args:
            original_content: 原始Markdown内容 (Docling/Pandoc输出)
            structured_content: 结构化后的内容 (LLM输出)
            original_images: 原始图片信息列表
            metadata: 元数据 (包含公式统计等)

        Returns:
            {
                'passed': bool,           # 是否通过验证
                'score': int,             # 完整性分数 0-100
                'issues': List[str],      # 发现的问题列表
                'warnings': List[str],    # 警告信息
                'details': {              # 详细信息
                    'images': {...},
                    'formulas': {...},
                    'structure': {...}
                }
            }
        """
        results = {
            'passed': True,
            'score': 100,
            'issues': [],
            'warnings': [],
            'details': {}
        }

        # 1. 验证图片完整性
        self.logger.info("  验证图片完整性...")
        image_results = self._validate_images(structured_content, original_images)
        results['details']['images'] = image_results

        if image_results['missing_count'] > 0:
            missing_ratio = image_results['missing_count'] / image_results['total']
            penalty = int(30 * missing_ratio)  # 最多扣30分

            results['passed'] = False
            results['issues'].append(
                f"图片丢失: {image_results['missing_count']}/{image_results['total']} 张 "
                f"({(1-image_results['ratio'])*100:.1f}% 丢失)"
            )
            results['score'] -= penalty

            self.logger.warning(
                f"    ✗ 图片丢失 {image_results['missing_count']} 张, 扣 {penalty} 分"
            )
        else:
            self.logger.info(
                f"    ✓ 图片完整: {image_results['total']} 张全部保留"
            )

        # 2. 验证公式完整性
        self.logger.info("  验证公式完整性...")
        formula_results = self._validate_formulas(original_content, structured_content)
        results['details']['formulas'] = formula_results

        expected_formulas = metadata.get('inline_formulas_count', 0) + metadata.get('block_formulas_count', 0)
        if expected_formulas > 0:
            # 允许10%的误差 (因为正则提取可能不完全准确)
            if formula_results['structured_total'] < expected_formulas * 0.9:
                missing_ratio = 1 - (formula_results['structured_total'] / expected_formulas)
                penalty = int(20 * missing_ratio)  # 最多扣20分

                results['passed'] = False
                results['issues'].append(
                    f"公式丢失: 期望{expected_formulas}个, 实际{formula_results['structured_total']}个 "
                    f"({missing_ratio*100:.1f}% 丢失)"
                )
                results['score'] -= penalty

                self.logger.warning(
                    f"    ✗ 公式丢失, 期望{expected_formulas}个, 实际{formula_results['structured_total']}个, "
                    f"扣 {penalty} 分"
                )
            else:
                self.logger.info(
                    f"    ✓ 公式完整: {formula_results['structured_total']}/{expected_formulas} 个"
                )
        else:
            self.logger.info("    - 原文无公式, 跳过验证")

        # 3. 验证结构化格式
        self.logger.info("  验证结构化格式...")
        structure_results = self._validate_structure(structured_content)
        results['details']['structure'] = structure_results

        if not structure_results['valid']:
            results['passed'] = False
            results['issues'].extend(structure_results['errors'])
            penalty = min(10, len(structure_results['errors']) * 2)  # 每个错误扣2分,最多10分
            results['score'] -= penalty

            self.logger.warning(
                f"    ✗ 格式错误 {len(structure_results['errors'])} 个, 扣 {penalty} 分"
            )
        else:
            self.logger.info(
                f"    ✓ 格式正确: {structure_results['question_count']} 道题目"
            )

        # 4. 验证知识点规则 (每题只能有1个)
        self.logger.info("  验证知识点规则...")
        kp_results = self._validate_knowledge_points(structured_content)
        results['details']['knowledge_points'] = kp_results

        if kp_results['multi_kp_count'] > 0:
            results['warnings'].append(
                f"发现 {kp_results['multi_kp_count']} 道题有多个知识点 (应该只有1个)"
            )
            penalty = min(10, kp_results['multi_kp_count'] * 2)  # 每题扣2分,最多10分
            results['score'] -= penalty

            self.logger.warning(
                f"    ⚠️ {kp_results['multi_kp_count']} 道题有多个知识点, 扣 {penalty} 分"
            )
        else:
            self.logger.info(
                f"    ✓ 知识点规则正确: 每题只有1个知识点"
            )

        # 5. 确保分数不为负
        results['score'] = max(0, results['score'])

        # 6. 根据分数判断是否通过
        if results['score'] < 60:
            results['passed'] = False

        return results

    def _validate_images(self, structured_content: str, original_images: List) -> Dict:
        """
        验证图片完整性

        检查:
        1. 图片数量是否匹配
        2. 图片是否都存在

        Args:
            structured_content: 结构化后的内容
            original_images: 原始图片信息（支持字典列表或路径列表）
        """
        # 提取结构化内容中的占位符图片
        image_placeholder_pattern = r'\[\[IMAGE_(\d+)\]\]'
        structured_placeholders = re.findall(image_placeholder_pattern, structured_content)

        # 统计原文中的图片数量
        if isinstance(original_images, list):
            if len(original_images) > 0 and isinstance(original_images[0], dict):
                original_count = len(original_images)
            else:
                # 字符串列表
                original_count = len(original_images)
        else:
            original_count = 0

        # 统计结构化内容中的图片数量
        structured_count = len(structured_placeholders)

        # 计算缺失数量
        missing_count = max(0, original_count - structured_count)

        return {
            'total': original_count,
            'structured': structured_count,
            'missing_count': missing_count,
            'extra_count': max(0, structured_count - original_count),
            'ratio': structured_count / original_count if original_count > 0 else 1.0
        }

    def _validate_formulas(self, original_content: str, structured_content: str) -> Dict:
        """
        验证公式完整性

        检查:
        1. 行内公式 $...$ 数量
        2. 块级公式 $$...$$ 数量
        """
        # 注意: 需要先移除 $$ 再统计 $, 否则会重复计数
        def count_formulas(content: str) -> tuple:
            # 先统计块级公式
            block_pattern = r'\$\$[^\$]+\$\$'
            block_formulas = re.findall(block_pattern, content, re.DOTALL)
            block_count = len(block_formulas)

            # 移除块级公式后再统计行内公式
            content_without_block = re.sub(block_pattern, '', content, flags=re.DOTALL)
            inline_pattern = r'\$[^\$]+\$'
            inline_formulas = re.findall(inline_pattern, content_without_block)
            inline_count = len(inline_formulas)

            return inline_count, block_count

        original_inline, original_block = count_formulas(original_content)
        structured_inline, structured_block = count_formulas(structured_content)

        return {
            'original_inline': original_inline,
            'original_block': original_block,
            'structured_inline': structured_inline,
            'structured_block': structured_block,
            'original_total': original_inline + original_block,
            'structured_total': structured_inline + structured_block,
            'ratio': (structured_inline + structured_block) / (original_inline + original_block)
                     if (original_inline + original_block) > 0 else 1.0
        }

    def _validate_structure(self, structured_content: str) -> Dict:
        """
        验证结构化格式

        检查:
        1. 必需字段是否存在
        2. 题目分隔符是否正确
        3. 格式是否规范
        """
        errors = []

        # 检查是否为空
        if not structured_content or len(structured_content.strip()) == 0:
            errors.append("结构化内容为空")
            return {
                'valid': False,
                'errors': errors,
                'question_count': 0
            }

        # 检查题目分隔
        questions = [q.strip() for q in structured_content.split('---') if q.strip()]
        if len(questions) == 0:
            errors.append("未找到有效题目")

        # 检查每道题的必需字段
        required_fields = ['【题型】', '【学科】']
        # 题干字段可以是【题干】或【母题干】
        stem_fields = ['【题干】', '【母题干】']

        for i, question in enumerate(questions, 1):
            # 检查基本必需字段
            for field in required_fields:
                if field not in question:
                    errors.append(f"题目{i}缺少必需字段: {field}")

            # 检查题干字段（至少有一个）
            has_stem = any(field in question for field in stem_fields)
            if not has_stem:
                errors.append(f"题目{i}缺少题干字段（需要【题干】或【母题干】）")

        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'question_count': len(questions)
        }

    def _validate_knowledge_points(self, structured_content: str) -> Dict:
        """
        验证知识点规则

        检查:
        1. 每道题是否只有1个知识点
        2. 知识点字段是否为空
        """
        # 提取所有知识点
        kp_pattern = r'【知识点】([^\n【]+)'
        knowledge_points = re.findall(kp_pattern, structured_content)

        multi_kp_questions = []
        empty_kp_count = 0

        for i, kp in enumerate(knowledge_points, 1):
            kp = kp.strip()

            # 检查是否为空
            if not kp:
                empty_kp_count += 1
                continue

            # 检查是否包含多个知识点 (逗号分隔)
            if ',' in kp or '，' in kp:
                multi_kp_questions.append(i)

        return {
            'total': len(knowledge_points),
            'multi_kp_count': len(multi_kp_questions),
            'multi_kp_questions': multi_kp_questions,
            'empty_kp_count': empty_kp_count
        }


# 工厂函数
def get_content_validator() -> ContentValidator:
    """
    获取内容验证器实例

    Returns:
        ContentValidator: 验证器实例
    """
    return ContentValidator()
