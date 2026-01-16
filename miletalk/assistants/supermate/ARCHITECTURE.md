 # SuperMate 集成架构文档

> **警告**：本文档面向 AI 助手。在修改 SuperMate 相关代码之前，必须先阅读本文档。
> 
> **同步要求**：修改 SuperMate 相关代码时，需同时更新本文档和 `AGENT.md`。

---

## 1. MileTalk 层架构

MileTalk 是评估框架，SuperMate 是被评估的助手系统。MileTalk 通过 HTTP API 调用 SuperMate 服务。

### 1.1 模块结构

```
miletalk/assistants/supermate/
├── __init__.py           # 模块导出
├── ARCHITECTURE.md       # 本文档
├── API.md                # SuperMate API 文档
│
├── adapter.py            # [主类] SuperMateAPIAdapter，实现 AssistantInterface
├── api_client.py         # [HTTP客户端] 与 SuperMate API 通信
├── response_parser.py    # [响应解析] 解析 API 响应，转换为标准格式
├── tool_mapper.py        # [工具映射] 映射 SuperMate 工具格式到标准格式
│
└── assistant.py          # [备用] SuperMateAssistant（使用 MileTalk 工具的版本）
```

### 1.2 类职责

| 类 | 职责 | 依赖 |
|---|---|---|
| `SuperMateAPIAdapter` | 实现 `AssistantInterface`，协调各组件 | `SuperMateAPIClient`, `SuperMateResponseParser` |
| `SuperMateAPIClient` | HTTP 通信，发送请求，接收响应 | 无 |
| `SuperMateResponseParser` | 解析 API 响应，提取文本和工具调用 | `SuperMateToolMapper` |
| `SuperMateToolMapper` | 映射 SuperMate 工具格式到评估框架标准格式 | 无 |

### 1.3 数据流

```
评估框架 (EvaluationPipeline)
    ↓ context: AssistantContext (包含 current_time)
SuperMateAPIAdapter.respond(user_input, context)
    ↓
SuperMateAPIClient.chat(message, current_time=context.current_time)
    ↓ HTTP POST /chat
SuperMate eval_api_server.py
    ↓
SuperMateResponseParser.parse_and_convert(raw_response)
    ↓
AssistantResponse (text, tool_calls, ...)
```

---

## 2. SuperMate 源码结构

SuperMate 是一个车载智能助手系统，使用 Redis 进行组件间通信。

### 2.1 目录结构

```
SuperMate/
├── scripts/
│   ├── eval_api_server.py        # [评估API] HTTP 服务器，桥接 MileTalk 和 SuperMate
│   ├── launch_supermate_service.py  # 启动主服务
│   └── ...
│
├── src/supermate_service/
│   ├── agents/                   # [Agent层] 路由和工作流代理
│   │   ├── intention_agent_router.py  # [入口] 意图识别和路由
│   │   ├── planner_router.py          # [路由器] 基于工具调用的路由
│   │   ├── user_context_agent_base.py # [基类] 工作流代理基类
│   │   └── workflow_agents/           # 具体工作流代理
│   │       ├── car_control_agent.py
│   │       ├── navigation_agent.py
│   │       ├── media_agent.py
│   │       └── ...
│   │
│   ├── processing/               # [处理层] 消息处理器
│   │   └── business_processors/
│   │       └── chat_processor.py      # [聊天处理] 处理用户消息
│   │
│   ├── tools/                    # [工具层] 所有工具定义
│   │   ├── internal_tools/            # 内部工具（在 SuperMate 内执行）
│   │   │   ├── datetime_tools.py      # GetDateTime 工具
│   │   │   ├── memory_tools.py        # 记忆工具
│   │   │   ├── agent_tools.py         # 代理包装工具
│   │   │   └── ...
│   │   │
│   │   └── external_tools/            # 外部工具（发送到 Android 执行）
│   │       ├── vehicle_control_tools.py  # 车控工具
│   │       ├── media_control_tools.py    # 媒体工具
│   │       └── navigation_tools.py       # 导航工具
│   │
│   ├── memory/                   # [记忆层] 记忆管理
│   │   ├── memory_manager.py
│   │   └── ...
│   │
│   └── conversation/             # [对话层] 对话状态管理
│       └── conversation_state_manager.py
│
└── config/                       # 配置文件
    ├── llm.json
    └── ...
```

