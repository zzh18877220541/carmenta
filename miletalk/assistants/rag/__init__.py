# miletalk/assistants/rag/__init__.py
"""
RAG 助手模块 v2

基于论文最佳实践的混合检索车机助手：
- Embedding: OpenAI text-embedding-3-small / BGE bge-base-en-v1.5
- 向量存储: FAISS (持久化)
- 检索: Dense + BM25 + RRF 混合
- 分块: turn / session / fixed_token

架构：
- FastAPI HTTP 服务 (端口 8002)
- 符合 ASSISTANT_PROTOCOL v1.1

使用方式：
    # 本地运行（默认 openai embedding + hybrid 检索 + turn 分块）
    python -m miletalk.assistants.rag.server

    # 切换分块策略
    RAG_CHUNK_STRATEGY=session python -m miletalk.assistants.rag.server
"""

__all__ = []
