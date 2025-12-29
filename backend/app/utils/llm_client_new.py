"""
SiliconFlow LLM客户端封装
使用OpenAI SDK与SiliconFlow API进行交互
"""

from openai import OpenAI
from typing import List, Dict, Any, Optional, Generator
from functools import lru_cache
from app.config import get_settings


class LLMClient:
    """LLM客户端封装类"""

    _instance = None
    _client: OpenAI = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        """连接到SiliconFlow API"""
        if self._client is None:
            settings = get_settings()
            self._client = OpenAI(
                api_key=settings.SILICONFLOW_API_KEY,
                base_url=settings.SILICONFLOW_BASE_URL
            )
            print(f"✓ SiliconFlow客户端已连接: {settings.SILICONFLOW_BASE_URL}")

    def get_client(self) -> OpenAI:
        """获取OpenAI客户端实例"""
        if self._client is None:
            self.connect()
        return self._client

    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        聊天补全接口

        Args:
            messages: 消息列表，格式为 [{"role": "user", "content": "..."}]
            model: 模型名称，默认使用配置中的LIGHT_MODEL
            temperature: 温度参数，控制随机性
            max_tokens: 最大生成token数
            **kwargs: 其他参数传递给OpenAI API

        Returns:
            生成的文本内容
        """
        settings = get_settings()
        client = self.get_client()

        # 如果没有指定模型，使用默认的轻量模型
        if model is None:
            model = settings.LIGHT_MODEL

        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs
            )

            # 提取生成的内容
            content = response.choices[0].message.content
            return content

        except Exception as e:
            print(f"✗ LLM聊天补全失败: {e}")
            raise

    def stream_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> Generator[str, None, None]:
        """
        流式聊天补全接口

        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大生成token数
            **kwargs: 其他参数

        Yields:
            逐块生成的文本内容
        """
        settings = get_settings()
        client = self.get_client()

        # 如果没有指定模型，使用默认的轻量模型
        if model is None:
            model = settings.LIGHT_MODEL

        try:
            stream = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True,
                **kwargs
            )

            # 逐块返回生成的内容
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            print(f"✗ LLM流式补全失败: {e}")
            raise

    def get_embedding(
        self,
        text: str,
        model: Optional[str] = None
    ) -> List[float]:
        """
        获取文本的嵌入向量

        Args:
            text: 输入文本
            model: 嵌入模型名称，默认使用配置中的EMBEDDING_MODEL

        Returns:
            嵌入向量列表
        """
        settings = get_settings()
        client = self.get_client()

        # 如果没有指定模型，使用默认的嵌入模型
        if model is None:
            model = settings.EMBEDDING_MODEL

        try:
            response = client.embeddings.create(
                model=model,
                input=text
            )

            # 提取嵌入向量
            embedding = response.data[0].embedding
            return embedding

        except Exception as e:
            print(f"✗ 获取嵌入向量失败: {e}")
            raise

    def get_embeddings_batch(
        self,
        texts: List[str],
        model: Optional[str] = None
    ) -> List[List[float]]:
        """
        批量获取文本的嵌入向量

        Args:
            texts: 输入文本列表
            model: 嵌入模型名称

        Returns:
            嵌入向量列表的列表
        """
        settings = get_settings()
        client = self.get_client()

        # 如果没有指定模型，使用默认的嵌入模型
        if model is None:
            model = settings.EMBEDDING_MODEL

        try:
            response = client.embeddings.create(
                model=model,
                input=texts
            )

            # 提取所有嵌入向量
            embeddings = [item.embedding for item in response.data]
            return embeddings

        except Exception as e:
            print(f"✗ 批量获取嵌入向量失败: {e}")
            raise


@lru_cache()
def get_llm_client() -> LLMClient:
    """获取LLM客户端单例"""
    return LLMClient()


def chat(
    messages: List[Dict[str, str]],
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
    stream: bool = False,
    **kwargs
):
    """
    便捷的聊天接口

    Args:
        messages: 消息列表
        model: 模型名称
        temperature: 温度参数
        max_tokens: 最大token数
        stream: 是否使用流式输出
        **kwargs: 其他参数

    Returns:
        如果stream=False，返回完整文本
        如果stream=True，返回生成器
    """
    client = get_llm_client()

    if stream:
        return client.stream_completion(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )
    else:
        return client.chat_completion(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )


def get_embedding(text: str, model: Optional[str] = None) -> List[float]:
    """
    便捷的嵌入向量获取接口

    Args:
        text: 输入文本
        model: 模型名称

    Returns:
        嵌入向量
    """
    client = get_llm_client()
    return client.get_embedding(text=text, model=model)