### 2.2 核心组件

| 组件 | 文件 | 职责 |
|---|---|---|
| 评估API服务器 | `scripts/eval_api_server.py` | 提供 HTTP 接口，桥接 MileTalk |
| 聊天处理器 | `processing/.../chat_processor.py` | 处理用户消息，调用意图路由 |
| 意图路由器 | `agents/intention_agent_router.py` | 意图识别，调用工作流代理 |
| 计划路由器 | `agents/planner_router.py` | 基于工具调用的路由 |
| 时间工具 | `tools/.../datetime_tools.py` | 提供当前时间信息 |

### 2.3 工具类型

SuperMate 的工具分为两类：

1. **内部工具**（`internal_tools/`）：在 SuperMate 服务内执行
   - `get_datetime`: 获取当前时间
   - `search_memory`: 搜索记忆
   - `save_memory`: 保存记忆
   - `get_system_status`: 获取系统状态

2. **外部工具**（`external_tools/`）：发送到 Android 设备执行
   - `CarControl`: 车辆控制（空调、座椅、车窗等）
   - `MediaControl`: 媒体控制（音乐播放等）
   - `Navigation`: 导航控制

---

## 3. MileTalk 与 SuperMate 的连接

### 3.1 通信架构

```
┌─────────────────────────────────────────────────────────────────┐
│                         MileTalk 评估框架                        │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ EvaluationPipeline                                       │   │
│  │   → SuperMateAPIAdapter.respond(user_input, context)     │   │
│  │       → SuperMateAPIClient.chat(message, current_time)   │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP POST /chat
                              │ {"message": "...", "current_time": "..."}
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      SuperMate 服务                              │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ eval_api_server.py (HTTP → Redis)                        │   │
│  │   → SuperMateRedisClient.chat()                          │   │
│  │       → Redis publish: chat_request_processor            │   │
│  └─────────────────────────────────────────────────────────┘   │
│                              │                                   │
│                              │ Redis                             │
│                              ▼                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ supermate_service (主服务)                               │   │
│  │   → chat_processor.py                                    │   │
│  │       → intention_agent_router.py                        │   │
│  │           → planner_router.py                            │   │
│  │               → workflow_agents / tools                  │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

### 3.2 时间注入流程

评估场景需要控制时间（模拟不同日期/时间的对话）。时间注入的完整链路：

```
1. MileTalk: context.current_time (datetime 对象)
   ↓
2. SuperMateAPIAdapter.respond()
   → api_client.chat(current_time=context.current_time)
   ↓
3. SuperMateAPIClient.chat()
   → HTTP POST {"current_time": "2026-01-14T10:30:00"}
   ↓
4. eval_api_server.py handle_chat()
   → client.chat(..., current_time=data.get('current_time'))
   ↓
5. SuperMateRedisClient.chat()
   → Redis message: {"metadata": {"eval_current_time": "2026-01-14T10:30:00"}}
   ↓
6. chat_processor.py process()
   → event['metadata']['eval_current_time'] = ...
   ↓
7. intention_agent_router.py process_chat_event()
   → router_kwargs['eval_current_time'] = ...
   → 系统消息注入: 【当前时间】2026年01月14日 星期三 10:30
   ↓
8. planner_router._run(**kwargs)
   → kwargs 包含 eval_current_time
   ↓
9. GetDateTime.call(params, **kwargs)
   → eval_current_time = kwargs.get('eval_current_time')
   → 返回注入的时间而非系统时间
