"""
助手配置

助手类型选择及各助手实现的 API 配置。
支持通过环境变量 MILETALK_ASSISTANT_TYPE 覆盖默认值，
以便多个 pipeline 实例并行运行不同助手。
"""
import os

# ============================================================
# 助手类型
# ============================================================

# 可选值: "carmenta" | "evermemos" | "supermate_api" | "mem0" | "rag" | "letta" | "generic_api"
ASSISTANT_TYPE = os.environ.get("MILETALK_ASSISTANT_TYPE", "carmenta")


# ============================================================
# EverMemOS 配置（仅当 ASSISTANT_TYPE = "evermemos" 时使用）
# ============================================================

EVERMEMOS_API_ENDPOINT = "https://api.evermemos.com/v1"
EVERMEMOS_API_KEY = ""  # 从环境变量获取


# ============================================================
# SuperMate API 配置（仅当 ASSISTANT_TYPE = "supermate_api" 时使用）
# ============================================================

SUPERMATE_API_ENDPOINT = "http://192.168.10.155:8080"
SUPERMATE_API_FACE_ID = "eval_user"
SUPERMATE_API_SEAT = "driver"
SUPERMATE_API_TIMEOUT = 60.0  # 请求超时时间（秒）


# ============================================================
# Mem0 配置（仅当 ASSISTANT_TYPE = "mem0" 时使用）
# ============================================================

MEM0_API_ENDPOINT = "http://localhost:8001"
MEM0_USER_ID = "eval_user"
MEM0_TIMEOUT = 60.0


# ============================================================
# RAG 配置（仅当 ASSISTANT_TYPE = "rag" 时使用）
# ============================================================

RAG_API_ENDPOINT = "http://localhost:8002"
RAG_USER_ID = "eval_user"
RAG_TIMEOUT = 60.0


# ============================================================
# Letta 配置（仅当 ASSISTANT_TYPE = "letta" 时使用）
# ============================================================

LETTA_API_ENDPOINT = "http://localhost:8003"
LETTA_USER_ID = "eval_user"
LETTA_TIMEOUT = 120.0  # Letta Agent 创建可能较慢


# ============================================================
# 辅助函数
# ============================================================

def get_assistant_config(assistant_type: str = None) -> dict:
    """
    获取助手配置

    Args:
        assistant_type: 显式指定助手类型，为 None 时使用模块级 ASSISTANT_TYPE
    """
    at = assistant_type or ASSISTANT_TYPE

    if at == "carmenta":
        return {}

    elif at == "evermemos":
        return {
            "api_endpoint": EVERMEMOS_API_ENDPOINT,
            "api_key": os.environ.get("EVERMEMOS_API_KEY", EVERMEMOS_API_KEY),
        }

    elif at == "supermate_api":
        return {
            "api_endpoint": SUPERMATE_API_ENDPOINT,
            "face_id": SUPERMATE_API_FACE_ID,
            "seat": SUPERMATE_API_SEAT,
            "timeout": SUPERMATE_API_TIMEOUT,
        }

    elif at == "mem0":
        return {
            "api_endpoint": MEM0_API_ENDPOINT,
            "user_id": MEM0_USER_ID,
            "timeout": MEM0_TIMEOUT,
            "assistant_name": "mem0",
        }

    elif at == "rag":
        return {
            "api_endpoint": RAG_API_ENDPOINT,
            "user_id": RAG_USER_ID,
            "timeout": RAG_TIMEOUT,
            "assistant_name": "rag",
        }

    elif at == "letta":
        return {
            "api_endpoint": LETTA_API_ENDPOINT,
            "user_id": LETTA_USER_ID,
            "timeout": LETTA_TIMEOUT,
            "assistant_name": "letta",
        }

    else:
        raise ValueError(f"Unknown assistant type: {at}")
