"""
Token计数工具函数
使用tiktoken库来精确计算文本的token数量
"""

import tiktoken
import logging
from typing import List
from functools import lru_cache

# 配置日志
logger = logging.getLogger(__name__)


@lru_cache()
def get_encoding():
    """
    获取tiktoken编码器（缓存以提高性能）

    Returns:
        tiktoken编码器对象
    """
    try:
        logger.info("[TokenCounter] 初始化 tiktoken 编码器...")
        # 使用cl100k_base编码（GPT-4, GPT-3.5-turbo等使用的编码）
        encoding = tiktoken.get_encoding("cl100k_base")
        logger.info("[TokenCounter] ✓ tiktoken 编码器初始化成功")
        return encoding
    except Exception as e:
        logger.error(f"[TokenCounter] 初始化tiktoken编码器失败: {e}")
        raise


def count_tokens(text: str) -> int:
    """
    计算文本的token数量

    Args:
        text: 待计算的文本

    Returns:
        token数量

    Example:
        >>> count_tokens("Hello, world!")
        4
    """
    if not text:
        return 0

    try:
        encoding = get_encoding()
        tokens = encoding.encode(text)
        token_count = len(tokens)
        # logger.debug(f"[TokenCounter] 文本长度: {len(text)} 字符, Token数: {token_count}")
        return token_count

    except Exception as e:
        logger.warning(f"[TokenCounter] 计算token数量失败: {e}，使用粗略估算")
        # 如果tiktoken失败，使用粗略估算（一个token约等于4个字符）
        return len(text) // 4


def split_by_tokens(text: str, max_tokens: int, overlap: int = 0) -> List[str]:
    """
    根据token数量分割文本

    Args:
        text: 待分割的文本
        max_tokens: 每段的最大token数
        overlap: 相邻段落之间的重叠token数（用于保证上下文连续性）

    Returns:
        分割后的文本列表

    Example:
        >>> chunks = split_by_tokens("很长的文本...", max_tokens=100, overlap=10)
        >>> for chunk in chunks:
        ...     print(f"Token数: {count_tokens(chunk)}")
    """
    if not text:
        return []

    if max_tokens <= 0:
        raise ValueError("max_tokens必须大于0")

    if overlap < 0:
        raise ValueError("overlap不能为负数")

    if overlap >= max_tokens:
        raise ValueError("overlap必须小于max_tokens")

    try:
        encoding = get_encoding()

        # 将文本转换为tokens
        tokens = encoding.encode(text)
        total_tokens = len(tokens)

        # 如果文本长度已经小于max_tokens，直接返回
        if total_tokens <= max_tokens:
            return [text]

        chunks = []
        start = 0

        while start < total_tokens:
            # 确定当前段落的结束位置
            end = min(start + max_tokens, total_tokens)

            # 提取当前段落的tokens
            chunk_tokens = tokens[start:end]

            # 解码为文本
            chunk_text = encoding.decode(chunk_tokens)
            chunks.append(chunk_text)

            # 移动到下一段的起始位置（考虑重叠）
            start = end - overlap

            # 避免无限循环
            if start <= 0 and end < total_tokens:
                start = end

        return chunks

    except Exception as e:
        print(f"根据token分割文本失败: {e}")
        # 如果失败，使用字符长度作为近似（粗略估算）
        char_chunk_size = max_tokens * 4  # 假设一个token约等于4个字符
        char_overlap = overlap * 4

        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = min(start + char_chunk_size, text_len)
            chunks.append(text[start:end])
            start = end - char_overlap

            if start <= 0 and end < text_len:
                start = end

        return chunks


def count_messages_tokens(messages: List[dict], model: str = "gpt-3.5-turbo") -> int:
    """
    计算消息列表的总token数（用于对话格式的消息）

    Args:
        messages: 消息列表格式: [{"role": "user", "content": "..."}]
        model: 模型名称（不同模型的计数规则可能不同）

    Returns:
        消息列表的总token数

    Example:
        >>> messages = [
        ...     {"role": "system", "content": "You are a helpful assistant."},
        ...     {"role": "user", "content": "Hello!"}
        ... ]
        >>> count_messages_tokens(messages)
        20
    """
    try:
        encoding = get_encoding()

        # 根据不同模型确定token计数规则
        # 参考: https://github.com/openai/openai-cookbook/blob/main/examples/How_to_count_tokens_with_tiktoken.ipynb
        if model in ["gpt-3.5-turbo-0613", "gpt-3.5-turbo-16k-0613", "gpt-4-0314", "gpt-4-32k-0314", "gpt-4-0613", "gpt-4-32k-0613"]:
            tokens_per_message = 3
            tokens_per_name = 1
        elif model == "gpt-3.5-turbo-0301":
            tokens_per_message = 4
            tokens_per_name = -1
        elif "gpt-3.5-turbo" in model or "gpt-4" in model:
            # 对于其他新模型，使用gpt-3.5-turbo的计数规则
            tokens_per_message = 3
            tokens_per_name = 1
        else:
            # 对于未知模型，使用保守的估算
            tokens_per_message = 3
            tokens_per_name = 1

        num_tokens = 0

        for message in messages:
            num_tokens += tokens_per_message

            for key, value in message.items():
                num_tokens += len(encoding.encode(str(value)))

                if key == "name":
                    num_tokens += tokens_per_name

        # 每个回复都以一个特殊的开始标记开头
        num_tokens += 3

        return num_tokens

    except Exception as e:
        print(f"计算消息token数失败: {e}")
        # 粗略估算：加总所有内容的token数
        total = 0
        for message in messages:
            if "content" in message:
                total += count_tokens(str(message["content"]))
        return total + len(messages) * 4  # 加上消息格式的额外开销


def estimate_cost(num_tokens: int, model: str = "gpt-3.5-turbo", is_completion: bool = False) -> float:
    """
    根据token数量估算成本

    注意：价格会随时间变化，请参考API提供商的最新定价

    Args:
        num_tokens: token数量
        model: 模型名称
        is_completion: 是否为completion tokens（completion价格通常高于prompt价格）

    Returns:
        估算的成本（美元）
    """
    # 价格表（每1000个tokens的美元价格）
    # 警告：价格仅供参考，具体以实际SiliconFlow或其他提供商的定价为准
    pricing = {
        "gpt-3.5-turbo": {
            "prompt": 0.0015,
            "completion": 0.002
        },
        "gpt-4": {
            "prompt": 0.03,
            "completion": 0.06
        },
        "text-embedding-ada-002": {
            "prompt": 0.0001,
            "completion": 0.0001
        }
    }

    # 查找模型定价
    model_pricing = None
    for key in pricing:
        if key in model:
            model_pricing = pricing[key]
            break

    if model_pricing is None:
        # 未知模型，使用默认定价
        model_pricing = pricing["gpt-3.5-turbo"]

    # 计算成本
    price_per_1k = model_pricing["completion"] if is_completion else model_pricing["prompt"]
    cost = (num_tokens / 1000) * price_per_1k

    return cost