```

### 3.3 工具格式映射

SuperMate 的工具调用格式与 MileTalk 标准格式不同，需要映射：

| SuperMate 格式 | MileTalk 标准格式 |
|---|---|
| `{"type": "CarControl", "domain": "airconditioner", "action": "set_temp", "param": {...}}` | `{"name": "car_control", "args": {"domain": "airconditioner", "action": "set_temp", "param": {...}}}` |
| `{"type": "Navigation", "action": "start_navigation", "params": {...}}` | `{"name": "navigation", "args": {"action": "start_navigation", "params": {...}}}` |
| `{"type": "MediaControl", "domain": "music", "action": "play", ...}` | `{"name": "media_control", "args": {"domain": "music", "action": "play", ...}}` |

映射由 `SuperMateToolMapper` 类完成。

---

## 4. 修改记录

### 2026-01-16: 会话上下车 & 全量清理（无预置偏好）

#### 4.1 SuperMate 端修改

| 文件 | 修改内容 |
|---|---|
| `scripts/eval_api_server.py` | 新增 `/face_id` 上下车接口；TTS 事件关联支持 `query_id/s_session_id` 兜底；`/reset` 新增 `all_fresh` 目标 |
| `processing/.../state_processor.py` | 新增 `all_fresh` 清理：清空 Qdrant/SQLite/对话，不重新导入默认偏好 |

#### 4.2 MileTalk 端修改

| 文件 | 修改内容 |
|---|---|
| `assistants/supermate/api_client.py` | 新增 `send_face_id()`，`send_empty_face_id()` 改为调用 `/face_id` |
| `assistants/supermate/adapter.py` | 新增 `start_session()`/`end_session()`；`reset_session()` 改为显式上车 |
| `evaluation/pipeline.py` | 每次评估使用 `all_fresh` 清理；每个 session 开始/结束模拟上车/下车 |

### 2026-01-14: 时间注入支持 & 模块重构

#### 4.1 SuperMate 端修改

| 文件 | 修改内容 |
|---|---|
| `scripts/eval_api_server.py` | 添加 `current_time` 参数支持，传递到 Redis 消息的 `metadata.eval_current_time` |
| `processing/.../chat_processor.py` | 从消息 metadata 提取 `eval_current_time`，传递给 intention_agent |
| `agents/intention_agent_router.py` | 启用时间注入（之前被注释），支持从 `eval_current_time` 获取评估时间，注入系统消息，传递给 router_kwargs |
| `agents/planner_router.py` | 添加日志，确认 `eval_current_time` 被正确传递给工具 |
| `tools/.../datetime_tools.py` | `GetDateTime.call()` 支持从 kwargs 获取 `eval_current_time` |

#### 4.2 MileTalk 端重构

将原来的 `api_adapter.py` 拆分为更清晰的模块结构：

| 原文件 | 新文件 | 说明 |
|---|---|---|
| `api_adapter.py` | `adapter.py` | 主类 `SuperMateAPIAdapter` |
| (提取) | `api_client.py` | HTTP 客户端 `SuperMateAPIClient` |
| (提取) | `response_parser.py` | 响应解析器 `SuperMateResponseParser` |
| (提取) | `tool_mapper.py` | 工具映射器 `SuperMateToolMapper` |

#### 4.3 关键改动点

1. **`adapter.py`**
   - 从 `context.current_time` 获取模拟时间
   - 传递给 `api_client.chat(current_time=...)`

2. **`api_client.py`**
   - `chat()` 方法支持 `current_time: Optional[datetime]` 参数
   - 序列化为 ISO 格式字符串发送

3. **`eval_api_server.py`**
   - `handle_chat()` 提取 `current_time` 参数
   - `SuperMateRedisClient.chat()` 将时间放入 `metadata.eval_current_time`

4. **`intention_agent_router.py`**
   - 从 `metadata.eval_current_time` 获取时间
   - 注入到系统消息: `【当前时间】2026年01月14日 星期三 10:30`
   - 传递到 `router_kwargs['eval_current_time']`

5. **`datetime_tools.py`**
   - `GetDateTime.call()` 检查 `kwargs.get('eval_current_time')`
   - 如果存在则使用注入时间，否则使用系统时间

---

## 5. 开发指南

### 5.0 配置项

SuperMate API 的配置在 `miletalk/config.py` 中：

```python
# SuperMate API 配置（仅当 ASSISTANT_TYPE = "supermate_api" 时使用）
SUPERMATE_API_ENDPOINT = "http://10.158.0.5:8080"  # API 端点
SUPERMATE_API_FACE_ID = "eval_user"                # 用户标识
SUPERMATE_API_SEAT = "driver"                      # 座位位置
SUPERMATE_API_TIMEOUT = 60.0                       # 请求超时时间（秒）
```

使用时无需传参，会自动使用配置文件的值：

```python
from miletalk.assistants.supermate import get_supermate_api_adapter

