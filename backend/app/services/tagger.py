"""
标签服务
使用两阶段策略：轻量模型生成标签，重模型验证优化
"""

import json
import logging
from typing import List, Dict
from app.utils.llm_client import get_llm_client
from app.config import get_settings

# 配置日志
logger = logging.getLogger(__name__)


class TaggerService:
    """标签服务类"""

    def __init__(self):
        self.llm_client = get_llm_client()
        self.settings = get_settings()

    def generate_tags(self, chunk_content: str, subject: str) -> dict:
        """
        生成标签的主方法

        Args:
            chunk_content: 文本内容
            subject: 学科（如数学、物理等）

        Returns:
            标签字典：
                knowledge_points: List[str],  # 知识点列表
                difficulty: str,              # 难度等级
                exam_type: str,              # 考试类型
                ability_type: List[str],     # 能力类型列表
                question_type: str           # 题目类型
            }
        """
        logger.info(f"      [TaggerService] 开始生成标签（学科: {subject}）")
        logger.info(f"      [TaggerService] 内容长度: {len(chunk_content)} 字符")

        # 第一阶段：使用轻量模型生成初始标签
        logger.info(f"      [TaggerService] 阶段1: 使用轻量模型生成初始标签...")
        initial_tags = self._generate_initial_tags(chunk_content, subject)
        logger.info(f"      [TaggerService] 阶段1完成: 知识点={len(initial_tags.get('knowledge_points', []))}, 难度={initial_tags.get('difficulty', 'N/A')}")

        # 第二阶段：使用重模型验证优化标签
        logger.info(f"      [TaggerService] 阶段2: 使用重模型验证优化标签...")
        validated_tags = self._validate_tags(chunk_content, initial_tags)
        logger.info(f"      [TaggerService] 阶段2完成: 知识点={len(validated_tags.get('knowledge_points', []))}, 难度={validated_tags.get('difficulty', 'N/A')}")
        logger.info(f"      [TaggerService] ✓ 标签生成完成")

        return validated_tags

    def _generate_initial_tags(self, content: str, subject: str) -> dict:
        """
        第一阶段：使用轻量模型生成初始标签

        Args:
            content: 文本内容
            subject: 学科

        Returns:
            初始标签字典
        """
        # 构建提示词
        prompt = f"""你是一个{subject}学科的专家，请为以下内容生成标签。

内容：
{content}

请严格按照以下JSON格式输出标签，不要输出其他任何JSON之外的内容：
{{
    "knowledge_points": ["知识点1", "知识点2"],
    "difficulty": "简单/中等/困难",
    "exam_type": "高考/中考/期中/期末/竞赛",
    "ability_type": ["理解", "应用", "分析", "综合运用"],
    "question_type": "选择题/填空题/解答题/证明/计算/推理"
}}

说明：
1. knowledge_points: 从内容中提炼出核心知识点，2-4个即可
2. difficulty: 根据内容评估具体的难度等级
3. exam_type: 评估内容最适合的考试场景
4. ability_type: 内容考察的能力类型，可多选
5. question_type: 题目类型
"""

        messages = [
            {"role": "user", "content": prompt}
        ]

        try:
            logger.info(f"        [TaggerService] 调用轻量模型: {self.settings.LIGHT_MODEL}")
            # 使用轻量模型生成
            response = self.llm_client.chat_completion(
                messages=messages,
                model=self.settings.LIGHT_MODEL,
                temperature=0.3,  # 较低温度保证输出稳定
                max_tokens=1000
            )
            logger.info(f"        [TaggerService] LLM响应长度: {len(response)} 字符")

            # 解析JSON响应
            # 处理可能的JSON包裹在markdown代码块中的情况
            response_text = response.strip()
            if "```json" in response_text:
                # 提取JSON部分
                logger.info(f"        [TaggerService] 检测到JSON代码块，正在提取...")
                start = response_text.find("```json") + 7
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            elif "```" in response_text:
                logger.info(f"        [TaggerService] 检测到代码块，正在提取...")
                start = response_text.find("```") + 3
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()

            tags = json.loads(response_text)
            logger.info(f"        [TaggerService] ✓ JSON解析成功")

            # 确保必需字段存在
            required_fields = ["knowledge_points", "difficulty", "exam_type", "ability_type", "question_type"]
            for field in required_fields:
                if field not in tags:
                    tags[field] = [] if field in ["knowledge_points", "ability_type"] else "未知"

            return tags

        except json.JSONDecodeError as e:
            logger.error(f"        [TaggerService] ✗ 标签JSON解析失败: {e}")
            logger.error(f"        [TaggerService] 响应内容: {response[:200]}...")
            # 返回默认标签
            return {
                "knowledge_points": ["未分类"],
                "difficulty": "中等",
                "exam_type": "未知",
                "ability_type": ["理解"],
                "question_type": "未知"
            }
        except Exception as e:
            logger.error(f"        [TaggerService] ✗ 生成标签失败: {e}")
            return {
                "knowledge_points": ["未分类"],
                "difficulty": "中等",
                "exam_type": "未知",
                "ability_type": ["理解"],
                "question_type": "未知"
            }

    def _validate_tags(self, content: str, initial_tags: dict) -> dict:
        """
        第二阶段：使用重模型验证优化标签

        Args:
            content: 文本内容
            initial_tags: 初始标签

        Returns:
            验证后的标签字典
        """
        # 构建验证提示词
        prompt = f"""你是一位资深教育专家，请仔细审核以下内容的标签是否准确。

内容：
{content}

初始标签：
{json.dumps(initial_tags, ensure_ascii=False, indent=2)}

请检查这些标签是否准确合理，如果需要调整请输出修正后的标签。
请严格按照以下JSON格式输出优化后的标签，不要输出其他任何JSON之外的内容：
{{
    "knowledge_points": ["知识点1", "知识点2"],
    "difficulty": "简单/中等/困难",
    "exam_type": "高考/中考/期中/期末/竞赛",
    "ability_type": ["理解", "应用", "分析", "综合运用"],
    "question_type": "选择题/填空题/解答题/证明/计算/推理"
}}

审核要点：
1. 知识点是否准确全面
2. 难度评估是否恰当
3. 考试类型评估是否合理
4. 能力类型是否符合布鲁姆分类
5. 题目类型是否正确
"""

        messages = [
            {"role": "user", "content": prompt}
        ]

        try:
            logger.info(f"        [TaggerService] 调用重模型: {self.settings.LARGE_MODEL}")
            # 使用重模型验证
            response = self.llm_client.chat_completion(
                messages=messages,
                model=self.settings.LARGE_MODEL,
                temperature=0.2,  # 较低温度保证准确性
                max_tokens=1000
            )
            logger.info(f"        [TaggerService] LLM响应长度: {len(response)} 字符")

            # 解析JSON响应
            response_text = response.strip()
            if "```json" in response_text:
                logger.info(f"        [TaggerService] 检测到JSON代码块，正在提取...")
                start = response_text.find("```json") + 7
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            elif "```" in response_text:
                logger.info(f"        [TaggerService] 检测到代码块，正在提取...")
                start = response_text.find("```") + 3
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()

            validated_tags = json.loads(response_text)
            logger.info(f"        [TaggerService] ✓ JSON解析成功")

            # 确保必需字段存在
            required_fields = ["knowledge_points", "difficulty", "exam_type", "ability_type", "question_type"]
            for field in required_fields:
                if field not in validated_tags:
                    validated_tags[field] = initial_tags.get(field, [] if field in ["knowledge_points", "ability_type"] else "未知")

            return validated_tags

        except json.JSONDecodeError as e:
            logger.error(f"        [TaggerService] ✗ 标签验证JSON解析失败: {e}")
            logger.error(f"        [TaggerService] 响应内容: {response[:200]}...")
            raise

        except Exception as e:
            logger.error(f"        [TaggerService] ✗ 标签验证失败: {e}")
            raise


# 单例模式
_tagger_service_instance = None


def get_tagger_service() -> TaggerService:
    """获取标签服务单例"""
    global _tagger_service_instance
    if _tagger_service_instance is None:
        _tagger_service_instance = TaggerService()
    return _tagger_service_instance
