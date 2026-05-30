---
name: MileTalk Today Tasks
overview: 针对 MileTalk 评估框架，完成今日的工程待办（适配器集成、偏好解锁分析、会话停止机制、性能监控）和架构待办（评估方案设计）。
todos:
  - id: integrate-generic-adapter
    content: 将 GenericAPIAdapter 集成到 create_assistant() 工厂函数，添加 GENERIC_API 类型
    status: pending
  - id: choose-memory-framework
    content: 选择记忆框架（建议 mem0），创建符合 ASSISTANT_PROTOCOL 的适配服务
    status: pending
  - id: analyze-preference-unlock
    content: 分析偏好解锁多次选中的影响，设计防饱和机制
    status: pending
  - id: implement-session-termination
    content: 在 pipeline.py 中实现会话停止检测（重复内容、角色互换）
    status: pending
  - id: enable-performance-tracking
    content: 确保 profiler 和 token_tracker 在评估中正确启用
    status: pending
  - id: design-evaluation-architecture
    content: 设计工程化预存答案 + LLM-as-Judge 的评估架构
    status: pending
  - id: implement-answer-saving
    content: 实现日程/偏好答案的预存机制
    status: pending
isProject: false
---

# MileTalk 今日开发计划

## 一、工程待办

### 1. 实现适配器并在记忆框架下跑通

**现状分析**：

- `GenericAPIAdapter` 已在 `[miletalk/assistants/generic/adapter.py](miletalk/assistants/generic/adapter.py)` 中实现
- 协议定义在 `ASSISTANT_PROTOCOL.md` 中，包含 `/chat`、`/health`、`/reset`、`/session/start|end`、`/capabilities` 端点
- `ResponseMapper` 支持多种响应格式适配

**待完成**：

1. **集成到工厂函数**
  - 在 `[miletalk/assistants/__init__.py](miletalk/assistants/__init__.py)` 中添加 `GENERIC_API` 类型
  - 添加 `GenericAPIAdapter` 到 `create_assistant()` 工厂
