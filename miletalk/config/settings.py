"""
全局配置模块

集中管理：
- 项目路径
- 环境变量加载
- 输出颜色配置
- 全局开关
"""
from pathlib import Path
from dotenv import load_dotenv

# =================================================
# = 路径配置
# =================================================

# 项目根目录 (miletalk/config/settings.py -> datasets/)
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# .env 文件路径
ENV_FILE = PROJECT_ROOT / ".env"

# 提示词根目录
PROMPTS_DIR = PROJECT_ROOT / "prompts"

# 日志目录
LOGS_DIR = PROJECT_ROOT / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# 数据目录
DATA_DIR = PROJECT_ROOT / "data"

# 输出目录
OUTPUT_DIR = PROJECT_ROOT / "output"


# =================================================
# = 环境变量加载（全局只加载一次）
# =================================================

load_dotenv(dotenv_path=ENV_FILE, override=False)


# =================================================
# = 输出颜色配置
# =================================================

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
    """为文本添加颜色
    
    Args:
        text: 要着色的文本
        tone: 颜色名称（见 COLORS 字典）
    
    Returns:
        带 ANSI 颜色码的文本
    """
    color = COLORS.get(tone, "")
    return f"{color}{text}{RESET if color else ''}"


def get_prompts_dir(agent_name: str) -> Path:
    """获取指定智能体的提示词目录
    
    Args:
        agent_name: 智能体名称（如 "Assistant", "Director"）
    
    Returns:
        提示词目录路径
    """
    return PROMPTS_DIR / agent_name


# =================================================
# = 全局开关
# =================================================

# 调度器详细输出开关（编剧、话题选择、时间调度）
_verbose_scheduler: bool = True


def set_verbose_scheduler(enabled: bool):
    """设置是否输出调度器详细信息（编剧、话题选择、时间调度）"""
    global _verbose_scheduler
    _verbose_scheduler = enabled


def get_verbose_scheduler() -> bool:
    """获取调度器详细输出开关状态"""
    return _verbose_scheduler
