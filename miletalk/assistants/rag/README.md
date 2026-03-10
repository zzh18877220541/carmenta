# RAG Assistant v2

基于论文最佳实践改造的 RAG 车机助手，符合 [MileTalk Assistant Protocol v1.1](../../../docs/ASSISTANT_PROTOCOL.md)。

## 架构

```
┌───────────────────────────────────────────────────────────┐
│  RAG Server (port 8002)                                   │
│                                                           │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐ │
│  │  Embedding   │  │   FAISS      │  │   BM25           │ │
│  │  openai /bge │  │  (Dense)     │  │  (Sparse)        │ │
│  └──────┬──────┘  └──────┬───────┘  └───────┬──────────┘ │
│         │                │                   │            │
│         │         ┌──────┴───────────────────┘            │
│         │         │  RRF Fusion (hybrid)                  │
│         │         └──────┬────────────────────            │
│         │                │                                │
│  ┌──────┴────────────────┴──────────────────┐             │
│  │  Chunking: turn / session / fixed_token  │             │
│  └──────────────────────────────────────────┘             │
│                                                           │
│  ┌──────────────────────────────────────────┐             │
│  │  LLM (Function Calling)                  │             │
│  └──────────────────────────────────────────┘             │
└───────────────────────────────────────────────────────────┘
```

## 设计依据

基于 27 篇论文实验配置的分析：

| 维度 | 选择 | 论文参考 |
|------|------|----------|
| Embedding | text-embedding-3-small (OpenAI) | CloneMem, MemoryAgentBench, MemoryArena, RealMem (5篇) |
| 备选 Embedding | bge-base-en-v1.5 (本地) | Evo-Memory, BEAM (3篇 BGE 系列) |
| 向量存储 | FAISS | BEAM |
| 稀疏检索 | BM25 | LongBench, MemoryAgentBench, MemoryArena, MemoryBench (4篇) |
| 混合检索 | Dense + BM25 + RRF | 多篇论文验证了互补性 |
| 分块 - turn | user+assistant pair | LoCoMo, LongMemEval, BEAM |
| 分块 - session | 整个会话 | MemoryBench, MemoryArena |
| 分块 - fixed_token | 512/4096 tokens | MemoryAgentBench, LongBench, AMA-Bench |
| Top-K | 5~10 | 19篇论文的主流默认值 |

## 快速开始

```bash
# 1. 配置环境变量
cp .env .env.rag
# 编辑 .env.rag 设置 BASE_URL 和 API_KEY

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动
python -m miletalk.assistants.rag.server
```

## 环境变量

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `BASE_URL` | LLM API 地址 | https://api.openai.com/v1 |
| `API_KEY` | LLM / Embedding API Key | - |
| `LLM_MODEL` | LLM 模型名称 | gpt-4o-mini |
| `RAG_EMBEDDING_BACKEND` | embedding 后端 | openai |
| `RAG_RETRIEVAL_MODE` | 检索模式: dense / sparse / hybrid | hybrid |
| `RAG_CHUNK_STRATEGY` | 分块策略: turn / session / fixed_token | turn |
| `RAG_CHUNK_SIZE` | fixed_token 分块大小 | 512 |
| `RAG_CHUNK_OVERLAP` | fixed_token 重叠 | 64 |
| `RAG_TOP_K` | 检索数量 | 5 |
| `RAG_PERSIST_DIR` | FAISS 持久化目录 | .rag_data |

## 分块策略对比实验

通过修改 `RAG_CHUNK_STRATEGY` 环境变量运行三组实验：

```bash
# 实验 1: turn 级分块
RAG_CHUNK_STRATEGY=turn python -m miletalk.assistants.rag.server

# 实验 2: session 级分块
RAG_CHUNK_STRATEGY=session python -m miletalk.assistants.rag.server

# 实验 3: fixed_token 分块 (512 tokens, 64 overlap)
RAG_CHUNK_STRATEGY=fixed_token RAG_CHUNK_SIZE=512 RAG_CHUNK_OVERLAP=64 python -m miletalk.assistants.rag.server
```

## API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查（含配置信息） |
| `/reset` | POST | 重置用户数据 |
| `/chat` | POST | 核心对话接口 |
| `/session/start` | POST | 会话开始 |
| `/session/end` | POST | 会话结束（session/fixed_token 策略在此时索引） |
| `/capabilities` | GET | 能力声明 |
