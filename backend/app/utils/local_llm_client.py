"""
本地 LLM 客户端 - 使用 Ollama
完全免费开源，无 API 调用成本
"""

import requests
import json
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class LocalLLMClient:
    """
    本地 LLM 客户端（基于 Ollama）

    支持的开源模型：
    - qwen2.5:14b - 推荐（效果最好）
    - qwen2.5:7b - 轻量（速度快）
    - llama3.1:8b - 备选
    """

    def __init__(self, base_url: str = "http://localhost:11434"):
        """
        初始化本地 LLM 客户端

        Args:
            base_url: Ollama 服务地址
        """
        self.base_url = base_url
        self.light_model = "qwen2.5:7b"
        self.large_model = "qwen2.5:14b"
        self._check_connection()

    def _check_connection(self):
        """检查 Ollama 服务是否运行"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            if response.status_code == 200:
                logger.info(f"✓ Ollama 服务连接成功: {self.base_url}")
                models = response.json().get('models', [])
                model_names = [m['name'] for m in models]
                logger.info(f"可用模型: {model_names}")
            else:
                logger.warning(f"⚠️ Ollama 服务响应异常: {response.status_code}")
        except Exception as e:
            logger.error(f"✗ 无法连接到 Ollama 服务: {e}")
            logger.error("请确保 Ollama 已安装并运行: ollama serve")
            raise ConnectionError(
                "Ollama 服务未运行。请先安装并启动 Ollama:\n"
                "1. 安装: curl -fsSL https://ollama.com/install.sh | sh\n"
                "2. 启动: ollama serve\n"
                "3. 拉取模型: ollama pull qwen2.5:7b"
            )

    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        对话补全

        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            model: 模型名称（None 则使用 light_model）
            temperature: 温度参数
            max_tokens: 最大 token 数

        Returns:
            模型回复
        """
        if model is None:
            model = self.light_model

        # 转换为 Ollama 格式
        prompt = self._messages_to_prompt(messages)

        try:
            logger.debug(f"调用本地 LLM: {model}")

            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "temperature": temperature,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens if max_tokens else 4096
                    }
                },
                timeout=120  # 本地模型可能需要较长时间
            )

            response.raise_for_status()
            result = response.json()

            reply = result.get("response", "")
            logger.debug(f"本地 LLM 回复长度: {len(reply)} 字符")

            return reply

        except requests.exceptions.Timeout:
            logger.error("本地 LLM 请求超时")
            raise TimeoutError("本地模型响应超时，请检查模型是否正确加载")

        except Exception as e:
            logger.error(f"本地 LLM 调用失败: {e}")
            raise

    def stream_completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ):
        """
        流式对话补全

        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大 token 数

        Yields:
            字符串片段
        """
        if model is None:
            model = self.light_model

        prompt = self._messages_to_prompt(messages)

        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "temperature": temperature,
                    "stream": True,
                    "options": {
                        "num_predict": max_tokens if max_tokens else 4096
                    }
                },
                stream=True,
                timeout=120
            )

            response.raise_for_status()

            for line in response.iter_lines():
                if line:
                    chunk = json.loads(line)
                    if "response" in chunk:
                        yield chunk["response"]

        except Exception as e:
            logger.error(f"本地 LLM 流式调用失败: {e}")
            raise

    def _messages_to_prompt(self, messages: List[Dict[str, str]]) -> str:
        """
        转换消息格式为 Ollama prompt

        Args:
            messages: OpenAI 格式的消息列表

        Returns:
            Ollama 格式的 prompt
        """
        prompt_parts = []

        for msg in messages:
            role = msg.get("role", "")
            content = msg.get("content", "")

            if role == "system":
                prompt_parts.append(f"System: {content}\n")
            elif role == "user":
                prompt_parts.append(f"User: {content}\n")
            elif role == "assistant":
                prompt_parts.append(f"Assistant: {content}\n")

        # 添加最终的助手提示
        prompt_parts.append("Assistant: ")

        return "\n".join(prompt_parts)


def test_local_llm():
    """测试本地 LLM"""
    print("测试本地 LLM 客户端...")

    try:
        client = LocalLLMClient()

        # 测试对话
        messages = [
            {
                "role": "system",
                "content": "你是一个物理知识点匹配专家。"
            },
            {
                "role": "user",
                "content": "请列举光电效应相关的物理知识点。"
            }
        ]

        print("\n发送测试请求...")
        response = client.chat_completion(messages, temperature=0.1)

        print("\n回复:")
        print(response)
        print("\n✓ 测试成功！")

    except Exception as e:
        print(f"\n✗ 测试失败: {e}")


if __name__ == "__main__":
    test_local_llm()
