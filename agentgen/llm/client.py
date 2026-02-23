"""
LLM 客户端模块

支持多种国产大模型，提供统一的 API 接口
"""

from __future__ import annotations

import json
import httpx
from typing import Optional, AsyncGenerator, Generator
from dataclasses import dataclass
from enum import Enum


class ModelProvider(Enum):
    """模型提供商"""
    ALIYUN = "aliyun"
    DEEPSEEK = "deepseek"
    ZHIPU = "zhipu"
    KIMI = "kimi"
    MINIMAX = "minimax"
    CUSTOM = "custom"


@dataclass
class LLMConfig:
    """LLM 配置"""
    provider: ModelProvider
    api_key: str
    base_url: str
    model: str
    temperature: float = 0.7
    max_tokens: int = 4096
    timeout: int = 60


@dataclass
class Message:
    """消息"""
    role: str  # system, user, assistant
    content: str


@dataclass
class LLMResponse:
    """LLM 响应"""
    content: str
    model: str
    usage: dict
    finish_reason: str


class LLMClient:
    """
    LLM 客户端
    
    支持多种国产大模型，提供统一的 API 接口
    """
    
    # 各提供商的默认配置
    PROVIDER_CONFIGS = {
        ModelProvider.ALIYUN: {
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "default_model": "qwen-plus",
        },
        ModelProvider.DEEPSEEK: {
            "base_url": "https://api.deepseek.com",
            "default_model": "deepseek-chat",
        },
        ModelProvider.ZHIPU: {
            "base_url": "https://open.bigmodel.cn/api/paas/v4",
            "default_model": "glm-4",
        },
        ModelProvider.KIMI: {
            "base_url": "https://api.moonshot.cn/v1",
            "default_model": "moonshot-v1-32k",
        },
        ModelProvider.MINIMAX: {
            "base_url": "https://api.minimax.chat/v1",
            "default_model": "abab6.5-chat",
        },
    }
    
    def __init__(self, config: LLMConfig):
        """
        初始化客户端
        
        Args:
            config: LLM 配置
        """
        self.config = config
        self.client = httpx.Client(timeout=config.timeout)
    
    @classmethod
    def create(
        cls,
        provider: str,
        api_key: str,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        **kwargs
    ) -> LLMClient:
        """
        创建客户端实例
        
        Args:
            provider: 提供商名称
            api_key: API Key
            base_url: API Base URL（可选，会自动使用默认值）
            model: 模型名称（可选，会自动使用默认值）
            **kwargs: 其他配置参数
            
        Returns:
            LLMClient 实例
        """
        provider_enum = ModelProvider(provider)
        
        # 获取默认配置
        default_config = cls.PROVIDER_CONFIGS.get(provider_enum, {})
        
        config = LLMConfig(
            provider=provider_enum,
            api_key=api_key,
            base_url=base_url or default_config.get("base_url", ""),
            model=model or default_config.get("default_model", "unknown"),
            temperature=kwargs.get("temperature", 0.7),
            max_tokens=kwargs.get("max_tokens", 4096),
            timeout=kwargs.get("timeout", 60),
        )
        
        return cls(config)
    
    def chat(
        self,
        messages: list[Message | dict],
        stream: bool = False,
    ) -> LLMResponse | Generator[str, None, None]:
        """
        发送聊天请求
        
        Args:
            messages: 消息列表
            stream: 是否流式输出
            
        Returns:
            LLMResponse 或 生成器
        """
        # 转换消息格式
        formatted_messages = [
            msg if isinstance(msg, dict) else {"role": msg.role, "content": msg.content}
            for msg in messages
        ]
        
        # 构建请求体
        payload = {
            "model": self.config.model,
            "messages": formatted_messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
            "stream": stream,
        }
        
        # 设置请求头
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.config.api_key}",
        }
        
        # 特殊处理 MiniMax
        if self.config.provider == ModelProvider.MINIMAX:
            headers["Authorization"] = f"Bearer {self.config.api_key}"
        
        try:
            if stream:
                return self._stream_chat(payload, headers)
            else:
                return self._sync_chat(payload, headers)
        except httpx.HTTPError as e:
            raise LLMError(f"请求失败：{str(e)}")
    
    def _sync_chat(self, payload: dict, headers: dict) -> LLMResponse:
        """同步聊天请求"""
        response = self.client.post(
            f"{self.config.base_url}/chat/completions",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        
        data = response.json()
        choice = data["choices"][0]
        
        return LLMResponse(
            content=choice["message"]["content"],
            model=data.get("model", self.config.model),
            usage=data.get("usage", {}),
            finish_reason=choice.get("finish_reason", "stop"),
        )
    
    def _stream_chat(self, payload: dict, headers: dict) -> Generator[str, None, None]:
        """流式聊天请求"""
        with self.client.stream(
            "POST",
            f"{self.config.base_url}/chat/completions",
            headers=headers,
            json=payload,
        ) as response:
            response.raise_for_status()
            
            for line in response.iter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    if data.strip() == "[DONE]":
                        break
                    
                    try:
                        chunk = json.loads(data)
                        if chunk["choices"]:
                            content = chunk["choices"][0]["delta"].get("content", "")
                            if content:
                                yield content
                    except json.JSONDecodeError:
                        continue
    
    def chat_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        stream: bool = False,
    ) -> LLMResponse | Generator[str, None, None]:
        """
        简化的聊天接口
        
        Args:
            system_prompt: 系统提示词
            user_prompt: 用户输入
            stream: 是否流式输出
            
        Returns:
            LLMResponse 或 生成器
        """
        messages = [
            Message(role="system", content=system_prompt),
            Message(role="user", content=user_prompt),
        ]
        return self.chat(messages, stream)
    
    def close(self):
        """关闭客户端"""
        self.client.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class LLMError(Exception):
    """LLM 错误"""
    pass


# 便捷函数

def create_client(
    provider: str,
    api_key: str,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
    **kwargs
) -> LLMClient:
    """
    创建 LLM 客户端
    
    Args:
        provider: 提供商名称 (aliyun/deepseek/zhipu/kimi/minimax)
        api_key: API Key
        base_url: API Base URL（可选）
        model: 模型名称（可选）
        **kwargs: 其他配置参数
    
    Returns:
        LLMClient 实例
    
    示例:
        >>> client = create_client("aliyun", "your-api-key", model="qwen-plus")
        >>> response = client.chat_completion("你是一个助手", "你好")
        >>> print(response.content)
    """
    return LLMClient.create(provider, api_key, base_url, model, **kwargs)


def quick_chat(
    provider: str,
    api_key: str,
    user_prompt: str,
    system_prompt: str = "你是一个有用的 AI 助手。",
    model: Optional[str] = None,
    **kwargs
) -> str:
    """
    快速聊天
    
    Args:
        provider: 提供商名称
        api_key: API Key
        user_prompt: 用户输入
        system_prompt: 系统提示词
        model: 模型名称
        **kwargs: 其他配置参数
    
    Returns:
        AI 回复内容
    
    示例:
        >>> response = quick_chat("aliyun", "api-key", "如何学习 Python？")
        >>> print(response)
    """
    client = create_client(provider, api_key, model=model, **kwargs)
    response = client.chat_completion(system_prompt, user_prompt)
    return response.content
