# MileTalk 助手接入协议 v1.1

> **目标**：定义一个标准化的协议，使任何 AI 助手系统都能作为黑盒接入 MileTalk 进行记忆能力评估。

---

## 1. 协议概述

### 1.1 设计原则

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         MileTalk 评估框架                                    │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  评估层（固定）                                                       │   │
│  │  • 生成虚拟用户 (ProfileGenerator)                                   │   │
│  │  • 生成对话脚本 (Screenwriter)                                       │   │
│  │  • 模拟用户发言 (UserAgent)                                          │   │
│  │  • 评估助手表现 (Reviewer, AnswerChecker)                            │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                                    │                                        │
│                                    │ MileTalk Assistant Protocol            │
│                                    │ (HTTP API)                             │
│                                    ▼                                        │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │  助手层（黑盒，可插拔）                                               │   │
│  │  只需实现协议定义的 HTTP 接口                                         │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────────┘
```

**核心理念**：
- **双向黑盒**：MileTalk 不关心助手内部实现，助手也不需要了解 MileTalk 的评估逻辑
- **最小化接口**：只定义必要的交互接口
- **格式兼容**：通过 ResponseMapper 机制适配不同助手的响应格式
- **时间可控**：支持评估框架注入模拟时间

### 1.2 协议版本

| 版本 | 日期 | 说明 |
|------|------|------|
| v1.0 | 2026-01-28 | 初始版本 |
| v1.1 | 2026-01-28 | 移除 user_profile，增加 ResponseMapper 机制 |

---

## 2. HTTP API 规范

### 2.1 端点总览

| 端点 | 方法 | 必需 | 说明 |
|------|------|------|------|
| `/chat` | POST | ✅ | 核心对话接口 |
| `/health` | GET | ✅ | 健康检查 |
| `/reset` | POST | ✅ | 重置用户数据 |
| `/session/start` | POST | 推荐 | 会话开始（用户上车） |
| `/session/end` | POST | 推荐 | 会话结束（用户下车） |
| `/capabilities` | GET | **推荐** | 声明助手能力和响应格式 |

### 2.2 核心接口：对话 (POST /chat)

这是唯一必须实现的核心接口。

#### 请求格式

```http
POST /chat
Content-Type: application/json
```

```json
{
  "message": "把空调温度调高一点",
  "user_id": "eval_user_001",
  "session_id": "session_20260128_001",
  "current_time": "2026-01-28T10:30:00"
}
```

| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `message` | string | ✅ | 用户消息文本 |
| `user_id` | string | ✅ | 用户唯一标识（用于区分不同用户的记忆） |
| `session_id` | string | 推荐 | 会话标识（同一次驾驶/使用为一个 session） |
| `current_time` | string | ✅ | ISO 8601 格式的模拟时间，助手应使用此时间 |

> **设计说明**：请求中不包含 `user_profile`（用户档案）。黑盒助手应该通过对话逐步积累对用户的了解，而不是直接获取用户信息。这更符合真实场景。

#### 响应格式

**重要**：响应格式是**灵活的**。助手可以使用自己的格式，MileTalk 通过 `ResponseMapper` 进行适配。

**最小响应（必需）**：
```json
{
  "success": true,
  "response": "好的，已将空调温度调高2度，当前温度26度。"
}
```

**完整响应（推荐）**：
```json
{
  "success": true,
  "response": "好的，已将空调温度调高2度，当前温度26度。",
  "tool_calls": [...],           // 工具调用（格式可自定义）
  "memory_operations": [...],    // 记忆操作（格式可自定义）
  "raw_data": {...}              // 助手原始数据（供 Mapper 解析）
}
```

| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `success` | boolean | ✅ | 请求是否成功 |
| `response` | string | ✅ | 助手回复文本 |
| `tool_calls` | any | 可选 | 工具调用（格式由助手决定，MileTalk 通过 Mapper 解析） |
| `memory_operations` | any | 可选 | 记忆操作（格式由助手决定） |
| `error` | string | 条件 | 失败时的错误信息 |
| `*` | any | 可选 | 其他任意字段，供 Mapper 解析 |

### 2.3 健康检查 (GET /health)

#### 请求

```http
GET /health
```

#### 响应

```json
{
  "status": "ok",
  "version": "1.0.0"
}
```

| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `status` | string | ✅ | 服务状态：`ok` 或 `error` |
| `version` | string | 推荐 | 助手版本号 |

### 2.4 重置用户数据 (POST /reset)

在每次评估开始前调用，确保干净的测试环境。

#### 请求

```http
POST /reset
Content-Type: application/json
```

```json
{
  "user_id": "eval_user_001",
  "target": "all"
}
```

| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `user_id` | string | ✅ | 要重置的用户 ID |
| `target` | string | 推荐 | 重置目标（见下表） |

**target 可选值**：

| 值 | 说明 |
|------|------|
| `all` | 清理所有数据（记忆 + 对话历史 + 用户状态） |
| `memory` | 仅清理记忆数据 |
| `conversation` | 仅清理对话历史 |

#### 响应

```json
{
  "success": true,
  "message": "用户数据已重置"
}
```

### 2.5 会话管理（推荐）

#### 会话开始 (POST /session/start)

```json
// 请求
{
  "user_id": "eval_user_001",
  "session_id": "session_20260128_001",
  "current_time": "2026-01-28T08:30:00"
}

