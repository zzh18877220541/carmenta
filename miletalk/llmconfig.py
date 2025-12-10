"""
LangChain LLM 配置文件

LangChain 核心概念：
1. ChatOpenAI - LangChain 提供的 OpenAI 兼容接口
2. 支持自定义 base_url，完美适配你的中转站
3. 统一的接口，方便切换不同模型
"""

from __future__ import annotations
from pathlib import Path
from dotenv import load_dotenv
import os

# LangChain 导入
# ChatOpenAI 是 LangChain 对 OpenAI API 的封装
from langchain_openai import ChatOpenAI

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=False)


def get_llm(provider: str = "DEEPSEEK", temperature: float = 0.7, max_tokens: int = 8192, other_kwargs: dict = {}):
    """
    获取 LangChain LLM 实例
    """
    
    # 从环境变量读取配置
    api_key = os.getenv(f"API_KEY")
    base_url = os.getenv("BASE_URL")  # 你的中转站地址
    model = os.getenv(provider)
    
    if not api_key or not base_url or not model:
        raise ValueError(f"环境变量配置不完整: provider={provider}, api_key={bool(api_key)}, base_url={base_url}, model={model}")
    
    # 创建 LangChain LLM 实例
    # 关键：base_url 参数让你可以使用任何 OpenAI 兼容的 API
    return ChatOpenAI(
        model=model,
        api_key=api_key,
        base_url=base_url,  # 你的中转站地址
        temperature=temperature,
        max_completion_tokens=max_tokens, 
        model_kwargs=other_kwargs
    )