# SuperMate 评估 API 文档

## 概述

SuperMate 评估 API 提供简单的 HTTP 接口，用于评估系统与 SuperMate 智能助手进行交互。

## 服务地址

```
http://10.158.0.5:8080
```

## 快速开始

### 前置条件

**启动 Redis（端口 6380）**
```bash
# macOS (使用 Homebrew)
brew install redis
/opt/homebrew/opt/redis/bin/redis-server --port 6380 --daemonize yes

# 验证 Redis 运行正常
redis-cli -p 6380 ping  # 应返回 PONG
```

> ⚠️ 注意：默认端口 6379 可能被其他应用（如 Cursor）占用，因此使用 6380 端口。

### 启动服务

**终端 1**
```bash
source venv/bin/activate
./scripts/launch_supermate_service.py
```

**终端 2**
```bash
source venv/bin/activate
python scripts/eval_api_server.py --port 8080 --redis-port 6380
```

---

## API 接口

### 1. 聊天接口

发送消息给 SuperMate，获取响应。

**请求**

```
POST /chat
Content-Type: application/json
```

**请求参数**

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| message | string | ✅ | - | 用户消息 |
| face_id | string | ❌ | "eval_user" | 用户标识 |
| seat | string | ❌ | "driver" | 座位位置 (driver/passenger) |
| current_time | string | ❌ | - | 模拟时间 (ISO 格式，如 "2026-01-14 10:30:00") |

**响应参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| success | boolean | 是否成功 |
| response | string | SuperMate 的文本回复 |
| tool_calls | array | 调用的工具列表 |
| tool_results | array | 工具执行结果（由 eval_api_server 自动回传） |
| event_id | string | 事件 ID |
| processing_time_ms | number | 处理耗时 (毫秒) |
| error | string | 错误信息 (仅失败时) |

---

### 2. 用户上下车

用于显式模拟用户上车/下车。

**请求**

```
POST /face_id
Content-Type: application/json
```

**请求参数**

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| face_id | string | ❌ | "" | 用户标识（为空表示下车） |
| seat | string | ❌ | "driver" | 座位位置 |

**响应参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| success | boolean | 是否成功 |
| face_id | string | 用户标识 |
| seat | string | 座位 |

---

### 3. 重置用户数据

在每次评估前调用，清理上次运行的用户数据（记忆、向量、对话历史等）。

**请求**

```
POST /reset
Content-Type: application/json
```

**请求参数**

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| target | string | ❌ | "all" | 清理目标 |

**target 可选值**

| 值 | 说明 |
|------|------|
| `all` | 清理所有数据（记忆 + 数据库 + 对话历史，随后重新导入默认偏好） |
| `all_fresh` | 清理所有数据（记忆 + 数据库 + 对话历史，不重新导入偏好）【推荐】 |
| `qdrant` | 仅清理 Qdrant 向量记忆 |
| `sqlite` | 仅清理 SQLite 数据库（用户档案等） |
| `conversation` | 仅清理对话历史 |

**响应参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| success | boolean | 是否成功 |
| message | string | 操作结果消息 |
| target | string | 清理目标 |
| error | string | 错误信息 (仅失败时) |

**示例**

```bash
curl -X POST http://localhost:8080/reset \
     -H 'Content-Type: application/json' \
     -d '{"target": "all_fresh"}'
```

**响应**

```json
{
  "success": true,
  "message": "已发送重置命令: clear:all_fresh",
  "target": "all_fresh"
}
```

---

### 4. 健康检查

**请求**

```
GET /health
```

**响应**

```json
{
  "status": "ok",
  "initialized": true
}
```

---

## Python 调用示例

### 基础示例

```python
import requests

# 服务地址
API_URL = "http://10.158.0.5:8080"

def chat(message: str) -> dict:
    """发送消息给 SuperMate"""
    response = requests.post(
        f"{API_URL}/chat",
        json={"message": message},
        headers={"Content-Type": "application/json"}
    )
    return response.json()

# 使用示例
result = chat("把空调温度调高")
print(f"回复: {result['response']}")
print(f"工具调用: {result['tool_calls']}")
print(f"耗时: {result['processing_time_ms']}ms")
```