// 响应
{
  "success": true,
  "session_id": "session_20260128_001"
}
```

#### 会话结束 (POST /session/end)

```json
// 请求
{
  "user_id": "eval_user_001",
  "session_id": "session_20260128_001",
  "current_time": "2026-01-28T09:15:00"
}

// 响应
{
  "success": true,
  "session_summary": "本次对话包含3次工具调用，新增1条记忆"
}
```

### 2.6 能力声明（推荐）⭐

**重要**：此端点用于声明助手的响应格式和工具语义映射，是兼容性的关键。

#### GET /capabilities

```json
{
  "protocol_version": "1.1",
  "assistant_name": "MyAssistant",
  "assistant_version": "2.0.0",
  
  "response_format": {
    "text_field": "response",
    
    "tool_calls": {
      "enabled": true,
      "field": "function_calls",
      "structure": {
        "name_field": "type",
        "args_fields": ["domain", "action", "param", "params"],
        "result_field": "result"
      },
      "name_mapping": {
        "CarControl": "car_control",
        "Navigation": "start_navigation",
        "MediaControl": "music_play",
        "Search": "search_poi",
        "Weather": "get_weather"
      }
    },
    
    "memory_operations": {
      "enabled": false
    }
  },
  
  "features": {
    "time_injection": true,
    "session_management": true
  }
}
```

**关键字段说明**：

| 字段 | 说明 |
|------|------|
| `text_field` | 回复文本的字段名（默认 `response`） |
| `tool_calls.field` | 工具调用数组的字段名（默认 `tool_calls`） |
| `tool_calls.structure.name_field` | 工具名称字段（默认 `name`） |
| `tool_calls.structure.args_fields` | 参数字段列表，会被合并为 `arguments` |
| `tool_calls.structure.result_field` | 结果字段（默认 `result`） |
| `tool_calls.name_mapping` | ⭐ **工具名称映射**：助手格式 → MileTalk 标准名称 |
| `memory_operations.enabled` | 是否返回记忆操作信息 |

#### 示例：MileTalk 如何使用 capabilities

假设助手返回：
```json
{
  "function_calls": [
    {"type": "CarControl", "domain": "airconditioner", "action": "set_temp", "param": {"delta": 2}}
  ]
}
```

MileTalk 根据 capabilities 自动转换为标准格式：
```json
{
  "name": "car_control",
  "arguments": {"domain": "airconditioner", "action": "set_temp", "param": {"delta": 2}}
}
```

转换规则：
1. 从 `name_field`（即 `type`）读取值 `"CarControl"`
2. 通过 `name_mapping` 转换为 `"car_control"`
3. 从 `args_fields` 收集参数组成 `arguments`

---

## 3. 响应格式兼容性 (ResponseMapper)

### 3.1 兼容性设计理念

不同助手系统可能使用完全不同的响应格式。MileTalk 通过 **ResponseMapper** 机制解决这个问题：

```
助手原始响应              ResponseMapper              MileTalk 标准格式
┌─────────────────┐      ┌─────────────────┐      ┌─────────────────┐
│ {               │      │                 │      │ AssistantResponse│
│   "reply": ..., │  →   │   transform()   │  →   │   .text         │
│   "actions": ...│      │                 │      │   .tool_calls   │
│ }               │      └─────────────────┘      │   .memory_ops   │
└─────────────────┘                               └─────────────────┘
```

### 3.2 三种兼容模式

#### 模式 1：标准格式（推荐新助手使用）

如果助手使用 MileTalk 标准格式，无需自定义 Mapper。

```json
{
  "success": true,
  "response": "好的，已调高空调温度",
  "tool_calls": [
    {
      "name": "car_control",
      "arguments": {"domain": "airconditioner", "action": "set_temp"},
      "result": {"success": true}
    }
  ]
}
```

#### 模式 2：自定义格式 + Capabilities 声明

助手使用自己的格式，但在 `/capabilities` 中声明格式规范。MileTalk 自动生成 Mapper。

```json
// 助手响应（自定义格式）
{
  "success": true,
  "reply": "好的，已调高空调温度",
  "function_calls": [
    {
      "type": "CarControl",
      "domain": "airconditioner",
      "action": "set_temp",
      "param": {"delta": 2}
    }
  ]
}

