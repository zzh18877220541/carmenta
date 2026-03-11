"""
助手配置

助手类型选择及各助手实现的 API 配置。
支持通过环境变量 MILETALK_ASSISTANT_TYPE 覆盖默认值，
以便多个 pipeline 实例并行运行不同助手。
"""
import os

from miletalk.assistants.registry import get_assistant_spec, get_registered_assistant_types

# ============================================================
# 助手类型
# ============================================================

# 可选值由 assistant registry 驱动
ASSISTANT_TYPE = os.environ.get("MILETALK_ASSISTANT_TYPE", "carmenta")


def _spec_defaults(assistant_type: str):
    spec = get_assistant_spec(assistant_type)
    config = spec.build_default_config()
    return (
        config.get("api_endpoint"),
        config.get("user_id"),
        config.get("timeout"),
    )


# ============================================================
# Mem0 配置（仅当 ASSISTANT_TYPE = "mem0" 时使用）
# ============================================================

MEM0_API_ENDPOINT, MEM0_USER_ID, MEM0_TIMEOUT = _spec_defaults("mem0")


# ============================================================
# RAG 配置（仅当 ASSISTANT_TYPE = "rag" 时使用）
# ============================================================

RAG_API_ENDPOINT, RAG_USER_ID, RAG_TIMEOUT = _spec_defaults("rag")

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

LETTA_API_ENDPOINT, LETTA_USER_ID, LETTA_TIMEOUT = _spec_defaults("letta")


# ============================================================
# Full Context 配置（仅当 ASSISTANT_TYPE = "fullcontext" 时使用）
# ============================================================

FULLCONTEXT_API_ENDPOINT, FULLCONTEXT_USER_ID, FULLCONTEXT_TIMEOUT = _spec_defaults("fullcontext")


# ============================================================
# Generic API 配置（仅当 ASSISTANT_TYPE = "generic_api" 时使用）
# ============================================================

GENERIC_API_ENDPOINT, GENERIC_API_USER_ID, GENERIC_API_TIMEOUT = _spec_defaults("generic_api")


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
    spec = get_assistant_spec(at)
    config = spec.build_default_config()
    if at == "carmenta":
        # 评测默认关闭 skills，避免 specialist scaffold 干扰 workload。
        config.setdefault("enable_skills", False)
    return config


SUPPORTED_ASSISTANT_TYPES = get_registered_assistant_types()
