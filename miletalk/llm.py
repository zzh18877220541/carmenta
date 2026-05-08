"""
LLM 工厂模块

提供 LLM 实例创建和提示词加载功能：
- get_llm(): 创建 LangChain LLM 实例
- load_prompt_with_kvcache(): 加载支持 KVCache 的提示词
"""
from __future__ import annotations
import os
import re
from pathlib import Path
from typing import Any, Optional, Tuple

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from miletalk.llm_center import build_llm_center_chat_model


# ============================================================
# KVCache 优化：Prompt 拆分
# ============================================================

# 分隔标记：提示词中这些标记之后的内容作为 human message
PROMPT_SPLIT_MARKERS = [
    r"^##\s*输入信息\s*$",
    r"^##\s*输入变量\s*$",
    r"^##\s*Input\s*$",
]


def split_prompt_for_kvcache(prompt_content: str) -> Tuple[str, str]:
    """
    将提示词拆分为 system 和 human 两部分，支持 KVCache 优化
    
    Returns:
        (system_prompt, human_prompt) 元组
    """
    lines = prompt_content.split('\n')
    split_index = -1
    
    for i, line in enumerate(lines):
        for marker in PROMPT_SPLIT_MARKERS:
            if re.match(marker, line.strip(), re.IGNORECASE):
                split_index = i
                break
        if split_index >= 0:
            break
    
    if split_index >= 0:
        system_prompt = '\n'.join(lines[:split_index]).strip()
        human_prompt = '\n'.join(lines[split_index:]).strip()
    else:
        system_prompt = prompt_content.strip()
        human_prompt = ""
    
    return system_prompt, human_prompt


def create_kvcache_prompt(prompt_content: str) -> ChatPromptTemplate:
    """创建支持 KVCache 优化的 ChatPromptTemplate"""
    system_prompt, human_prompt = split_prompt_for_kvcache(prompt_content)
    
    if human_prompt:
        return ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", human_prompt),
        ])
    else:
        return ChatPromptTemplate.from_messages([
            ("human", system_prompt),
        ])


def load_prompt_with_kvcache(prompt_path: Path) -> ChatPromptTemplate:
    """从文件加载提示词并创建支持 KVCache 的 ChatPromptTemplate"""
    with open(prompt_path, 'r', encoding='utf-8') as f:
        content = f.read()
    return create_kvcache_prompt(content)


# ============================================================
# LLM 工厂函数
# ============================================================

def get_llm(
    provider: str = None,
    temperature: float = None,
    max_tokens: int = None,
    other_kwargs: Optional[dict[str, Any]] = None,
    max_retries: int = None
) -> ChatOpenAI:
    """
    获取 LangChain LLM 实例
    
    Args:
        provider: 模型提供商 (DEEPSEEK, CLAUDE, GPT4 等)，默认从配置读取
        temperature: 温度参数，默认从配置读取
        max_tokens: 最大生成 token 数，默认从配置读取
        other_kwargs: 其他参数
        max_retries: 网络错误时的最大重试次数，默认从配置读取
    """
    from miletalk.configs import (
        DEFAULT_PROVIDER, DEFAULT_TEMPERATURE,
        DEFAULT_MAX_TOKENS, DEFAULT_MAX_RETRIES, DEFAULT_LLM_TIMEOUT,
    )
    
    provider = provider or DEFAULT_PROVIDER
    temperature = temperature if temperature is not None else DEFAULT_TEMPERATURE
    max_tokens = max_tokens if max_tokens is not None else DEFAULT_MAX_TOKENS
    max_retries = max_retries if max_retries is not None else DEFAULT_MAX_RETRIES
    model_kwargs = other_kwargs or {}
    
    fallback_api_key = os.getenv("API_KEY")
    fallback_base_url = os.getenv("BASE_URL")
    model = os.getenv(provider) or os.getenv(provider.upper())
    
    if not fallback_api_key or not fallback_base_url or not model:
        raise ValueError(
            f"环境变量配置不完整: provider={provider}, "
            f"api_key={bool(fallback_api_key)}, base_url={fallback_base_url}, model={model}"
        )

    fallback_llm = ChatOpenAI(
        model=model,
        api_key=fallback_api_key,
        base_url=fallback_base_url,
        temperature=temperature,
        max_completion_tokens=max_tokens,
        model_kwargs=model_kwargs,
        max_retries=max_retries,
        timeout=DEFAULT_LLM_TIMEOUT,
    )

    center_llm = build_llm_center_chat_model(
        provider=provider,
        fallback_model=model,
        fallback_llm=fallback_llm,
        temperature=temperature,
        model_kwargs=model_kwargs,
        max_tokens=max_tokens,
        max_retries=max_retries,
        timeout=DEFAULT_LLM_TIMEOUT,
    )
    return center_llm or fallback_llm