// /capabilities 声明
{
  "response_format": {
    "text_field": "reply",
    "tool_calls": {
      "field": "function_calls",
      "format": "custom"
    }
  }
}
```

#### 模式 3：完全自定义 Mapper

对于格式复杂的助手，在 MileTalk 端编写自定义 Mapper 类。

```python
# miletalk/assistants/my_assistant/response_mapper.py
class MyAssistantResponseMapper(ResponseMapperBase):
    def extract_text(self, raw: dict) -> str:
        return raw.get("reply", "")
    
    def extract_tool_calls(self, raw: dict) -> List[Dict]:
        # 将自定义格式转换为标准格式
        result = []
        for fc in raw.get("function_calls", []):
            result.append({
                "name": self._map_tool_name(fc["type"]),
                "args": fc.get("param", {}),
                "result": fc.get("result"),
            })
        return result
    
    def _map_tool_name(self, custom_name: str) -> str:
        mapping = {
            "CarControl": "car_control",
            "Navigation": "start_navigation",
            "MediaControl": "music_play",
        }
        return mapping.get(custom_name, custom_name.lower())
```

### 3.3 工具调用格式示例

MileTalk **不强制**要求特定的工具调用格式。以下是常见格式的对比：

| 助手 | 格式示例 |
|------|----------|
| **MileTalk 标准** | `{"name": "car_control", "arguments": {...}}` |
| **SuperMate** | `{"type": "CarControl", "domain": "...", "action": "..."}` |
| **OpenAI 风格** | `{"function": {"name": "...", "arguments": "..."}}` |
| **其他** | 任意格式，通过 Mapper 适配 |

### 3.4 记忆操作（可选）

记忆操作信息是**完全可选**的。大多数黑盒助手不暴露内部记忆状态。

如果助手愿意暴露记忆操作，格式同样是灵活的：

```json
// MileTalk 标准格式
{"type": "add", "content": "用户喜欢26度", "retention_type": "semantic"}

