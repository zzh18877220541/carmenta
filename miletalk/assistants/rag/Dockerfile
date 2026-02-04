# RAG Assistant - Docker 配置
#
# 构建: docker build -t rag-assistant -f miletalk/assistants/rag/Dockerfile .
# 运行: docker run -p 8002:8002 --env-file .env.rag rag-assistant
#
# 注意：需要先启动 TEI 服务来提供 Qwen3-Embedding-8B：
#   docker run --gpus all -p 8080:80 -v hf_cache:/data \
#     ghcr.io/huggingface/text-embeddings-inference:1.7.2 \
#     --model-id Qwen/Qwen3-Embedding-8B --dtype float16

FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir \
    -r /app/requirements.txt \
    fastapi \
    uvicorn \
    watchfiles \
    requests

# 复制必要代码与提示词
COPY miletalk /app/miletalk
COPY prompts /app/prompts

# 环境变量（通过 docker run -e 或 --env-file 传入）
# LLM 配置
ENV BASE_URL="https://api.openai.com/v1"
ENV API_KEY=""
ENV LLM_MODEL="gpt-4o-mini"

# TEI 服务地址（Qwen3-Embedding-8B）
ENV TEI_ENDPOINT="http://host.docker.internal:8080"

# RAG 配置
ENV RAG_TOP_K="5"

# 暴露端口（避免与 mem0 的 8001 冲突）
EXPOSE 8002

# 启动命令
CMD ["python", "-m", "miletalk.assistants.rag.server"]
