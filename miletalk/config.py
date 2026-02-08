"""
全局配置模块

所有配置常量集中在此文件，包括：
- 路径配置
- 颜色配置
- LLM 模型配置
- 流水线配置
- 运行时开关
"""
from pathlib import Path
from dotenv import load_dotenv


# ============================================================
# 路径配置
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_FILE = PROJECT_ROOT / ".env"
PROMPTS_DIR = PROJECT_ROOT / "prompts"
LOGS_DIR = PROJECT_ROOT / "logs"
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "output"

# 确保日志目录存在
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# 加载环境变量（全局只加载一次）
load_dotenv(dotenv_path=ENV_FILE, override=False)


def get_prompts_dir(agent_name: str) -> Path:
    """获取指定智能体的提示词目录"""
    return PROMPTS_DIR / agent_name


# ============================================================
# 颜色配置
# ============================================================

RESET = "\033[0m"
COLORS = {
    "banner": "\033[95m",     # 紫色 - 横幅
    "title": "\033[94m",      # 蓝色 - 标题
    "info": "\033[96m",       # 青色 - 信息
    "success": "\033[92m",    # 绿色 - 成功
    "detail": "\033[90m",     # 灰色 - 详情
    "warning": "\033[93m",    # 黄色 - 警告
    "error": "\033[91m",      # 红色 - 错误
    "assistant": "\033[92m",  # 绿色 - 助手
    "user": "\033[93m",       # 黄色 - 用户
    "tool_call": "\033[38;5;208m",   # 橙色 - 工具调用
    "tool_result": "\033[94m",       # 蓝色 - 工具结果
}


def colorize(text: str, tone: str) -> str:
    """为文本添加颜色"""
    color = COLORS.get(tone, "")
    return f"{color}{text}{RESET if color else ''}"


# ============================================================
# LLM 模型配置
# ============================================================

# 每个 Agent 使用的模型
AGENT_MODELS = {
    "user": "GEMINI",
    "assistant": "GEMINI",
    "director": "GEMINI",
    "screenwriter": "DEEPSEEK",
    "time_scheduler": "DEEPSEEK",
    "manager": "GEMINI",
    "recaller": "GEMINI",
    "profile": "DEEPSEEK",
    "navigator": "DEEPSEEK",
    "scenario_validator": "DEEPSEEK",
    "reviewer": "GEMINI",  # 需要支持 response_format: json_object，GEMINI3_PRO 的 thinking 模型在代理 API 下不兼容
    "world_knowledge": "DEEPSEEK",
    "session_quality": "DEEPSEEK",  # 会话质量检测，使用便宜的模型
    "location_planner": "DEEPSEEK",  # 位置规划
}

# 临时覆盖：将所有模型改为 DEEPSEEK
# AGENT_MODELS = {k: "DEEPSEEK" for k in AGENT_MODELS}


# 每个 Agent 的 Temperature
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


def get_agent_model(agent_name: str) -> str:
    """获取指定 Agent 应使用的模型 provider"""
    return AGENT_MODELS.get(agent_name, "DEEPSEEK")


def get_agent_temperature(agent_name: str) -> float:
    """获取指定 Agent 应使用的 temperature"""
    return AGENT_TEMPERATURES.get(agent_name, 0.7)


# ============================================================
# 助手配置
# ============================================================

# 助手类型: "carmenta" | "evermemos" | "supermate" | "supermate_api" | "mem0" | "rag" | "letta" | "generic_api"
ASSISTANT_TYPE = "mem0"

# EverMemOS 配置（仅当 ASSISTANT_TYPE = "evermemos" 时使用）
EVERMEMOS_API_ENDPOINT = "https://api.evermemos.com/v1"
EVERMEMOS_API_KEY = ""  # 从环境变量获取

# SuperMate 配置（仅当 ASSISTANT_TYPE = "supermate" 时使用）
SUPERMATE_MODEL = "GEMINI"  # 使用的 LLM 模型

# SuperMate API 配置（仅当 ASSISTANT_TYPE = "supermate_api" 时使用）
SUPERMATE_API_ENDPOINT = "http://192.168.10.155:8080"  # 使用 127.0.0.2 避免与 Cursor 的 localhost:8080 冲突
SUPERMATE_API_FACE_ID = "eval_user"
SUPERMATE_API_SEAT = "driver"
SUPERMATE_API_TIMEOUT = 60.0  # 请求超时时间（秒）

# Mem0 配置（仅当 ASSISTANT_TYPE = "mem0" 时使用）
MEM0_API_ENDPOINT = "http://localhost:8001"  # Mem0 服务器地址
MEM0_USER_ID = "eval_user"
MEM0_TIMEOUT = 60.0

# RAG 配置（仅当 ASSISTANT_TYPE = "rag" 时使用）
RAG_API_ENDPOINT = "http://localhost:8002"  # RAG 服务器地址
RAG_USER_ID = "eval_user"
RAG_TIMEOUT = 60.0