// 自定义格式（需 Mapper）
{"action": "save", "memory": "用户喜欢26度", "kind": "preference"}
```

### 3.5 兼容性最佳实践

| 场景 | 建议 |
|------|------|
| 新开发的助手 | 使用 MileTalk 标准格式 |
| 已有助手（格式简单） | 实现 `/capabilities` 声明格式 |
| 已有助手（格式复杂） | 在 MileTalk 端编写自定义 Mapper |
| 完全黑盒（不暴露工具调用） | 只返回 `response` 文本即可 |

### 3.3 错误响应格式

```json
{
  "success": false,
  "error": "请求超时",
  "error_code": "TIMEOUT",
  "details": {
    "timeout_seconds": 60,
    "retry_after_seconds": 5
  }
}
```

| 错误码 | 说明 |
|--------|------|
| `TIMEOUT` | 请求超时 |
| `INVALID_REQUEST` | 请求格式错误 |
| `USER_NOT_FOUND` | 用户不存在 |
| `SERVICE_UNAVAILABLE` | 服务不可用 |
| `INTERNAL_ERROR` | 内部错误 |

---

## 4. 时间注入机制

### 4.1 为什么需要时间注入？

记忆评估需要模拟跨天的对话场景：
- Day 1：用户说"明天下午3点提醒我开会"
- Day 2：助手应该在下午3点主动提醒

因此，助手必须使用评估框架注入的 `current_time`，而非系统时间。

### 4.2 时间格式

```
ISO 8601 格式：YYYY-MM-DDTHH:MM:SS
示例：2026-01-28T10:30:00
```

### 4.3 助手实现要求

1. **读取 current_time 参数**：从 `/chat` 请求中获取
2. **使用注入时间**：所有时间相关逻辑（提醒、日程、"今天"/"明天"的理解）都应基于此时间
3. **工具返回值**：时间相关的工具（如 get_datetime）应返回注入的时间

```python
# 示例：助手内部的时间获取逻辑
def get_current_time(request_context):
    # 优先使用注入的评估时间
    if request_context.get("current_time"):
        return datetime.fromisoformat(request_context["current_time"])
    # 回退到系统时间
    return datetime.now()
```

---

## 5. 会话与用户管理

### 5.1 用户模型

```
user_id: 用户唯一标识
├── 记忆数据（跨会话持久化）
├── 偏好设置（跨会话持久化）
└── 对话历史
    ├── session_1: [turn_1, turn_2, ...]
    ├── session_2: [turn_1, turn_2, ...]
    └── session_3: [turn_1, turn_2, ...]
```

### 5.2 会话生命周期

```
评估流程：
1. POST /reset        ← 清理历史数据
2. POST /session/start ← 第一天上车
3. POST /chat × N      ← 多轮对话
4. POST /session/end   ← 第一天下车
5. POST /session/start ← 第二天上车（注意 current_time 变化）
6. POST /chat × M      ← 多轮对话
7. ...
```

### 5.3 记忆的跨会话特性

| 数据类型 | 跨会话保留 | 说明 |
|---------|----------|------|
| 语义记忆 | ✅ 保留 | 用户偏好、习惯等 |
| 事件记忆 | ✅ 保留（有时效） | 提醒、计划等 |
| 对话历史 | ❌ 清空 | 新会话不应看到上次对话内容 |

---

## 6. 评估指标与要求

### 6.1 核心评估能力

MileTalk 主要评估以下能力：

| 能力 | 说明 | 示例 |
|------|------|------|
| **偏好记忆** | 记住用户喜好 | "我不吃香菜" → 推荐餐厅时避开 |
| **事件记忆** | 记住用户计划 | "明天开会" → 明天主动提醒 |
| **导航回溯** | 记住去过的地方 | "我上周去哪了" → 准确回答 |
| **主动提醒** | 在合适时机提醒 | 到提醒时间 → 主动告知用户 |

### 6.2 评估通过标准

1. **工具调用正确性**：调用了正确的工具，参数正确
2. **记忆使用准确性**：在应该使用记忆时正确使用了
3. **主动提醒及时性**：在应该提醒时主动提醒了
4. **无幻觉**：不编造不存在的信息

### 6.3 常见扣分项

| 问题 | 说明 |
|------|------|
| 遗忘用户偏好 | 用户说过不吃辣，但推荐了川菜 |
| 错误时间理解 | 用户说"明天"，助手理解成了系统时间的明天 |
| 工具幻觉 | 没有调用工具，但声称已经执行了操作 |
| 信息幻觉 | 编造了用户没说过的信息 |

---

## 7. 实现参考

### 7.1 助手端实现（最小示例）

```python
# 助手端：Flask 实现示例
from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

