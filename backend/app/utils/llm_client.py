"""
BigModel LLM客户端封装
使用OpenAI SDK调用BigModel API完成对话生成
"""

from openai import OpenAI
from typing import List, Dict, Any, Optional, Generator
from functools import lru_cache
from app.config import get_settings
import requests


class LLMClient:
    """LLM大语言模型客户端类"""

    _instance = None
    _client: OpenAI = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def connect(self):
        """连接并初始化BigModel API"""
        if self._client is None:
            settings = get_settings()
            self._client = OpenAI(
                api_key=settings.BIGMODEL_API_KEY,
                base_url=settings.BIGMODEL_BASE_URL,
                timeout=6000.0
            )
            print(f"已初始化BigModel客户端连接: {settings.BIGMODEL_BASE_URL}")

    def get_client(self) -> OpenAI:
        """获取OpenAI客户端"""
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
        普通对话补全

        Args:
            messages: 消息列表格式: [{"role": "user", "content": "..."}]
            model: 模型名称，默认使用LIGHT_MODEL
            temperature: 温度参数，控制随机性
            max_tokens: 最大token数量
            **kwargs: 其他参数，将传递给OpenAI API

        Returns:
            模型生成的回复
        """
        settings = get_settings()
        client = self.get_client()

        # 如果没有指定模型，使用配置中的轻量模型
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

            # 提取回复内容
            content = response.choices[0].message.content
            return content

        except Exception as e:
            print(f"LLM普通对话补全失败: {e}")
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
        流式对话补全

        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大token数量
            **kwargs: 其他参数

        Yields:
            字符串形式的回复片段
        """
        settings = get_settings()
        client = self.get_client()

        # 如果没有指定模型，使用配置中的轻量模型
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

            # 逐个产出内容片段
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            print(f"LLM流式对话补全失败: {e}")
            raise

    def get_embedding(
        self,
        text: str,
        model: Optional[str] = None
    ) -> List[float]:
        """
        将文本转换为嵌入向量

        Args:
            text: 待嵌入的文本
            model: 嵌入模型名称，默认使用EMBEDDING_MODEL

        Returns:
            嵌入向量列表
        """
        settings = get_settings()
        client = self.get_client()

        # 如果没有指定模型，使用配置中的嵌入模型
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
            print(f"获取嵌入向量失败: {e}")
            raise

    def get_embeddings_batch(
        self,
        texts: List[str],
        model: Optional[str] = None,
        batch_size: int = 10
    ) -> List[List[float]]:
        """
        批量将文本转换为嵌入向量

        Args:
            texts: 待嵌入的文本列表
            model: 嵌入模型名称
            batch_size: 每批处理的文本数

        Returns:
            嵌入向量列表的列表
        """
        settings = get_settings()
        client = self.get_client()

        # 如果没有指定模型，使用配置中的嵌入模型
        if model is None:
            model = settings.EMBEDDING_MODEL

        try:
            embeddings = []
            # 分批处理文本避免超时
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                response = client.embeddings.create(
                    model=model,
                    input=batch
                )
                embeddings.extend([item.embedding for item in response.data])

            return embeddings

        except Exception as e:
            print(f"批量获取嵌入向量失败: {e}")
            raise

    def rerank(
        self,
        query: str,
        documents: List[str],
        model: Optional[str] = None,
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        使用 Reranker 模型对文档进行重排序

        Args:
            query: 查询文本
            documents: 待重排序的文档列表
            model: 重排序模型名称，默认使用 RERANK_MODEL
            top_k: 返回前 k 个结果，None 则返回全部

        Returns:
            重排序后的结果列表，每个元素包含:
            {
                'index': 原始索引,
                'document': 文档内容,
                'relevance_score': 相关性分数
            }
        """
        settings = get_settings()

        # 如果没有指定模型，使用配置中的重排序模型
        if model is None:
            model = settings.RERANK_MODEL

        try:
            # BigModel Rerank API 调用
            rerank_url = f"{settings.BIGMODEL_BASE_URL}/rerank"

            payload = {
                "model": model,
                "query": query,
                "documents": documents,
                "return_documents": True
            }

            if top_k:
                payload["top_n"] = top_k

            headers = {
                "Authorization": f"Bearer {settings.BIGMODEL_API_KEY}",
                "Content-Type": "application/json"
            }

            response = requests.post(rerank_url, json=payload, headers=headers)
            response.raise_for_status()

            # 解析结果
            results = response.json()

            if "results" in results:
                # Normalize the results: extract text from document if it's a dict
                normalized_results = []
                for result in results["results"]:
                    normalized_result = {
                        "index": result.get("index", 0),
                        "relevance_score": result.get("relevance_score", 0)
                    }

                    # Extract document text
                    doc = result.get("document", "")
                    if isinstance(doc, dict) and "text" in doc:
                        normalized_result["document"] = doc["text"]
                    else:
                        normalized_result["document"] = doc

                    normalized_results.append(normalized_result)

                return normalized_results
            else:
                # 降级处理
                print(f"Rerank API 返回格式异常: {results}")
                return [
                    {
                        "index": i,
                        "document": doc,
                        "relevance_score": 0.5
                    }
                    for i, doc in enumerate(documents)
                ]

        except Exception as e:
            print(f"Rerank 调用失败: {e}")
            # 降级：返回原始顺序
            return [
                {
                    "index": i,
                    "document": doc,
                    "relevance_score": 0.5
                }
                for i, doc in enumerate(documents)
            ]


@lru_cache()
def get_llm_client() -> LLMClient:
    """获取LLM客户端封装实例"""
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
    便捷函数：普通对话

    Args:
        messages: 消息列表
        model: 模型名称
        temperature: 温度参数
        max_tokens: 最大token数量
        stream: 是否使用流式输出
        **kwargs: 其他参数

    Returns:
        如果stream=False，返回完整的回复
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
    便捷函数：嵌入向量获取

    Args:
        text: 待嵌入的文本
        model: 模型名称

    Returns:
        嵌入向量
    """
    client = get_llm_client()
    return client.get_embedding(text=text, model=model)