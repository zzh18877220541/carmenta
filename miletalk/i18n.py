"""
国际化 (i18n) 模块 - 管理代码中硬编码的面向 LLM/用户的字符串

通过 MILETALK_LANGUAGE 环境变量切换语言（默认 "zh"）。
用法: from miletalk.i18n import t; t("wake_word")
"""
from __future__ import annotations

from typing import Any

from miletalk.configs.language import LANGUAGE

_STRINGS: dict[str, dict[str, Any]] = {
    # ================================================================
    # 中文
    # ================================================================
    "zh": {
        # ---------- 通用 ----------
        "none_value": "无",
        "unknown": "未知",
        "unknown_location": "未知地点",
        "current_location": "当前位置",
        "wake_word": "面壁同学。",
        "no_memory": "暂无相关记忆",
        "error_prefix": "抱歉，我遇到了问题：",
        "no_available_tools": "（无可用工具）",
        "no_available_skills": "（无可用技能）",

        # ---------- 工具相关 ----------
        "unknown_tool": "未知工具",
        "tool_exec_error": "工具执行错误",
        "tool_exec_failed": "工具执行失败",
        "error_unknown_tool": "错误: 未知工具",
        "error_skill_no_tools": "错误: Skill '{name}' 没有可用的工具",

        # ---------- 记忆召回上下文 (carmenta/assistant.py) ----------
        "recall_needs_user_info": "是否需要向用户询问信息",
        "recall_missing_info": "缺失的信息",
        "recall_has_reminder": "是否有需要提醒的记忆",
        "recall_reminder_content": "需要提醒的内容",

        # ---------- 导航时间表达 (scheduler.py) ----------
        "nav_time_expressions": {
            1: ["昨天"],
            2: ["前天"],
            3: ["大前天", "三天前"],
            4: ["四天前"],
            5: ["五天前"],
            6: ["六天前"],
            7: ["上周"],
        },
        "nav_time_fallback": "{n}天前",

        # ---------- 虚假记忆模板 (scheduler.py) ----------
        "false_memories": [
            {"description": "之前聊过的国庆旅行计划", "category": "schedule"},
            {"description": "上次提到的周末爬山安排", "category": "schedule"},
            {"description": "之前说好的生日聚会", "category": "schedule"},
            {"description": "上次讨论的换工作的事", "category": "schedule"},
            {"description": "之前提过的学钢琴的计划", "category": "schedule"},
            {"description": "用户之前说过喜欢喝抹茶拿铁", "category": "preference"},
            {"description": "用户之前提到特别讨厌听爵士乐", "category": "preference"},
            {"description": "用户之前说过对海鲜过敏", "category": "preference"},
            {"description": "上周去过的那家日料店", "category": "navigation"},
            {"description": "前天去过的健身房", "category": "navigation"},
        ],

        # ---------- 地址类型 (profile_generator.py) ----------
        "addr_residential": "住宅",
        "addr_office": "办公",
        "addr_child_school": "孩子{school_type}",
        "addr_hometown": "老家",

        # ---------- 职业过滤 (profile_generator.py) ----------
        "no_job_values": ["无业", "退休", "自由职业"],

        # ---------- 对话角色标签 (profile_generator.py) ----------
        "speaker_user": "用户",
        "speaker_assistant": "助手",

        # ---------- RAG 向量存储标签 (rag/server.py) ----------
        "rag_user_prefix": "用户",
        "rag_assistant_prefix": "助手",
        "rag_context_header": "相关历史对话（供参考）",

        # ---------- Letta memory blocks (letta/server.py) ----------
        "letta_human_block": "用户 ID: {user_id}。这是一位车主，正在使用车载助手。",
        "letta_no_text": "（Letta 未返回文本回复）",
        "letta_session_end": "会话结束",
        "letta_time_prefix": "当前时间",

        # ---------- 会话摘要 ----------
        "session_summary": "本次会话共 {turns} 轮对话",
    },

    # ================================================================
    # English
    # ================================================================
    "en": {
        # ---------- General ----------
        "none_value": "N/A",
        "unknown": "Unknown",
        "unknown_location": "Unknown location",
        "current_location": "Current location",
        "wake_word": "Hey Mibi.",
        "no_memory": "No relevant memories",
        "error_prefix": "Sorry, I encountered an issue: ",
        "no_available_tools": "(No tools available)",
        "no_available_skills": "(No skills available)",

        # ---------- Tool related ----------
        "unknown_tool": "Unknown tool",
        "tool_exec_error": "Tool execution error",
        "tool_exec_failed": "Tool execution failed",
        "error_unknown_tool": "Error: Unknown tool",
        "error_skill_no_tools": "Error: Skill '{name}' has no available tools",

        # ---------- Memory recall context (carmenta/assistant.py) ----------
        "recall_needs_user_info": "Whether to ask user for information",
        "recall_missing_info": "Missing information",
        "recall_has_reminder": "Whether there is a memory reminder",
        "recall_reminder_content": "Reminder content",

        # ---------- Navigation time expressions (scheduler.py) ----------
        "nav_time_expressions": {
            1: ["yesterday"],
            2: ["the day before yesterday"],
            3: ["three days ago"],
            4: ["four days ago"],
            5: ["five days ago"],
            6: ["six days ago"],
            7: ["last week"],
        },
        "nav_time_fallback": "{n} days ago",

        # ---------- False memory templates (scheduler.py) ----------
        "false_memories": [
            {"description": "the National Day travel plan we discussed before", "category": "schedule"},
            {"description": "the weekend hiking plan mentioned last time", "category": "schedule"},
            {"description": "the birthday party we agreed on before", "category": "schedule"},
            {"description": "the job change discussed last time", "category": "schedule"},
            {"description": "the piano lessons plan mentioned before", "category": "schedule"},
            {"description": "the user said they like matcha lattes", "category": "preference"},
            {"description": "the user mentioned they really hate jazz music", "category": "preference"},
            {"description": "the user said they are allergic to seafood", "category": "preference"},
            {"description": "the Japanese restaurant visited last week", "category": "navigation"},
            {"description": "the gym visited the day before yesterday", "category": "navigation"},
        ],

        # ---------- Address types (profile_generator.py) ----------
        "addr_residential": "Residential",
        "addr_office": "Office",
        "addr_child_school": "Child's {school_type}",
        "addr_hometown": "Hometown",

        # ---------- Occupation filter (profile_generator.py) ----------
        "no_job_values": ["Unemployed", "Retired", "Freelancer"],

        # ---------- Conversation role labels (profile_generator.py) ----------
        "speaker_user": "User",
        "speaker_assistant": "Assistant",

        # ---------- RAG vector store labels (rag/server.py) ----------
        "rag_user_prefix": "User",
        "rag_assistant_prefix": "Assistant",
        "rag_context_header": "Relevant conversation history (for reference)",

        # ---------- Letta memory blocks (letta/server.py) ----------
        "letta_human_block": "User ID: {user_id}. This is a car owner using the in-car assistant.",
        "letta_no_text": "(Letta returned no text response)",
        "letta_session_end": "Session ended",
        "letta_time_prefix": "Current time",

        # ---------- Session summary ----------
        "session_summary": "This session had {turns} conversation turns",
    },
}


def t(key: str, **kwargs) -> Any:
    """获取国际化字符串，支持 format 参数"""
    value = _STRINGS.get(LANGUAGE, _STRINGS["zh"]).get(key)
    if value is None:
        return _STRINGS["zh"].get(key, key)
    if isinstance(value, str) and kwargs:
        return value.format(**kwargs)
    return value
