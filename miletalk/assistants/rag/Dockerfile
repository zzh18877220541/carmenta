# RAG Assistant v2 - Docker 配置
#
# 构建: docker build -t rag-assistant -f miletalk/assistants/rag/Dockerfile .
# 运行: docker run -p 8002:8002 --env-file .env.rag rag-assistant

FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY miletalk /app/miletalk
COPY prompts /app/prompts

# LLM 配置
ENV BASE_URL="https://api.openai.com/v1"
ENV API_KEY=""
ENV LLM_MODEL="gpt-4o-mini"

# RAG v2 配置
ENV RAG_EMBEDDING_BACKEND="openai"
ENV RAG_RETRIEVAL_MODE="hybrid"
ENV RAG_CHUNK_STRATEGY="turn"
ENV RAG_CHUNK_SIZE="512"
ENV RAG_CHUNK_OVERLAP="64"
ENV RAG_TOP_K="5"
ENV RAG_PERSIST_DIR="/app/.rag_data"

EXPOSE 8002

CMD ["python", "-m", "miletalk.assistants.rag.server"]