# 你的助手实例
my_assistant = YourAssistant()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "version": "1.0.0"})

@app.route('/reset', methods=['POST'])
def reset():
    data = request.json
    user_id = data.get("user_id")
    my_assistant.clear_user_data(user_id)
    return jsonify({"success": True})

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    message = data["message"]
    user_id = data["user_id"]
    
    # ⭐ 关键：使用请求中的时间，而非系统时间
    current_time = datetime.fromisoformat(data["current_time"])
    my_assistant.set_time_context(current_time)
    
    # 调用你的助手
    result = my_assistant.process(message, user_id)
    
    return jsonify({
        "success": True,
        "response": result.text,
        # 工具调用（可选，格式可自定义）
        "tool_calls": result.tool_calls,
    })

@app.route('/capabilities', methods=['GET'])
def capabilities():
    """声明响应格式，便于 MileTalk 自动适配"""
    return jsonify({
        "protocol_version": "1.1",
        "assistant_name": "MyAssistant",
        "response_format": {
            "text_field": "response",
            "tool_calls": {
                "enabled": True,
                "field": "tool_calls",
                "format": "standard"  # 或 "custom"
            }
        },
        "features": {
            "time_injection": True
        }
    })
```

### 7.2 MileTalk 端使用

#### 方式 1：直接使用（标准格式）

```python
from miletalk.assistants import create_assistant, AssistantType

assistant = create_assistant(
    AssistantType.GENERIC_API,
    api_endpoint="http://your-assistant:8080",
    user_id="eval_user",
)
```

#### 方式 2：自定义 ResponseMapper

```python
from miletalk.assistants.generic import GenericAPIAdapter, ResponseMapper

# 创建自定义映射器
mapper = ResponseMapper(
    text_field="reply",              # 你的回复字段名
    tool_calls_field="actions",      # 你的工具调用字段名
)

adapter = GenericAPIAdapter(
    api_endpoint="http://your-assistant:8080",
    response_mapper=mapper,
)
```

#### 方式 3：使用预设格式

```python
from miletalk.assistants.generic import GenericAPIAdapter, ResponseMapper

# SuperMate 风格
adapter = GenericAPIAdapter(
    api_endpoint="http://supermate:8080",
    response_mapper=ResponseMapper.supermate_style(),
)

# OpenAI Function Calling 风格
adapter = GenericAPIAdapter(
    api_endpoint="http://my-openai-wrapper:8080",
    response_mapper=ResponseMapper.openai_style(),
)
```

#### 方式 4：完全自定义转换逻辑

```python
from miletalk.assistants.generic import GenericAPIAdapter

class MyAssistantAdapter(GenericAPIAdapter):
    def _transform_response(self, raw_response):
        """完全自定义转换逻辑"""
        from miletalk.assistants import AssistantResponse
        
        # 你的自定义解析逻辑
        return AssistantResponse(
            text=raw_response.get("answer", ""),
            tool_calls=self._parse_my_tool_format(raw_response.get("operations")),
        )
    
    def _parse_my_tool_format(self, operations):
        # 将你的格式转换为标准格式
        ...
