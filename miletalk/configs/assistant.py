"""
助手配置

助手类型选择及各助手实现的 API 配置。
"""

# ============================================================
# 助手类型
# ============================================================

# 可选值: "carmenta" | "evermemos" | "supermate_api" | "mem0" | "rag" | "letta" | "generic_api"
ASSISTANT_TYPE = "carmenta"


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
