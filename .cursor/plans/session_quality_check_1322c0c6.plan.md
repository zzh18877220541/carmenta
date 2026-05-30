---
name: Session Quality Check
overview: 为会话停止机制实现两种检测：重复内容检测（算法实现）和角色互换检测（LLM Agent 实现），并集成到 pipeline.py 中。
todos:
  - id: create-session-quality-agent
    content: 创建 SessionQualityAgent (miletalk/evaluation/agents/session_quality.py)
    status: in_progress
  - id: create-prompt
    content: 创建角色互换检测 prompt (prompts/SessionQuality/session_quality.md)
    status: pending
  - id: create-session-checker
    content: 创建检测入口函数 (miletalk/evaluation/session_checker.py)
    status: pending
  - id: update-session-model
    content: 更新 Session 模型添加 terminated_early 和 termination_reason 字段
    status: pending
  - id: integrate-pipeline
    content: 在 pipeline.py 的 generate_session() 中集成质量检测
    status: pending
  - id: update-config-exports
    content: 更新 config.py 和 __init__.py 导出配置
    status: pending
isProject: false
---

# 会话质量检测方案

## 架构设计

```mermaid
flowchart TB
    subgraph pipeline [pipeline.py generate_session循环]
        turn[生成一轮对话]
        check{会话质量检测}
        continue[继续下一轮]
        terminate[提前终止会话]
    end
    
    subgraph quality [session_quality.py]
        repetition[重复内容检测<br/>SequenceMatcher算法]
        roleSwap[角色互换检测<br/>SessionQualityAgent]
    end
    
    turn --> check
    check -->|调用| repetition
    check -->|调用| roleSwap
    repetition -->|重复| terminate
    roleSwap -->|角色互换| terminate
    repetition -->|正常| continue
    roleSwap -->|正常| continue
    continue --> turn
```



## 实现方案

### 1. 重复内容检测（算法实现）

使用 `difflib.SequenceMatcher` 计算文本相似度，检测连续轮次内容重复：

- 比较相邻同角色发言的相似度
- 连续 2 次相似度超过阈值（0.85）则判定重复
- 不需要 LLM，纯算法实现

### 2. 角色互换检测（LLM Agent 实现）

创建新的 `SessionQualityAgent`，使用 LLM 进行语义判断：

- 检测用户是否说出助手该说的话（如"我来帮你查询"）
- 检测助手是否说出用户该说的话（如"请问你能帮我吗"）
- 需要理解上下文语义，避免误判引用场景

### 3. 文件结构

```
miletalk/
├── evaluation/
│   ├── agents/
│   │   ├── session_quality.py    # 新增：SessionQualityAgent
│   │   └── __init__.py           # 更新：导出新 agent
│   └── session_checker.py        # 新增：检测入口函数
└── core/
    └── models.py                 # 更新：Session 模型添加终止字段

prompts/
└── SessionQuality/
    └── session_quality.md        # 新增：角色互换检测 prompt
```

---

## 具体实现步骤

### 步骤 1：创建 Session 质量检测 Agent

新建 [miletalk/evaluation/agents/session_quality.py](miletalk/evaluation/agents/session_quality.py)：

```python
class SessionQualityAgent:
    """会话质量检测智能体 - 检测角色互换"""
    
    def check_role_swap(
        self,
        recent_turns: List[Turn],
        callbacks: list = None,
    ) -> Tuple[bool, str]:
        """
        检测角色互换
        
        Returns:
            (has_role_swap, reasoning)
        """
```

Agent 输入：

- 最近 4-6 轮对话内容
- 每轮的 speaker 和 text

Agent 输出（JSON）：

```json
{
  "has_role_swap": false,
  "reasoning": "对话角色正常，用户提问助手回答"
}
```

### 步骤 2：创建角色互换检测 Prompt

新建 [prompts/SessionQuality/session_quality.md](prompts/SessionQuality/session_quality.md)：

提示词要点：

- 定义正常的用户行为（提问、指令、确认）
- 定义正常的助手行为（回答、执行、询问澄清）
- 明确角色互换的判断标准
- 处理特殊情况（如用户引用助手的话不算角色互换）

### 步骤 3：创建检测入口函数

新建 [miletalk/evaluation/session_checker.py](miletalk/evaluation/session_checker.py)：

```python
def should_terminate_session(
    turns: List[Turn],
    callbacks: list = None,
) -> Tuple[bool, str]:
    """
    检测是否应该终止会话
    
    检测项：
    1. 重复内容（算法）
    2. 角色互换（LLM Agent）
    """
    if len(turns) < 4:
        return False, ""
    
    recent_turns = turns[-6:]
    
    # 1. 重复内容检测（算法，快速）
    if _detect_repetition(recent_turns):
        return True, "检测到重复内容"
    
    # 2. 角色互换检测（LLM Agent）
    has_swap, reasoning = session_quality_agent.check_role_swap(recent_turns, callbacks)
    if has_swap:
        return True, f"检测到角色互换: {reasoning}"
    
    return False, ""
```

### 步骤 4：更新 Session 数据模型

修改 [miletalk/core/models.py](miletalk/core/models.py) 的 `Session` 类：

```python
class Session(BaseModel):
    # 现有字段...
    
    # 新增字段
    terminated_early: bool = False
    termination_reason: Optional[str] = None
```

### 步骤 5：集成到 Pipeline

修改 [miletalk/evaluation/pipeline.py](miletalk/evaluation/pipeline.py) 的 `generate_session()` 方法，在 `director.judge_next_stage()` 之后添加质量检测：

```python
# 约第 606 行，在 judge_next_stage 调用后

# 会话质量检测
quality_callbacks = [self.callback_factory.create("session_quality", ...)] if self.callback_factory else None
should_stop, stop_reason = should_terminate_session(session.turns, callbacks=quality_callbacks)
if should_stop:
    if self.formatter:
        self.formatter.session_warning(f"会话异常终止: {stop_reason}")
    session.terminated_early = True
    session.termination_reason = stop_reason
    break
```

### 步骤 6：更新配置和导出

1. 在 [miletalk/config.py](miletalk/config.py) 的 `AGENT_MODELS` 中添加：

```python
"session_quality": "DEEPSEEK",  # 使用便宜的模型即可
```

1. 在 [miletalk/evaluation/agents/**init**.py](miletalk/evaluation/agents/__init__.py) 中导出新 agent

---

## 性能考虑

- **重复检测**：纯算法，几乎零开销
- **角色互换检测**：每轮调用一次 LLM，使用便宜模型（DeepSeek）
- **优化策略**：仅在会话进行到第 4 轮后才开始检测