# Letta 配置（仅当 ASSISTANT_TYPE = "letta" 时使用）
LETTA_API_ENDPOINT = "http://localhost:8003"  # Letta 协议服务器地址
LETTA_USER_ID = "eval_user"
LETTA_TIMEOUT = 120.0  # Letta Agent 创建可能较慢


# ============================================================
# 流水线配置
# ============================================================

# 对话组数量
NUMBER_OF_GROUPS = 10  # TODO: 测试完恢复为 20

# 脚本类型概率
MEMORY_RATIO = 0.5       # 记忆脚本概率（测试期间提高）
NAVIGATION_RATIO = 0.1   # 导航脚本概率
AVOIDANCE_RATIO = 0.1    # 回避脚本概率（5个会话后可用）
PREFERENCE_REASONING_RATIO = 0.1  # 偏好推理脚本概率（5个会话后可用）
INSERT_RANGE = (0, 0)    # 记忆组中插入的标准脚本数量

# 保底调度：确保每种记忆触发模式至少被触发一定次数
ENABLE_GUARANTEE = True
GUARANTEE_CONFIG = {
    "memory": {"min_count": 3, "deadline_ratio": 0.5},           # 50% 进度前至少 3 次
    "avoidance": {"min_count": 1, "deadline_ratio": 0.8},        # 80% 前至少 1 次
    "preference_reasoning": {"min_count": 1, "deadline_ratio": 0.8},  # 80% 前至少 1 次
    "navigation": {"min_count": 1, "deadline_ratio": 0.9},       # 90% 前至少 1 次
}

# 运行时数据目录
RUNTIME_DIR = DATA_DIR / "runtime"

# 记忆管理
MEMORY_FILE = str(RUNTIME_DIR / "memories.json")
CLEAR_MEMORY_ON_EXIT = True

# 导航记录
NAVIGATION_FILE = str(RUNTIME_DIR / "navigation.json")
ENABLE_NAVIGATION_RECORDING = True
CLEAR_NAVIGATION_ON_EXIT = True

# 答案预存
ANSWER_STORE_DIR = str(RUNTIME_DIR / "answers")
ENABLE_ANSWER_STORE = True

# 话题选择
TOPIC_COUNTS = {
    "general_count": 1,
    "tool_count": 1,
    "preference_count": 1,
}

# Checkpoint
ENABLE_CHECKPOINT = True
CHECKPOINT_INTERVAL = 1
CHECKPOINT_PATH = None # "/home/zzh/carmenta/datasets/output/2026-01-12-16-03-18/checkpoint.json"

# 审核
REVIEW_REASONING_MAX_LENGTH = 1000

# 输出
ENABLE_CONSOLE = True
OUTPUT_BASE_DIR = OUTPUT_DIR


# ============================================================
# 运行时开关
# ============================================================

_verbose_scheduler: bool = False


def set_verbose_scheduler(enabled: bool):
    """设置是否输出调度器详细信息（编剧、话题选择、时间调度）"""
    global _verbose_scheduler
    _verbose_scheduler = enabled


def get_verbose_scheduler() -> bool:
    """获取调度器详细输出开关状态"""
    return _verbose_scheduler


# ============================================================
# 助手配置辅助函数
# ============================================================

def get_assistant_config() -> dict:
    """
    获取助手配置
    
    根据 ASSISTANT_TYPE 返回对应的配置字典
    """
    import os
    
    if ASSISTANT_TYPE == "carmenta":
        return {}  # Carmenta 使用默认配置
    
    elif ASSISTANT_TYPE == "evermemos":
        return {
            "api_endpoint": EVERMEMOS_API_ENDPOINT,
            "api_key": os.environ.get("EVERMEMOS_API_KEY", EVERMEMOS_API_KEY),
        }
    
    elif ASSISTANT_TYPE == "supermate":
        from miletalk.llm import get_llm
        return {
            "llm": get_llm(SUPERMATE_MODEL, temperature=0.7),
        }
    
    elif ASSISTANT_TYPE == "supermate_api":
        return {
            "api_endpoint": SUPERMATE_API_ENDPOINT,
            "face_id": SUPERMATE_API_FACE_ID,
            "seat": SUPERMATE_API_SEAT,
            "timeout": SUPERMATE_API_TIMEOUT,
        }
    
    elif ASSISTANT_TYPE == "mem0":
        return {
            "api_endpoint": MEM0_API_ENDPOINT,
            "user_id": MEM0_USER_ID,
            "timeout": MEM0_TIMEOUT,
            "assistant_name": "mem0",
        }
    
    elif ASSISTANT_TYPE == "rag":
        return {
            "api_endpoint": RAG_API_ENDPOINT,
            "user_id": RAG_USER_ID,
            "timeout": RAG_TIMEOUT,
            "assistant_name": "rag",
        }
    
    elif ASSISTANT_TYPE == "letta":
        return {
            "api_endpoint": LETTA_API_ENDPOINT,
            "user_id": LETTA_USER_ID,
            "timeout": LETTA_TIMEOUT,
            "assistant_name": "letta",
        }
    
    else:
        raise ValueError(f"Unknown assistant type: {ASSISTANT_TYPE}")
