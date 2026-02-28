"""
显示与控制台配置

颜色方案、格式化工具、调试开关。
"""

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