### 完整示例 (带错误处理)

```python
import requests
from typing import Optional

class SuperMateClient:
    """SuperMate 评估客户端"""
    
    def __init__(self, base_url: str = "http://10.158.0.5:8080"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
    
    def health_check(self) -> bool:
        """检查服务是否可用"""
        try:
            resp = self.session.get(f"{self.base_url}/health", timeout=5)
            return resp.status_code == 200 and resp.json().get("status") == "ok"
        except Exception:
            return False
    
    def chat(self, message: str, face_id: str = "eval_user", 
             seat: str = "driver", timeout: float = 60.0) -> dict:
        """
        发送消息给 SuperMate
        
        Args:
            message: 用户消息
            face_id: 用户标识
            seat: 座位位置
            timeout: 请求超时时间 (秒)
            
        Returns:
            响应字典，包含 success, response, tool_calls 等字段
        """
        try:
            resp = self.session.post(
                f"{self.base_url}/chat",
                json={
                    "message": message,
                    "face_id": face_id,
                    "seat": seat
                },
                timeout=timeout
            )
            return resp.json()
        except requests.Timeout:
            return {"success": False, "error": "请求超时"}
        except requests.RequestException as e:
            return {"success": False, "error": str(e)}


# 使用示例
if __name__ == "__main__":
    client = SuperMateClient()
    
    # 检查服务状态
    if not client.health_check():
        print("❌ 服务不可用")
        exit(1)
    
    print("✅ 服务已就绪")
    
    # 测试用例
    test_cases = [
        "你好",
        "把空调温度调高",
        "导航去最近的加油站",
        "播放周杰伦的歌",
        "明天下午3点提醒我开会"
    ]
    
    for query in test_cases:
        print(f"\n📤 用户: {query}")
        result = client.chat(query)
        
        if result["success"]:
            print(f"📥 SuperMate: {result['response']}")
            if result.get("tool_calls"):
                print(f"🔧 工具调用: {result['tool_calls']}")
            print(f"⏱️  耗时: {result['processing_time_ms']:.0f}ms")
        else:
            print(f"❌ 错误: {result.get('error')}")
```

---

## curl 示例

### 基础请求

```bash
curl -X POST http://10.158.0.5:8080/chat \
     -H 'Content-Type: application/json' \
     -d '{"message": "把空调温度调高"}'
```

### 带用户标识

```bash
curl -X POST http://10.158.0.5:8080/chat \
     -H 'Content-Type: application/json' \
     -d '{"message": "导航去公司", "face_id": "user_001", "seat": "driver"}'
```

### 健康检查

```bash
curl http://10.158.0.5:8080/health
```

---

## 响应示例

### 成功响应

```json
{
  "success": true,
  "response": "好的，已将空调温度调高2度，当前温度为26度。",
  "tool_calls": [
    {
      "function": "set_ac_temperature",
      "arguments": {"temperature": 26}
    }
  ],
  "event_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "processing_time_ms": 1234.56
}
```

### 失败响应

```json
{
  "success": false,
  "error": "请求超时",
  "event_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "processing_time_ms": 30000.00
}
```

---

## 注意事项

1. **首次请求较慢**: 服务首次启动需要加载模型，可能需要 30-60 秒
2. **超时设置**: 建议设置 60 秒以上的超时时间
3. **并发限制**: 建议串行发送请求，避免并发过高
4. **LLM 依赖**: 确保后端 LLM 服务 (配置在 `config/llm.json`) 可访问

---

## 常见问题

### Q: 服务启动失败？

检查：
1. 是否在正确的虚拟环境中: `source supermate_env/bin/activate`
2. 依赖是否安装完整: `pip install -r requirements.txt`
3. LLM 服务是否可访问

### Q: 请求超时？

可能原因：
1. LLM 服务响应慢
2. 首次请求需要加载模型
3. 网络问题

### Q: 返回空响应？

检查：
1. `face_id` 是否已注册
2. 查看服务端日志获取详细错误信息
