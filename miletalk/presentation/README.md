# Presentation Layer - 表示层

表示层负责数据的展示和输出格式化，实现了业务逻辑与输出展示的完全解耦。

## 架构设计

```
┌─────────────────────────────────────┐
│  Presentation Layer (表示层)        │
│  - 控制台输出 (ConsoleOutputFormatter)
└─────────────────────────────────────┘
              ↓ 被调用
┌─────────────────────────────────────┐
│  Workflow Layer (流程层)             │
│  - pipeline.py                       │
└─────────────────────────────────────┘
```

## 核心概念

### OutputFormatter（输出格式化器）

所有输出格式化器都继承自 `OutputFormatter` 基类，实现统一的接口：

- `user_profile_display()` - 显示用户档案
- `session_start()` - 会话开始时调用
- `turn_output()` - 输出单个对话轮次
- `session_end()` - 会话结束时调用
- `conversation_complete()` - 所有对话完成时调用
- `memory_operation()` - 输出记忆操作
- `finalize()` - 完成所有输出操作

### 多输出支持

`MultiOutputFormatter` 允许同时使用多个格式化器。

## 使用示例

### 1. 基本使用（控制台输出）

```python
from miletalk.workflows.pipeline import generate_conversation

# 默认使用控制台输出
conversation = generate_conversation(scripts, tools)
```

### 2. 使用自定义格式化器

```python
from miletalk.presentation.formatters import ConsoleOutputFormatter, MultiOutputFormatter
from miletalk.workflows.pipeline import generate_conversation

# 创建自定义格式化器
formatter = ConsoleOutputFormatter()

conversation = generate_conversation(
    scripts, 
    tools,
    output_formatter=formatter
)
```

## 已实现的格式化器

### ConsoleOutputFormatter（控制台输出）

**特性：**
- ✅ 彩色输出，不同角色使用不同颜色
- ✅ **特别高亮"我的思考"部分（洋红色）**
- ✅ 清晰的会话和轮次分隔
- ✅ 显示标记和工具调用信息
- ✅ 支持记忆操作输出

**颜色方案：**
- 用户：青色
- 助手：绿色
- **思考部分：洋红色（重点高亮）**
- **调用工具：橙色**
- **工具结果：蓝色**
- 标记：橙黄色

## 自定义格式化器

如果需要自定义输出格式，只需继承 `OutputFormatter` 基类：

```python
from miletalk.presentation.formatters.base import OutputFormatter
from miletalk.core.models import Turn, UserProfile

class MyCustomFormatter(OutputFormatter):
    def user_profile_display(self, user_profile: UserProfile):
        # 实现你的逻辑
        pass
    
    def session_start(self, session_id: int, total_sessions: int, scenario_name: str,
                      start_time=None, end_time=None, memory_topic_time=None):
        # 实现你的逻辑
        pass
    
    def turn_output(self, turn: Turn, turn_id: int):
        # 实现你的逻辑
        pass
    
    def session_end(self):
        # 实现你的逻辑
        pass
    
    def conversation_complete(self, total_sessions: int):
        # 实现你的逻辑
        pass
    
    def memory_operation(self, operation_type: str, details: dict):
        # 实现你的逻辑
        pass
    
    def finalize(self):
        # 实现你的逻辑
        pass
```

## 设计优势

1. **完全解耦**：业务逻辑与输出格式完全分离
2. **易于扩展**：添加新的输出格式只需实现新的格式化器
3. **灵活组合**：可以同时使用多个格式化器
4. **易于测试**：可以轻松 mock 格式化器来测试业务逻辑
