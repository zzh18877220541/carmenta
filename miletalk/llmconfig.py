"""
LangChain LLM 配置文件

LangChain 核心概念：
1. ChatOpenAI - LangChain 提供的 OpenAI 兼容接口
2. 支持自定义 base_url，完美适配你的中转站
3. 统一的接口，方便切换不同模型
4. 支持 KVCache 优化：静态提示词作为 system message 被缓存
"""

from __future__ import annotations
from pathlib import Path
from dotenv import load_dotenv
import os
import re
from typing import Tuple

# LangChain 导入
# ChatOpenAI 是 LangChain 对 OpenAI API 的封装
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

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
    "director": "GEMINI",       # 导演智能体（判断阶段）
    "screenwriter": "DEEPSEEK",   # 编剧智能体（生成剧本）
    "topic_selector": "DEEPSEEK", # 话题选择智能体（选择话题）
    "time_scheduler": "DEEPSEEK", # 时间调度智能体（填充时间）
    "manager": "CLAUDE",        # 记忆管理智能体
    "recaller": "CLAUDE",       # 回忆智能体（筛选记忆）
    "profile": "DEEPSEEK",        # 用户档案生成智能体
    "navigator": "DEEPSEEK",      # 导航智能体（提取目的地、回溯记录）
    "scenario_validator": "DEEPSEEK",  # 场景验证智能体
    "reviewer": "GEMINI3_PRO",    # 审核智能体（评审记忆调用质量）
    "answer_checker": "DEEPSEEK",     # Answer判断智能体（判断是否使用了记忆）
    "world_knowledge": "GEMINI",    # 世界知识智能体（生成工具返回值）
}

# 快速切换：取消注释下面的行，可以一键将所有 Agent 切换到同一模型
# AGENT_MODELS = {k: "DEEPSEEK" for k in AGENT_MODELS}
# AGENT_MODELS = {k: "CLAUDE" for k in AGENT_MODELS}
# AGENT_MODELS = {k: "GROK" for k in AGENT_MODELS}
# AGENT_MODELS = {k: "GEMINI" for k in AGENT_MODELS}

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
    "topic_selector": 0.7, # 话题选择智能体 - 平衡，需要一定随机性
    "time_scheduler": 0.5, # 时间调度智能体 - 中低，需要稳定但有一定随机性
    "manager": 0.3,        # 记忆管理智能体 - 低，判断需要稳定
    "recaller": 0.3,       # 回忆智能体 - 低，筛选需要稳定
    "profile": 0.7,        # 用户档案生成智能体 - 平衡
    "navigator": 0.3,      # 导航智能体 - 低，提取和回溯需要稳定
    "scenario_validator": 0.3,  # 场景验证智能体 - 低，判断需要稳定
    "reviewer": 0.3,       # 审核智能体 - 低，评审需要稳定客观
    "answer_checker": 0.1,     # Answer判断智能体 - 极低，需要稳定一致
    "world_knowledge": 0.7,    # 世界知识智能体 - 平衡，生成多样化的模拟数据
}

# 快速切换：取消注释下面的行，可以一键将所有 Agent 设为相同 temperature
# AGENT_TEMPERATURES = {k: 0.7 for k in AGENT_TEMPERATURES}
# ============================================================


# ============================================================
# 🚀 KVCache 优化：Prompt 拆分加载器
# ============================================================
# 将提示词拆分为 system（静态/可缓存）和 human（动态/变量）两部分
# 这样 API 可以缓存 system message，减少重复计算

# 分隔标记：提示词中 "## 输入信息" 或 "## 输入变量" 之后的内容作为 human message
PROMPT_SPLIT_MARKERS = [
    r"^##\s*输入信息\s*$",
    r"^##\s*输入变量\s*$",
    r"^##\s*Input\s*$",
]