2. **选择并实现记忆框架适配**
  - 推荐选择：[mem0](https://github.com/mem0ai/mem0) - 轻量级、API 友好
  - 创建 `miletalk/assistants/mem0/` 目录
  - 实现符合协议的 HTTP 服务（Flask/FastAPI）
3. **验证端到端流程**
  - 编写测试脚本验证完整评估流程

```python
# 工厂函数扩展示例
class AssistantType(str, Enum):
    CARMENTA = "carmenta"
    EVERMEMOS = "evermemos"
    SUPERMATE = "supermate"
    SUPERMATE_API = "supermate_api"
    GENERIC_API = "generic_api"  # 新增
```

---

### 2. 偏好解锁机制分析

**当前逻辑**（`[preference_manager.py](miletalk/core/preference_manager.py)`）：

```
首次选中偏好话题 → 使用 preference_setup → 解锁话题
再次选中已解锁话题 → 替换为 linked_recall_topic (preference_recall)
```

**问题**：多次选中同一偏好话题时，会一直使用 recall 话题，可能导致：

- 测试场景缺乏多样性
- recall 话题被过度使用

**建议方案**：

- 方案A：限制同一偏好话题的最大选中次数
- 方案B：引入概率机制，已解锁话题有概率被跳过
- 方案C：维护偏好话题选中计数，超过阈值后标记为"已饱和"

---

### 3. 会话停止机制

**现状**：当前无会话质量检测，会话按固定阶段数执行完毕。

**需要实现**：在 `[pipeline.py](miletalk/evaluation/pipeline.py)` 的 `generate_session()` 中添加检测：

```python
def should_terminate_session(session: Session) -> Tuple[bool, str]:
    """检测是否应该终止会话"""
    if len(session.turns) < 4:
        return False, ""
    
    recent_turns = session.turns[-4:]
    
    # 1. 检测重复内容
    if detect_repetition(recent_turns):
        return True, "检测到重复内容"
    
    # 2. 检测角色互换（用户说了助手该说的话，或反之）
    if detect_role_swap(recent_turns):
        return True, "检测到角色互换"
    
    return False, ""
```

**关键检测逻辑**：

- **重复内容**：使用文本相似度（如 Jaccard 或 embedding 相似度）检测连续轮次内容重复
- **角色互换**：检测用户回复中是否包含助手典型表达（如"好的，我来..."），或助手回复中是否包含用户典型提问

---

### 4. 时间和 Token 记录

**现状**：

- `profiler.py`：记录 LLM 调用耗时，通过 `MILETALK_PROFILING=1` 启用
- `token_tracker.py`：记录 Token 使用和费用，通过 `MILETALK_TOKEN_TRACKING=1` 启用

**待完成**：

- 确保在 `run_pipeline.py` 中默认启用这两个功能
- 在评估报告中整合性能数据

---

## 二、架构待办：可行的评估方案设计

### 评估难点

直接使用 SOTA 大模型作为评判器存在问题：

- 如果 SOTA 模型能完美回答，则评估框架失去意义
- 需要证明任务具有挑战性

### 推荐方案：工程化预存答案 + LLM-as-Judge

```
┌─────────────────────────────────────────────────────────────────────┐
│                        评估架构                                      │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Pre-Schedule 阶段（答案生成）                                        │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │ 1. 日程安排：pre_schedule 时保存到 schedules/YYYY-MM-DD.json │    │
│  │ 2. 偏好记录：触发时识别 stage，保存到 preferences/XXX.json   │    │
│  │ 3. 导航历史：已由 carmenta 维护 navigation.json              │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                              ↓                                       │
│  Evaluation 阶段（答案验证）                                          │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │ LLM-as-Judge 读取预存文件，对比助手回复判断正确性              │    │
│  └─────────────────────────────────────────────────────────────┘    │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

### 具体实现

**1. 日程安排评估**

```python
# pre_schedule 执行时
def save_schedule_answer(script: Script, memory_content: str):
    target_date = script.memory_date  # 触发日期
    answer_file = f"answers/schedules/{target_date.strftime('%Y-%m-%d')}.json"
    save_json(answer_file, {
        "date": target_date.isoformat(),
        "content": memory_content,
        "created_at": datetime.now().isoformat(),
    })
```

**2. 偏好记录评估**

偏好的挑战：用户发言不可预测，可能说出预期外的偏好或更新。

```python
# 方案：在首次触发偏好建立时，监听 user turn 内容
def capture_preference_from_user_turn(turn: Turn, topic: PreferenceTopic):
    # 使用 LLM 从用户发言中提取偏好关键信息
    preference_content = extract_preference(turn.text, topic)
    save_json(f"answers/preferences/{topic.id}.json", {
        "topic_id": topic.id,
        "content": preference_content,
        "raw_text": turn.text,
        "session_id": ...,
    })
```

**3. 导航历史评估**

- 直接使用已有的 `navigation.json`

**4. 评估判断**

```python
class EvaluationJudge:
    def judge_schedule(self, assistant_response: str, date: str) -> bool:
        answer = load_json(f"answers/schedules/{date}.json")
        # LLM 判断 assistant_response 是否正确使用了 answer.content
        return llm_judge(assistant_response, answer["content"])
```

---

## 三、后续功能参考（不在今日范围）


| 功能      | 描述             | 优先级 |
| ------- | -------------- | --- |
| 沙盒环境    | 模拟环境反馈（如地锁放不下） | 中   |
| 参与/观察视角 | 记录车主与他人对话      | 低   |
| 反思性记忆   | 偏好聚合与总结能力      | 中   |
| 程序性学习   | 用户自定义工作流       | 低   |
| 日程冲突检测  | 冲突日程的处理        | 中   |


---

## 四、需要考察的操作（Benchmark 指标）


| 操作类型  | 考察内容       | 实现方式    |
| ----- | ---------- | ------- |
| 程序性记忆 | 工作流复用、错误恢复 | 多轮对话追踪  |
| 时间推理  | 相对时间计算     | 预存答案对比  |
| 静态检索  | 基本记忆召回     | 预存答案对比  |
| 主动对齐  | 无命令时的主动行为  | 行为日志分析  |
| 动态更新  | 记忆更新识别     | 多版本答案追踪 |
| 回避    | 不编造不存在的信息  | 负向测试用例  |


