# Mem0 Assistant - Docker 配置
#
# 构建: docker build -t mem0-assistant -f miletalk/assistants/mem0/Dockerfile .
# 运行: docker run -p 8001:8001 --env-file .env.mem0 mem0-assistant

FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir \
    -r /app/requirements.txt \
    mem0ai \
    fastapi \
    uvicorn \
    watchfiles

# 复制必要代码与提示词
COPY miletalk /app/miletalk
COPY prompts /app/prompts

# 环境变量（通过 docker run -e 或 --env-file 传入）
ENV MEM0_API_KEY=""
ENV BASE_URL="https://api.openai.com/v1"
ENV API_KEY=""
ENV LLM_MODEL="gpt-4o-mini"

# 暴露端口
EXPOSE 8001

# 启动命令
CMD ["python", "-m", "miletalk.assistants.mem0.server"]
