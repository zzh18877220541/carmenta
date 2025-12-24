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


# ============================================================
# 🎯 一键修改所有 Agent 模型配置
# ============================================================
# 在这里统一配置每个 Agent 使用的模型
# 可选值: "DEEPSEEK", "CLAUDE", "GPT4" 等（需在 .env 中配置对应模型名）

AGENT_MODELS = {
    "user": "CLAUDE",           # 用户智能体
    "assistant": "CLAUDE",      # 助手智能体
    "director": "CLAUDE",       # 导演智能体（判断阶段）
    "screenwriter": "DEEPSEEK",   # 编剧智能体（生成剧本）
    "time_scheduler": "DEEPSEEK", # 时间调度智能体（填充时间）
    "manager": "CLAUDE",        # 记忆管理智能体
    "recaller": "CLAUDE",       # 回忆智能体（筛选记忆）
    "profile": "DEEPSEEK",        # 用户档案生成智能体
}

# 快速切换：取消注释下面的行，可以一键将所有 Agent 切换到同一模型
# AGENT_MODELS = {k: "DEEPSEEK" for k in AGENT_MODELS}
# AGENT_MODELS = {k: "CLAUDE" for k in AGENT_MODELS}
#AGENT_MODELS = {k: "GROK" for k in AGENT_MODELS}

# ============================================================
# 🌡️ 一键修改所有 Agent 的 Temperature
# ============================================================
# Temperature 控制输出的随机性：
#   - 0.0-0.3: 更确定、更一致（适合判断类任务）
#   - 0.5-0.7: 平衡（默认）
#   - 0.8-1.0: 更有创意、更多样（适合生成类任务）

AGENT_TEMPERATURES = {
    "user": 0.8,           # 用户智能体 - 稍高，模拟真实用户的多样性
    "assistant": 0.7,      # 助手智能体 - 平衡
    "director": 0.3,       # 导演智能体 - 低，判断需要稳定
    "screenwriter": 0.7,   # 编剧智能体 - 平衡
    "time_scheduler": 0.5, # 时间调度智能体 - 中低，需要稳定但有一定随机性
    "manager": 0.3,        # 记忆管理智能体 - 低，判断需要稳定
    "recaller": 0.3,       # 回忆智能体 - 低，筛选需要稳定
    "profile": 0.7,        # 用户档案生成智能体 - 平衡
}

# 快速切换：取消注释下面的行，可以一键将所有 Agent 设为相同 temperature
# AGENT_TEMPERATURES = {k: 0.7 for k in AGENT_TEMPERATURES}
# ============================================================


def get_agent_model(agent_name: str) -> str:
    """获取指定 Agent 应使用的模型 provider"""
    return AGENT_MODELS.get(agent_name, "DEEPSEEK")


def get_agent_temperature(agent_name: str) -> float:
    """获取指定 Agent 应使用的 temperature"""
    return AGENT_TEMPERATURES.get(agent_name, 0.7)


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