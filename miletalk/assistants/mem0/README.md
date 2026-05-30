# Mem0 Assistant

符合 [MileTalk Assistant Protocol v1.1](../../../docs/ASSISTANT_PROTOCOL.md) 的 Mem0 记忆助手。

## 架构

```
┌─────────────────────────────────┐
│  server.py (FastAPI)           │
│    │                           │
│    ├─→ mem0 Cloud API          │  记忆检索/存储
│    │                           │
│    └─→ OpenAI-compatible API   │  LLM + Function Calling
└─────────────────────────────────┘
```

## 快速开始

### 1. 配置环境变量

```bash
cp .env.mem0.example .env.mem0
# 编辑 .env.mem0 填入实际的 API Key
```

### 2. 使用 Docker 运行

```bash
# 构建镜像
docker-compose build mem0-assistant

# 启动服务
docker-compose --env-file .env.mem0 up -d mem0-assistant

# 查看日志
docker-compose logs -f mem0-assistant
```

#### 开发模式（热加载）

```bash
# 启动开发模式（挂载代码目录 + 热加载）
docker-compose --env-file .env.mem0 \
  -f docker-compose.yml -f docker-compose.dev.yml \
  up -d mem0-assistant

# 查看日志
docker-compose logs -f mem0-assistant
```

### 3. 本地运行（开发）

```bash
# 安装依赖
pip install mem0ai openai fastapi uvicorn watchfiles

# 设置环境变量
export MEM0_API_KEY=your-mem0-key
export BASE_URL=https://api.laozhang.ai/v1
export API_KEY=your-api-key

# 启动服务
uvicorn miletalk.assistants.mem0.server:app --host 0.0.0.0 --port 8001 --reload
```

## API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/reset` | POST | 重置用户数据 |
| `/chat` | POST | 核心对话接口 |
| `/session/start` | POST | 会话开始 |
| `/session/end` | POST | 会话结束 |
| `/capabilities` | GET | 能力声明 |

## 测试

```bash
# 健康检查
curl http://localhost:8001/health

# 对话测试
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "把空调温度调高2度",
    "user_id": "test_user",
    "current_time": "2026-01-28T10:30:00"
  }'
```

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `MEM0_API_KEY` | Mem0 API Key | - |
| `BASE_URL` | LLM API 地址 | https://api.openai.com/v1 |
| `API_KEY` | LLM API Key | - |
| `LLM_MODEL` | 模型名称 | gpt-4o-mini |
| `AMAP_API_KEY` | 高德 API Key（可选） | - |
