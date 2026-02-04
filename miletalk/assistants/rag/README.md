# RAG Assistant

基于向量检索增强生成（RAG）的车机助手，使用 **Qwen3-Embedding-8B** 进行向量检索，符合 [MileTalk Assistant Protocol v1.1](../../../docs/ASSISTANT_PROTOCOL.md)。

## 架构

```
┌─────────────────────────────────────────────────────────────┐
│  docker-compose                                              │
│                                                              │
│  ┌─────────────────────┐    ┌─────────────────────────────┐ │
│  │ TEI (port 8080)     │    │ RAG Server (port 8002)      │ │
│  │                     │◄───│                             │ │
│  │ Qwen3-Embedding-8B  │    │ FastAPI + Vector Store      │ │
│  │ (GPU 加速)          │    │ + LLM (Function Calling)    │ │
│  └─────────────────────┘    └─────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## 特性

- **Qwen3-Embedding-8B**：MTEB 多语言榜单排名第一的 embedding 模型（截至 2025.6）
- **Instruct-Aware**：支持任务指令，提升检索效果 1-5%
- **RAG 检索**：将对话历史索引到向量存储，检索相关上下文增强回复
- **工具调用**：支持 miletalk 的全部工具（导航、车控、天气等）

## 快速开始

### 方式一：Docker Compose（推荐）

```bash
# 1. 配置环境变量
cp .env .env.rag
# 编辑 .env.rag，设置 BASE_URL 和 API_KEY（用于 LLM）

# 2. 启动服务（TEI + RAG）
# 注意：首次启动 TEI 会下载 Qwen3-Embedding-8B 模型（约 16GB）
docker-compose up -d tei rag-assistant

# 3. 查看日志
docker-compose logs -f rag-assistant

# 4. 测试
curl http://localhost:8002/health
```

### 方式二：单独启动

```bash
# 1. 启动 TEI 服务（需要 GPU）
docker run --gpus all -p 8080:80 -v hf_cache:/data \
    ghcr.io/huggingface/text-embeddings-inference:1.7.2 \
    --model-id Qwen/Qwen3-Embedding-8B --dtype float16

# 2. 安装 RAG 依赖
pip install openai fastapi uvicorn requests

# 3. 配置环境变量
export BASE_URL=https://api.laozhang.ai/v1
export API_KEY=your-api-key
export TEI_ENDPOINT=http://localhost:8080

# 4. 启动 RAG 服务
uvicorn miletalk.assistants.rag.server:app --host 0.0.0.0 --port 8002 --reload
```

## API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查（包含 TEI 状态） |
| `/reset` | POST | 重置用户数据 |
| `/chat` | POST | 核心对话接口 |
| `/session/start` | POST | 会话开始 |
| `/session/end` | POST | 会话结束 |
| `/capabilities` | GET | 能力声明 |

## 测试

```bash
# 健康检查
curl http://localhost:8002/health

# 对话测试
curl -X POST http://localhost:8002/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "帮我导航去最近的加油站",
    "user_id": "test_user",
    "current_time": "2026-02-04T10:30:00"
  }'

# 测试 RAG 检索（连续对话）
curl -X POST http://localhost:8002/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "我喜欢听周杰伦的歌", "user_id": "test", "current_time": "2026-02-04T10:31:00"}'

curl -X POST http://localhost:8002/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "放点音乐吧", "user_id": "test", "current_time": "2026-02-04T10:32:00"}'
# 应该能检索到偏好并推荐周杰伦
```

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `BASE_URL` | LLM API 地址 | https://api.openai.com/v1 |
| `API_KEY` | LLM API Key | - |
| `LLM_MODEL` | LLM 模型名称 | gpt-4o-mini |
| `TEI_ENDPOINT` | TEI 服务地址 | http://localhost:8080 |
| `RAG_TOP_K` | 检索返回数量 | 5 |

## Qwen3-Embedding-8B 特性

- **MTEB 排名第一**：多语言榜单得分 70.58
- **100+ 语言支持**：中文、英文、代码等
- **32K 上下文**：支持长文本
- **Instruct-Aware**：查询自动添加指令前缀

## 故障排除

### TEI 服务无法启动

```bash
# 检查 GPU
nvidia-smi

# CPU 模式（较慢）
docker run -p 8080:80 -v hf_cache:/data \
    ghcr.io/huggingface/text-embeddings-inference:cpu-1.7.2 \
    --model-id Qwen/Qwen3-Embedding-8B --dtype float16
```

### 模型下载慢

```bash
export HF_ENDPOINT=https://hf-mirror.com
```