# 使用默认配置
adapter = get_supermate_api_adapter()

# 或覆盖部分配置
adapter = get_supermate_api_adapter(face_id="test_user")
```

### 5.1 添加新的工具类型映射

1. 在 `tool_mapper.py` 的 `TYPE_TO_TOOL_MAP` 添加映射
2. 在 `map_tool_call()` 方法添加参数提取逻辑
3. 在 `format_tool_call_for_display()` 添加显示格式

### 5.2 修改时间注入逻辑

需要同时修改：
1. `eval_api_server.py` - API 层
2. `chat_processor.py` - 处理层
3. `intention_agent_router.py` - 路由层
4. `datetime_tools.py` - 工具层

### 5.3 调试技巧

1. **查看时间注入日志**：
   ```
   ⏰ [Eval] Using injected time: 2026-01-14T10:30:00
   ⏰ [ROUTER] Using injected eval time: 2026-01-14T10:30:00
   ⏰ [GetDateTime] Using injected eval time: 2026-01-14T10:30:00
   ```

2. **查看工具调用日志**：
   ```
   🔧 工具调用 (2 个):
      [1] 🚗 空调/设置温度 | 温度↑2°C, 区域=主驾
      [2] 🧭 导航到: 公司
   ```

---

## 6. 评估前数据清理

每次评估前需要清理上次运行的用户数据（记忆、向量、对话历史等），确保干净的测试环境。

### 6.1 清理 API

```python
from miletalk.assistants.supermate import get_supermate_api_adapter

adapter = get_supermate_api_adapter()

# 清理所有数据（推荐）
adapter.reset_user_data("all")

# 仅清理记忆
adapter.reset_user_data("qdrant")

# 仅清理对话历史
adapter.reset_user_data("conversation")
```

### 6.2 清理目标

| target | 说明 |
|--------|------|
| `all` | 清理所有数据（记忆 + 数据库 + 对话历史）【推荐】 |
| `qdrant` | 仅清理 Qdrant 向量记忆 |
| `sqlite` | 仅清理 SQLite 数据库（用户档案等） |
| `conversation` | 仅清理对话历史 |

### 6.3 HTTP API

```bash
curl -X POST http://localhost:8080/reset \
     -H 'Content-Type: application/json' \
     -d '{"target": "all"}'
```

### 6.4 实现原理

1. `adapter.reset_user_data()` 调用 `api_client.reset_user_data()`
2. `api_client` 发送 HTTP POST 到 `/reset` 端点
3. `eval_api_server.py` 通过 Redis 发送 `VehicleStateSync` 系统命令
4. `StateProcessor` 接收命令并执行清理：
   - `clear:all` → `_clear_all()` → 清理 Qdrant + SQLite + 对话历史
   - `clear:qdrant` → `_clear_qdrant_memory()` → 清理向量记忆
   - `clear:sqlite` → `_clear_sqlite_databases()` → 清理 SQLite
   - `clear:conversation` → `_clear_conversation()` → 清理对话历史

---

## 7. 注意事项

1. **SuperMate 是黑盒**：无法获取内部记忆操作，`supports_memory_operations = False`
2. **Session 基于 face_id**：不同 face_id 对应不同用户的记忆和偏好
3. **外部工具模拟**：`eval_api_server.py` 会自动响应外部工具调用（模拟 Android 设备）
4. **时间注入双重保障**：系统消息注入 + GetDateTime 工具返回，确保 LLM 知道正确时间
5. **评估前清理**：每次评估前调用 `reset_user_data("all")` 确保干净环境