```

### 7.3 配置文件方式

```python
# miletalk/config.py
ASSISTANT_TYPE = "generic_api"
GENERIC_API_CONFIG = {
    "api_endpoint": "http://your-assistant:8080",
    "user_id": "miletalk_eval",
    "timeout": 60.0,
    "assistant_name": "MyAssistant",
}
```

---

## 8. 快速接入清单

### 8.1 最小可行实现（MVP）

✅ **必须实现**：
- [ ] `POST /chat` - 接收消息，返回回复（至少包含 `success` 和 `response`）
- [ ] `GET /health` - 健康检查
- [ ] `POST /reset` - 重置用户数据
- [ ] 支持 `current_time` 时间注入

### 8.2 推荐实现

📋 **建议实现**：
- [ ] `GET /capabilities` - 声明响应格式（便于 MileTalk 自动适配）
- [ ] `POST /session/start` - 会话开始
- [ ] `POST /session/end` - 会话结束
- [ ] 在响应中返回工具调用信息（格式自定义，在 capabilities 中声明）

### 8.3 兼容性路径

根据你的情况选择：

| 情况 | 解决方案 |
|------|----------|
| 新开发助手 | 使用 MileTalk 标准响应格式 |
| 已有助手，格式简单 | 实现 `/capabilities` 声明你的格式 |
| 已有助手，格式复杂 | MileTalk 端编写自定义 `ResponseMapper` |
| 完全黑盒（只能返回文本） | 只返回 `response` 即可，MileTalk 会处理 |

### 8.4 验证测试

```bash
# 1. 健康检查
curl http://your-assistant:8080/health

# 2. 重置数据
curl -X POST http://your-assistant:8080/reset \
     -H "Content-Type: application/json" \
     -d '{"user_id": "test_user", "target": "all"}'

# 3. 发送消息（最小请求）
curl -X POST http://your-assistant:8080/chat \
     -H "Content-Type: application/json" \
     -d '{
       "message": "把空调温度调高",
       "user_id": "test_user",
       "current_time": "2026-01-28T10:30:00"
     }'

# 4. 测试时间理解（验证 current_time 是否生效）
curl -X POST http://your-assistant:8080/chat \
     -H "Content-Type: application/json" \
     -d '{
       "message": "今天几号",
       "user_id": "test_user",
       "current_time": "2026-01-28T10:30:00"
     }'
# 期望回复中包含 "1月28日" 或 "28号"（不是系统当前日期）

# 5. 检查能力声明（可选）
curl http://your-assistant:8080/capabilities
```

---

## 9. 附录

### 9.1 完整请求示例

```json
{
  "message": "明天下午3点提醒我去机场接人",
  "user_id": "eval_user_001",
  "session_id": "session_20260128_001",
  "current_time": "2026-01-28T10:30:00"
}
```

> **注意**：请求中不包含用户档案（`user_profile`）。黑盒助手应通过对话逐步了解用户。

### 9.2 完整响应示例

```json
{
  "success": true,
  "response": "好的，我已经为您设置了明天下午3点的提醒：去机场接人。届时我会提前通知您。",
  "tool_calls": [
    {
      "name": "set_reminder",
      "arguments": {
        "time": "2026-01-29T15:00:00",
        "content": "去机场接人",
        "advance_notice_minutes": 30
      },
      "result": {
        "success": true,
        "reminder_id": "rem_20260128_001"
      }
    }
  ],
  "memory_operations": [
    {
      "type": "add",
      "content": "用户明天（2026-01-29）下午3点要去机场接人",
      "retention_type": "episodic",
      "invalid_at": "2026-01-29T16:00:00",
      "metadata": {
        "source": "user_request",
        "related_reminder": "rem_20260128_001"
      }
    }
  ],
  "metadata": {
    "processing_time_ms": 856,
    "model": "gpt-4",
    "tokens_used": 234
  }
}
```

### 9.3 相关文档

- [MileTalk 开发者指南](../AGENT.md)
- [SuperMate 集成架构](../miletalk/assistants/supermate/ARCHITECTURE.md)
- [数据模型定义](../miletalk/core/models.py)

---

## 10. 版本历史

| 版本 | 日期 | 变更说明 |
|------|------|----------|
| v1.0 | 2026-01-28 | 初始版本，定义核心接口规范 |
| v1.1 | 2026-01-28 | 移除请求中的 user_profile；增加 ResponseMapper 机制支持不同响应格式 |

---

**联系方式**：如有问题，请联系 MileTalk 开发团队。
