"""
配置模块

包含：
- settings: 全局配置（路径、颜色、开关等）
- llm: LLM 配置（模型、温度、API等）

使用方式：
    from miletalk.config import colorize, get_prompts_dir
    from miletalk.config import get_llm, get_agent_model
"""

# 从 settings 导出
from miletalk.config.settings import (
    # 路径
    PROJECT_ROOT,
    ENV_FILE,
    PROMPTS_DIR,
    LOGS_DIR,
    DATA_DIR,
    OUTPUT_DIR,
    get_prompts_dir,
    # 颜色
    RESET,
    COLORS,
    colorize,
    # 开关
    set_verbose_scheduler,
    get_verbose_scheduler,
)

# 从 llm 导出
from miletalk.config.llm import (
    get_llm,
    get_agent_model,
    get_agent_temperature,
    load_prompt_with_kvcache,
    AGENT_MODELS,
    AGENT_TEMPERATURES,
)

__all__ = [
    # settings
    "PROJECT_ROOT",
    "ENV_FILE", 
    "PROMPTS_DIR",
    "LOGS_DIR",
    "DATA_DIR",
    "OUTPUT_DIR",
    "get_prompts_dir",
    "RESET",
    "COLORS",
    "colorize",
    "set_verbose_scheduler",
    "get_verbose_scheduler",
    # llm
    "get_llm",
    "get_agent_model",
    "get_agent_temperature",
    "load_prompt_with_kvcache",
    "AGENT_MODELS",
    "AGENT_TEMPERATURES",
]