def split_prompt_for_kvcache(prompt_content: str) -> Tuple[str, str]:
    """
    将提示词拆分为 system 和 human 两部分，支持 KVCache 优化
    
    Args:
        prompt_content: 完整的提示词内容
        
    Returns:
        (system_prompt, human_prompt) 元组
        - system_prompt: 静态规则部分，会被 API 缓存
        - human_prompt: 动态变量部分，每次调用都会变化
    """
    lines = prompt_content.split('\n')
    split_index = -1
    
    # 查找分隔标记
    for i, line in enumerate(lines):
        for marker in PROMPT_SPLIT_MARKERS:
            if re.match(marker, line.strip(), re.IGNORECASE):
                split_index = i
                break
        if split_index >= 0:
            break
    
    if split_index >= 0:
        # 找到分隔标记，拆分为两部分
        system_prompt = '\n'.join(lines[:split_index]).strip()
        human_prompt = '\n'.join(lines[split_index:]).strip()
    else:
        # 未找到分隔标记，整体作为 system message
        system_prompt = prompt_content.strip()
        human_prompt = ""
    
    return system_prompt, human_prompt


def create_kvcache_prompt(prompt_content: str) -> ChatPromptTemplate:
    """
    创建支持 KVCache 优化的 ChatPromptTemplate
    
    将提示词拆分为 system 和 human 消息：
    - system: 静态规则（会被 API 缓存）
    - human: 动态变量（每次调用变化）
    
    Args:
        prompt_content: 完整的提示词内容
        
    Returns:
        ChatPromptTemplate 对象
    """
    system_prompt, human_prompt = split_prompt_for_kvcache(prompt_content)
    
    if human_prompt:
        # 有动态部分，使用 system + human 消息
        return ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", human_prompt),
        ])
    else:
        # 没有动态部分（如 profile_generator），整体作为 human message
        return ChatPromptTemplate.from_messages([
            ("human", system_prompt),
        ])


def load_prompt_with_kvcache(prompt_path: Path) -> ChatPromptTemplate:
    """
    从文件加载提示词并创建支持 KVCache 的 ChatPromptTemplate
    
    Args:
        prompt_path: 提示词文件路径
        
    Returns:
        ChatPromptTemplate 对象
    """
    with open(prompt_path, 'r', encoding='utf-8') as f:
        content = f.read()
    return create_kvcache_prompt(content)


def get_agent_model(agent_name: str) -> str:
    """获取指定 Agent 应使用的模型 provider"""
    return AGENT_MODELS.get(agent_name, "DEEPSEEK")


def get_agent_temperature(agent_name: str) -> float:
    """获取指定 Agent 应使用的 temperature"""
    return AGENT_TEMPERATURES.get(agent_name, 0.7)


def get_llm(provider: str = "DEEPSEEK", temperature: float = 0.7, max_tokens: int = 8192, other_kwargs: dict = {}, max_retries: int = 3):
    """
    获取 LangChain LLM 实例
    
    Args:
        provider: 模型提供商 (DEEPSEEK, CLAUDE, GPT4 等)
        temperature: 温度参数
        max_tokens: 最大生成 token 数
        other_kwargs: 其他参数
        max_retries: 网络错误时的最大重试次数（默认 3 次）
    """
    
    # 从环境变量读取配置
    api_key = os.getenv(f"API_KEY")
    base_url = os.getenv("BASE_URL")  # 你的中转站地址
    model = os.getenv(provider)
    
    if not api_key or not base_url or not model:
        raise ValueError(f"环境变量配置不完整: provider={provider}, api_key={bool(api_key)}, base_url={base_url}, model={model}")
    
    # 创建 LangChain LLM 实例
    # 关键：base_url 参数让你可以使用任何 OpenAI 兼容的 API
    # max_retries: 自动重试网络错误
    return ChatOpenAI(
        model=model,
        api_key=api_key,
        base_url=base_url,  # 你的中转站地址
        temperature=temperature,
        max_completion_tokens=max_tokens, 
        model_kwargs=other_kwargs,
        max_retries=max_retries,  # 网络错误自动重试
        timeout=120,  # 超时时间 120 秒
    )