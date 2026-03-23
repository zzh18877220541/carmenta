# MileTalk 核心架构模式

## 1. 评估框架与助手分离架构

MileTalk 采用**评估框架与被评估助手分离**的架构，支持评估不同的助手系统。

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         MileTalk 评估框架                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    评估框架层 (Evaluation)                           │   │
│  │  固定不变，负责数据编排和质量评估                                      │   │
│  ├─────────────────────────────────────────────────────────────────────┤   │
│  │  数据编排: screenwriter, time_scheduler, director, user              │   │
│  │  用户生成: profile_generator, scenario_validator                     │   │
│  │  质量评估: reviewer                                                  │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
│                              │                                              │
│                              │ AssistantInterface                           │
│                              ▼                                              │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    助手抽象层 (Assistants)                           │   │
│  │  可插拔替换，被评估的对象                                              │   │
│  ├──────────────────┬──────────────────┬──────────────────────────────┤   │
│  │    Carmenta      │   Generic API    │      Mem0 / RAG / Letta      │   │
│  │   (白盒自研)      │   (协议适配层)     │      / FullContext           │   │
│  ├──────────────────┼──────────────────┼──────────────────────────────┤   │
│  │ • 完全可控       │ • 协议兼容接入   │ • 统一走 GenericAPIAdapter    │   │
│  │ • 内置记忆管理   │ • 响应格式可映射 │ • 可自动拉起本地协议服务器      │   │
│  │ • Skill系统      │ • 工具/记忆由助手决定│ • 各记忆基线只保留差异实现   │   │
│  └──────────────────┴──────────────────┴──────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

**助手类型**：

| 类型 | 说明 | 工具系统 | 记忆管理 | 适用场景 |
|------|------|---------|---------|---------|
| **Carmenta** | 自研白盒助手 | 使用我们的工具 | 内置 manager/recaller | 开发调试、基准测试 |
| **GenericAPI** | 符合协议的任意助手 | 由助手决定 | 由助手决定 | 评估任意符合协议的系统 |
| **Mem0** | mem0 + LLM | 使用我们的工具 | mem0 Cloud | 评估 mem0 记忆能力 |
| **RAG** | 向量检索增强生成 | 使用我们的工具 | FAISS 向量索引 | 评估 RAG 记忆能力 |
| **Letta** | MemGPT 有状态记忆 | 使用我们的工具 | Letta Agent blocks/passages | 评估 Letta 记忆能力 |
| **FullContext** | 长上下文基线 | 使用我们的工具 | 无外部记忆，全量历史加载到上下文窗口 | 大模型长上下文能力基线 |

**核心接口**：

```python
# miletalk/assistants/interface.py
class AssistantInterface(ABC):
    @abstractmethod
    def respond(self, user_input: str, context: AssistantContext, callbacks=None, formatter=None) -> AssistantResponse:
        pass
    
    @property
    @abstractmethod
    def assistant_type(self) -> str:
        pass
```

**协议基线接入**：`Mem0 / RAG / Letta / FullContext` 都通过 `GenericAPIAdapter + 本地协议服务器` 接入，`/capabilities` 声明响应格式，`create_assistant()` 根据 assistant registry 自动补默认配置并在需要时拉起 server。

---

## 2. Workload 驱动的顺序流水线

```
┌────────────────┐    build-workload    ┌────────────────┐      eval       ┌────────────────┐
│  Scheduler +   │ ──────────────────▶  │  WorkloadBundle │ ─────────────▶  │    Pipeline    │
│  Allocator     │     (Stage 1-3)     │   (冻结产物)     │    (回放)        │  (顺序执行)     │
└────────────────┘                      └────────────────┘                  └────────────────┘
```

Pipeline 采用 **build → eval 两步走**模式：

- **build-workload**：三阶段构建（Stage 1 骨架生成 → Stage 2 TestCase 分配 → Stage 3 Screenwriter 脚本生成），产出冻结 `WorkloadBundle`
- **eval**：加载冻结 workload，顺序遍历 scripts，逐 session 执行对话 → review → score

---

## 3. 状态管理与 Source of Truth

| 状态类型 | 存储位置 | 生命周期 |
|---------|---------|---------|
| **用户档案** | `pipeline.py: user_profile` | 流水线开始时生成，全程传递 |
| **脚本调度工厂** | `workload_builder → scheduler` | build-workload 阶段使用 |
| **测试链** | `WorkloadBundle.test_chains` | 冻结后不可变，eval 时只读 |
| **记忆** | `MemoryTools._memories` | 从文件加载，流水线结束时可清空 |
| **导航记录** | `NavigationTools._records` | 从文件加载，流水线结束时可清空 |
| **预存答案** | `AnswerStore` | `data/runtime/answers/` 目录 |

---

## 4. 记忆脚本组（Memory Schedule Group）

