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

# 可选值: "carmenta" | "mem0" | "rag" | "letta" | "fullcontext" | "generic_api"
ASSISTANT_TYPE = os.environ.get("MILETALK_ASSISTANT_TYPE", "carmenta")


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

# RAG v2 — 以下通过环境变量控制，此处仅做文档说明
# RAG_EMBEDDING_BACKEND: openai (默认) | bge
# RAG_RETRIEVAL_MODE:    dense | sparse | hybrid (默认)
# RAG_CHUNK_STRATEGY:    turn (默认) | session | fixed_token
# RAG_CHUNK_SIZE:        fixed_token 分块大小 (默认 512)
# RAG_CHUNK_OVERLAP:     fixed_token 重叠大小 (默认 64)
# RAG_TOP_K:             检索 top-k (默认 5)
# RAG_PERSIST_DIR:       FAISS 持久化目录 (默认 .rag_data)


# ============================================================
# Letta 配置（仅当 ASSISTANT_TYPE = "letta" 时使用）
# ============================================================

LETTA_API_ENDPOINT = "http://localhost:8003"
LETTA_USER_ID = "eval_user"
LETTA_TIMEOUT = 120.0  # Letta Agent 创建可能较慢


# ============================================================
# Full Context 配置（仅当 ASSISTANT_TYPE = "fullcontext" 时使用）
# ============================================================

FULLCONTEXT_API_ENDPOINT = "http://localhost:8004"
FULLCONTEXT_USER_ID = "eval_user"
FULLCONTEXT_TIMEOUT = 120.0  # 全量上下文可能较慢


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

    elif at == "fullcontext":
        return {
            "api_endpoint": FULLCONTEXT_API_ENDPOINT,
            "user_id": FULLCONTEXT_USER_ID,
            "timeout": FULLCONTEXT_TIMEOUT,
            "assistant_name": "fullcontext",
        }

    else:
        raise ValueError(f"Unknown assistant type: {at}")
