# miletalk/assistants/rag/__init__.py
"""
RAG 助手模块

基于 Retrieval-Augmented Generation 的车机助手实现。
使用 qwen3 embedding 进行向量检索，支持从对话历史中检索相关上下文。

架构：
- Docker 部署（端口 8002）
- FastAPI HTTP 服务
- 符合 ASSISTANT_PROTOCOL v1.1

使用方式：
    # 通过 docker-compose 启动
    docker-compose build rag-assistant
    docker-compose up -d rag-assistant
    
    # 或本地运行
    python -m miletalk.assistants.rag.server
"""

__all__ = []