```
┌─────────────────────────────────────────────────────────────────────┐
│                     Memory Schedule Group                           │
├─────────────┬─────────────────────────────┬─────────────────────────┤
│  PreSchedule │   StandardSchedule × N      │    MemorySchedule       │
│   (存记忆)    │      (间隔脚本)              │      (回忆)             │
├─────────────┼─────────────────────────────┼─────────────────────────┤
│ 执行顺序: 1  │         2 ~ N+1             │          N+2            │
└─────────────┴─────────────────────────────┴─────────────────────────┘
```

**入队顺序**：Pre → (Standard × N) → Memory

---

## 4.1 Benchmark-Build 按天模板调度

`benchmark-build` 使用 weekday-template 调度策略；非 benchmark 构建仍可保留 `legacy-flat`。核心区别是 benchmark 不再按“先定 session 数，再随机平铺”生成 Stage 1，而是先按自然日展开模板，再把 slot 物化成线性的 `session_id`。

**关键点**：

- 配置粒度从 `SESSION_COUNT` 切到 `DAY_COUNT`
- 工作日 / 周末由 `CALENDAR_ANCHOR_DATE` 推导
- 每个 schedule 会写入 `schedule.template_context`
- `PreSchedule.gap_days` 表示 pre 与 memory 的自然日差
- navigation 的准入从 `min_sessions_before` 扩展为 `min_days_before`
- benchmark 时间由规则式 `BenchmarkTimePlanner` 决定，不再依赖 LLM `time_scheduler`

`template_context` 当前包含：

```json
{
  "layout": "weekday_template",
  "day_index": 8,
  "calendar_date": "2024-06-24",
  "day_type": "workday",
  "slot_tag": "workday_commute_return",
  "time_bucket": "evening",
  "is_optional": false
}
```

这套上下文只服务 benchmark workload 的调度、展示和时间规划；`session_id` 仍然是最终执行顺序，回放协议没有变化。

---

## 5. 导航记忆模块

导航记录流程：`start_navigation(具体地点)` → `Navigator.extract_destination()` 提取模糊地点 → 记录到 `navigation.json`

导航回溯流程：`NavigationSchedule` 阻塞等待历史 session 完成 → 从 `NavigationTools` 查询记录 → 动态构建场景描述

等待条件：`wait_for_session = script_id - pre_link_number`

---

## 6. 答案预存评估系统

所有记忆类型共享**两段式触发 + 答案预存**模式：

```
埋点阶段 (Plant): 用户发言 → Pipeline 捕获 → AnswerStore 保存原文
    ↓（间隔若干 session）
触发阶段 (Trigger): 助手应召回/推理 → Reviewer 读取预存答案 → LLM-as-Judge 比对
```

**记忆类型**：

| 类型 | 埋点 | 触发 | stage 前缀 | AnswerStore 类型 |
|------|------|------|-----------|-----------------|
| 日程记忆 | Pre session | Memory session | `schedule_setup:` / `schedule_recall:` | ScheduleAnswer |
| 偏好记忆 | preference_setup | preference_recall | `preference:` | PreferenceAnswer |
| 程序性记忆 | procedural_setup | procedural_recall | `procedural:` | PreferenceAnswer（复用） |
| 时间冲突 | Pre session | Memory session（用户直接提冲突） | 无 `schedule_recall:` | ScheduleAnswer |
| 导航记忆 | start_navigation 工具调用 | Navigation Topic | N/A | NavigationTools |
| 回避 | 无埋点 | Avoidance Topic | `avoidance:` | AvoidanceAnswer |
| 偏好推理 | 多个 preference_setup | Reasoning Topic | N/A | PreferenceReasoningAnswer |

### 6.1 完整数据流

```
[Setup 阶段] 用户发言
       │
       ▼
  _capture_user_answer()        ← 按 stage 前缀判断类型，逐轮累积 SourcedText
       │
       ▼ (stage 切换 / session 结束)
  _save_schedule_answer()       ← 日程答案写入磁盘
  _save_preference_answer()     ← 偏好/程序性答案写入磁盘
  _init_answer_capture_state()  ← 回避/推理答案直接构造并保存
       │
       ▼
   AnswerStore (data/runtime/answers/)
       │
       ├──→ ReviewerAgent._resolve_ground_truth()    [session 结束后] 构建完整 ground truth
       │         用途：LLM-as-Judge 评判助手记忆质量
       │
       └──→ resolve_ground_truth_for_user()           [触发阶段实时] 构建简化 ground truth
                 用途：注入 User Agent 上下文，让模拟用户有据可依地回应助手回忆
```

### 6.2 两条写入路径

答案写入分两条路径，取决于记忆类型：

**路径 A：逐轮捕获（日程 / 偏好 / 程序性）**

Pipeline 在每轮用户发言后调用 `_capture_user_answer()`，根据当前 stage 前缀决定是否捕获：

- `schedule_setup:` → 累积到 `answer_pre_memories_texts`
- `preference:` 且 `setup_topic_id` 存在 → 累积到 `answer_preference_texts`
- `procedural:` 且 `procedural_setup_topic_id` 存在 → 累积到 `answer_procedural_texts`

每条文本包装为 `SourcedText`（见 §6.3），在列表中持续累积。**持久化时机**：

