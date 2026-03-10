"""
LLM 模型配置

模型分配、温度参数、默认值。
"""

# ============================================================
# Agent 模型分配
# ============================================================

AGENT_MODELS = {
    "user": "GEMINI",
    "assistant": "GPT4O_MINI",
    "director": "GEMINI",
    "screenwriter": "DEEPSEEK",
    "time_scheduler": "DEEPSEEK",
    "manager": "GEMINI",
    "recaller": "GEMINI",
    "profile": "DEEPSEEK",
    "navigator": "DEEPSEEK",
    "scenario_validator": "DEEPSEEK",
    "reviewer": "GEMINI",  # 需要支持 response_format: json_object
    "world_knowledge": "DEEPSEEK",
    "session_quality": "DEEPSEEK",  # 会话质量检测，使用便宜的模型
    "location_planner": "DEEPSEEK",  # 位置规划
}

# 临时覆盖：将所有模型改为 DEEPSEEK
# AGENT_MODELS = {k: "DEEPSEEK" for k in AGENT_MODELS}


# ============================================================
# Agent 温度参数
# ============================================================

AGENT_TEMPERATURES = {
    "user": 0.8,
    "assistant": 0.7,
    "director": 0.3,
    "screenwriter": 0.7,
    "time_scheduler": 0.5,
    "manager": 0.3,
    "recaller": 0.3,
    "profile": 0.7,
    "navigator": 0.3,
    "scenario_validator": 0.3,
    "reviewer": 0.3,
    "location_planner": 0.3,
    "world_knowledge": 0.7,
    "session_quality": 0.1,  # 会话质量检测，低温度确保稳定判断
}


# ============================================================
# LLM 工厂默认参数（被 miletalk/llm.py 的 get_llm() 使用）
# ============================================================

DEFAULT_PROVIDER = "DEEPSEEK"
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 8192
DEFAULT_MAX_RETRIES = 3
DEFAULT_LLM_TIMEOUT = 120


# ============================================================
# 辅助函数
# ============================================================

def get_agent_model(agent_name: str) -> str:
    """获取指定 Agent 应使用的模型 provider"""
    return AGENT_MODELS.get(agent_name, DEFAULT_PROVIDER)


def get_agent_temperature(agent_name: str) -> float:
    """获取指定 Agent 应使用的 temperature"""
    return AGENT_TEMPERATURES.get(agent_name, DEFAULT_TEMPERATURE)
