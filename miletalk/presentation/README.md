# Presentation Layer - 表示层

表示层负责数据的展示和输出格式化，实现了业务逻辑与输出展示的完全解耦。

## 架构设计

```
┌─────────────────────────────────────┐
│  Presentation Layer (表示层)        │
│  - 控制台输出 (ConsoleOutputFormatter)
│  - HTML导出 (HTMLOutputFormatter)
│  - JSON API (JSONAPIFormatter) [未来]
│  - WebSocket推送 (StreamingFormatter) [未来]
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

- `session_start()` - 会话开始时调用
- `turn_output()` - 输出单个对话轮次
- `session_end()` - 会话结束时调用
- `conversation_complete()` - 所有对话完成时调用
- `finalize()` - 完成所有输出操作

### 多输出支持

`MultiOutputFormatter` 允许同时使用多个格式化器，例如同时输出到控制台和HTML文件。

## 使用示例

### 1. 基本使用（控制台输出）

```python
from miletalk.workflows.pipeline import generate_conversation

# 默认使用控制台输出
conversation = generate_conversation(scripts, tools)
```

### 2. 同时输出到控制台和HTML

```python
from pathlib import Path
from miletalk.workflows.pipeline import generate_conversation

conversation = generate_conversation(
    scripts, 
    tools,
    html_output_dir=Path("./output")  # 指定HTML输出目录
)
```

### 3. 只输出到HTML（不输出到控制台）

```python
from pathlib import Path
from miletalk.workflows.pipeline import generate_conversation

conversation = generate_conversation(
    scripts, 
    tools,
    html_output_dir=Path("./output"),
    enable_console=False  # 禁用控制台输出
)
```

### 4. 使用自定义格式化器

```python
from miletalk.presentation.formatters import ConsoleOutputFormatter, HTMLOutputFormatter
from miletalk.presentation.formatters.base import MultiOutputFormatter
from miletalk.workflows.pipeline import generate_conversation

# 创建自定义格式化器组合
formatters = MultiOutputFormatter([
    ConsoleOutputFormatter(),
    HTMLOutputFormatter(Path("./output1")),
    HTMLOutputFormatter(Path("./output2")),
])

conversation = generate_conversation(
    scripts, 
    tools,
    output_formatter=formatters
)
```

## 已实现的格式化器

### ConsoleOutputFormatter（控制台输出）

**特性：**
- ✅ 彩色输出，不同角色使用不同颜色
- ✅ **特别高亮"我的思考"部分（洋红色）**
- ✅ 清晰的会话和轮次分隔
- ✅ 显示标记和工具调用信息

**颜色方案：**
- 用户：青色
- 助手：绿色
- **思考部分：洋红色（重点高亮）**
- 工具调用：黄色
- 标记：橙黄色

### HTMLOutputFormatter（HTML文件输出）

**特性：**
- ✅ 生成美观的响应式HTML页面
- ✅ 使用渐变色和现代UI设计
- ✅ **特别高亮"我的思考"部分（橙色背景框）**
- ✅ JSON代码块语法高亮
- ✅ 自动保存到指定目录，文件名带时间戳

**样式特点：**
- 响应式设计，适配移动端
- 渐变色标题和会话头部
- 思考部分使用橙色渐变背景框突出显示
- JSON代码块使用深色主题
- 悬停效果和过渡动画

## 未来扩展

### JSONAPIFormatter（JSON API格式化器）

用于Web API，返回结构化的JSON数据供前端使用。

```python
# 未来使用示例
from miletalk.presentation.formatters.json_api import JSONAPIFormatter

formatter = JSONAPIFormatter()
conversation = generate_conversation(scripts, tools, output_formatter=formatter)
api_response = formatter.get_response()
```

### StreamingFormatter（流式格式化器）

通过WebSocket实时推送对话生成进度到前端。

```python
# 未来使用示例
from miletalk.presentation.formatters.streaming import StreamingFormatter

formatter = StreamingFormatter(websocket)
conversation = generate_conversation(scripts, tools, output_formatter=formatter)
```

## 自定义格式化器

如果需要自定义输出格式，只需继承 `OutputFormatter` 基类：

```python
from miletalk.presentation.formatters.base import OutputFormatter
from miletalk.core.models import Turn

class MyCustomFormatter(OutputFormatter):
    def session_start(self, session_id: int, total_sessions: int, scenario_name: str):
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
    
    def finalize(self):
        # 实现你的逻辑
        pass
```

## 设计优势

1. **完全解耦**：业务逻辑与输出格式完全分离
2. **易于扩展**：添加新的输出格式只需实现新的格式化器
3. **灵活组合**：可以同时使用多个格式化器
4. **易于测试**：可以轻松mock格式化器来测试业务逻辑
5. **面向未来**：为Web前端和API做好准备

