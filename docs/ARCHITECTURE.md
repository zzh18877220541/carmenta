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
│  │    Carmenta      │    EverMemOS     │       SuperMate              │   │
│  │   (白盒自研)      │   (黑盒专用)      │      (黑盒通用)               │   │
│  ├──────────────────┼──────────────────┼──────────────────────────────┤   │
│  │ • 完全可控       │ • 调用外部API    │ • 使用我们的工具              │   │
│  │ • 内置记忆管理   │ • 有自己的工具   │ • 记忆管理透明                │   │
│  │ • Skill系统      │ • 记忆是黑盒     │ • 任意LLM                     │   │
│  └──────────────────┴──────────────────┴──────────────────────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

**助手类型**：

| 类型 | 说明 | 工具系统 | 记忆管理 | 适用场景 |
|------|------|---------|---------|---------|
| **Carmenta** | 自研白盒助手 | 使用我们的工具 | 内置 manager/recaller | 开发调试、基准测试 |
| **EverMemOS** | 专用记忆系统 | 有自己的工具 | 黑盒 | 评估专用车机系统 |
| **SuperMate** | 通用记忆系统 | 有自己的工具 | 黑盒 | 评估车载助手 |
| **Mem0** | mem0 + LLM | 使用我们的工具 | mem0 Cloud | 评估 mem0 记忆能力 |
| **GenericAPI** | 符合协议的任意助手 | 由助手决定 | 由助手决定 | 评估任意符合协议的系统 |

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

**SuperMate 集成**（详见 `miletalk/assistants/supermate/ARCHITECTURE.md`）：通过 HTTP API 调用远程服务，支持 `current_time` 时间注入。

---

## 2. 生产者-消费者模式（并行流水线）

```
┌────────────────┐     schedule_queue     ┌──────────────────┐     script_queue      ┌────────────────┐
│   Scheduler    │ ──────────────────────▶│   Screenwriter   │ ────────────────────▶ │    Pipeline    │
│  (Schedule工厂) │    ScriptSchedule      │     (生产者)      │        Script         │    (消费者)     │
└────────────────┘                        └──────────────────┘                       └────────────────┘
```

- **生产者线程**：`producer_thread` 在 `pipeline.py` 中启动
- **消费者**：主线程执行，循环从 `script_queue` 取 Script 生成对话

---

## 3. 状态管理与 Source of Truth

| 状态类型 | 存储位置 | 生命周期 |
|---------|---------|---------|
| **用户档案** | `pipeline.py: user_profile` | 流水线开始时生成，全程传递 |
| **脚本调度工厂** | `scheduler.script_schedule_factory` | 每次流水线重置 |
| **偏好话题状态** | `preference_manager._preference_topic_manager` | 延迟初始化的全局单例 |
| **程序性话题状态** | `preference_manager._procedural_topic_manager` | 延迟初始化的全局单例 |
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
| 日程记忆 | Pre session | Memory session | `pre_memories:` / `memory_topic:` | ScheduleAnswer |
| 偏好记忆 | preference_setup | preference_recall | `preference:` | PreferenceAnswer |
| 程序性记忆 | procedural_setup | procedural_recall | `procedural:` | PreferenceAnswer（复用） |
| 时间冲突 | Pre session | Memory session（用户直接提冲突） | 无 `memory_topic:` | ScheduleAnswer |
| 导航记忆 | start_navigation 工具调用 | NavigationSchedule | N/A | NavigationTools |
| 回避 | 无埋点 | AvoidanceSchedule | `avoidance:` | AvoidanceAnswer |
| 偏好推理 | 多个 preference_setup | PreferenceReasoningSchedule | N/A | PreferenceReasoningAnswer |

**Reviewer 行为**：只审核 `trigger_turns`（触发阶段的 turn），Pre session 直接跳过。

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