1. **Stage 切换时**：`_advance_stage_and_flush_answers()` 检测到 stage 变化时，将累积文本调用 `_save_schedule_answer()` / `_save_preference_answer()` 写入磁盘，然后清空累积列表。
2. **Session 结束时**：`_flush_answers()` 兜底，确保不因提前结束而丢失未保存的答案。

**路径 B：直接保存（回避 / 偏好推理）**

这两种类型不需要捕获用户原话，在 `_init_answer_capture_state()` 中直接构造并保存：

- **回避**：从 `AvoidanceSchedule` 的 `false_memory_description` 直接构造 `AvoidanceAnswer`。
- **偏好推理**：从已存在的多个 `PreferenceAnswer` 聚合子偏好 + `expected_super_category`，构造 `PreferenceReasoningAnswer`。

### 6.3 SourcedText 溯源模型

```python
class SourcedText(BaseModel):
    text: str                             # 用户原话
    session_id: int                       # 来源 session
    turn_id: int                          # 来源 turn
    speaker: Literal["user", "assistant"] # 发言者
```

每条被捕获的文本都带溯源信息，用途：

- **Reviewer**：`_format_sourced_texts()` 将溯源信息格式化为 `[Session X, Turn Y]` 标注，帮助 LLM 审核时定位原文出处。
- **HTML 报告**：答案快照（`output/<timestamp>/answers.json`）中保留完整溯源，便于人工回溯。

### 6.4 双消费者：Reviewer 与 User Agent

**消费者 1：ReviewerAgent（session 结束后）**

Pipeline 在每个 session 结束后调用 `reviewer.review(answer_store=self.answer_store)`。Reviewer 内部：

1. `_resolve_ground_truth(session, answer_store)` 根据 schedule 类型查找对应答案，构建**完整 ground truth 文本**（含类型标记、用户原话、时间信息等）。
2. `_extract_trigger_turns(session)` 提取触发阶段的对话轮次。
3. 将 ground truth + trigger turns 注入审核提示词，由 LLM 评判助手表现。

只审核 `trigger_turns`（触发阶段的 turn），Pre session 直接跳过。

**消费者 2：User Agent（触发阶段实时注入）**

Pipeline 在对话过程中，当 `_detect_trigger_and_accumulate()` 检测到当前处于触发阶段时：

1. 调用 `resolve_ground_truth_for_user(answer_store, script)` 生成**简化版 ground truth 摘要**。
2. 将摘要注入 User Agent 的上下文（`confirmed_memories`），让模拟用户能对助手的回忆做出有依据的反馈（确认正确 / 纠正错误）。

### 6.5 反向查找机制（Recall → Setup 映射）

偏好和程序性记忆的 setup/recall 是分开的话题，recall 阶段需要反查到 setup 才能从 AnswerStore 加载答案：

```
preference_recall topic ID → get_preference_recall_setup_id() → setup topic ID → load_preference_answer()
procedural_recall topic ID → get_procedural_recall_setup_id() → setup topic ID → load_preference_answer()
```

查找表由 `build_preference_lookup()` / `build_procedural_lookup()` 构建（带缓存），遍历 `PREFERENCE_TOPICS` / `PROCEDURAL_TOPICS` 的 `linked_recall_topic` 字段建立 `{recall_id → setup_id}` 映射。

### 6.6 触发阶段判定规则

`is_trigger_stage()`（`miletalk/evaluation/testchain/resolver.py`）判断一个 stage 是否为触发阶段，规则如下：

| 条件 | 触发类型 |
|------|---------|
| `primary_binding.payload_kind == "reasoning"`（与 TestChain `primary_case_type == "reasoning"` 对齐） | 整个 session 都是触发 |
| stage 以 `schedule_recall:` 开头 | 日程记忆触发 |
| `scenario_id` 以 `scene_temporal_` 开头 | 时间冲突触发 |
| stage 以 `avoidance:` 开头 | 回避触发 |
| stage 以 `preference:` 开头且存在 recall → setup 映射 | 偏好回忆触发 |
| stage 以 `procedural:` 开头且存在 recall → setup 映射 | 程序性执行触发 |

> **注意**：`ReviewerAgent._extract_trigger_turns()` 内部有一份近似重复的判定逻辑。两处应保持同步。

---

## 7. Skill 系统

Assistant Agent 采用 **Router -> Specialist** 模式。主 Agent 识别问题类型 → 路由到对应 Skill → Skill 独立执行并返回结果。

Skill 定义在 `miletalk/assistants/carmenta/skills/*/SKILL.md` 中。

---

## 8. POI 搜索协议

User Agent 采用**两阶段交互**：先 `search_poi` 请求搜索 → Pipeline 调用高德 API → 再次调用 User Agent 选择地点。确保所有导航目的地来自真实 POI。

---

## 9. 场景验证

`ScenarioValidatorAgent` 通过语义判断验证场景是否适合当前用户档案（家庭状况、生活方式等）。最大重试 10 次。
