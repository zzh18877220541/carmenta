# 🤖 MileTalk Developer Handoff Guide

> **警告**：本文档面向 AI 助手。在修改任何代码之前，必须先阅读本文档。

---

## 1. 🗺️ 全局代码地形图 (The Map)

```
/home/zzh/carmenta/datasets/
│
├── scripts/
│   └── run_pipeline.py          # [入口] 唯一运行入口，所有超参数在此配置
│
├── miletalk/                     # [核心包] 业务逻辑实现
│   │
│   ├── evaluation/               # [评估框架层] ⭐ 数据编排和质量评估（固定不变）
│   │   ├── __init__.py           # 评估框架入口
│   │   ├── pipeline.py           # [评估流水线] EvaluationPipeline 类
│   │   ├── scheduler.py          # [调度器] 创建脚本调度计划
│   │   └── agents/               # [评估Agents] 数据编排和质量评估
│   │       ├── __init__.py
│   │       ├── screenwriter.py   # [编剧] 生成对话脚本
│   │       ├── time_scheduler.py # [时间调度] 为脚本填充时间
│   │       ├── director.py       # [导演] 判断对话阶段进展
│   │       ├── user.py           # [用户] 模拟用户发言
│   │       ├── profile_generator.py  # [用户档案] 生成用户画像
│   │       ├── scenario_validator.py # [场景验证] 验证场景适配
│   │       ├── reviewer.py       # [审核] 评审助手质量
│   │       └── world_knowledge.py # [世界知识] 生成工具返回值
│   │
│   ├── assistants/               # [助手抽象层] ⭐ 可插拔的助手实现
│   │   ├── __init__.py           # 助手工厂 create_assistant()
│   │   ├── interface.py          # AssistantInterface 抽象基类
│   │   │
│   │   ├── carmenta/             # [Carmenta] 自研白盒助手
│   │   │   ├── __init__.py
│   │   │   ├── assistant.py      # CarmentaAssistant 实现
│   │   │   ├── manager.py        # [记忆管理] 判断增删改记忆
│   │   │   ├── recaller.py       # [记忆召回] 召回相关记忆
│   │   │   ├── navigator.py      # [导航] 提取导航目的地
│   │   │   └── skills/           # [Skill系统] 专家技能模块
│   │   │       ├── __init__.py
│   │   │       ├── base.py       # SkillDefinition 基类
│   │   │       ├── registry.py   # SkillRegistry 注册表
│   │   │       └── navigation_history/
│   │   │           └── SKILL.md  # 导航历史 Skill 定义
│   │   │
│   │   ├── evermemos/            # [EverMemOS] 专用记忆系统适配器
│   │   │   ├── __init__.py
│   │   │   └── adapter.py        # EverMemOSAdapter 实现
│   │   │
│   │   ├── supermate/            # [SuperMate] 通用记忆系统（详见 ARCHITECTURE.md）
│   │   │   ├── __init__.py
│   │   │   ├── ARCHITECTURE.md   # ⭐ SuperMate 集成架构文档
│   │   │   ├── API.md            # SuperMate API 文档
│   │   │   ├── adapter.py        # SuperMateAPIAdapter（通过 API 调用）
│   │   │   ├── api_client.py     # HTTP 客户端
│   │   │   ├── response_parser.py # 响应解析器
│   │   │   ├── tool_mapper.py    # 工具格式映射器
│   │   │   └── assistant.py      # SuperMateAssistant（使用 MileTalk 工具）
│   │   │
│   │   ├── mem0/                 # [Mem0] mem0 + LLM 记忆助手
│   │   │   ├── server.py         # HTTP 服务器（符合 ASSISTANT_PROTOCOL）
│   │   │   ├── Dockerfile        # 容器化配置
│   │   │   └── README.md         # 使用说明
│   │   │
│   │   └── generic/              # [GenericAPI] 通用 HTTP API 适配器
│   │       └── adapter.py        # GenericAPIAdapter + ResponseMapper
│   │
│   ├── agents/                   # [已弃用] ⚠️ 向后兼容，重定向到新位置
│   │   └── __init__.py           # 发出弃用警告并重定向
│   │
│   ├── workflows/                # [已弃用] ⚠️ 向后兼容，重定向到新位置
│   │   └── __init__.py           # 发出弃用警告并重定向
│   │
│   ├── skills/                   # [已弃用] ⚠️ 向后兼容，重定向到 carmenta/skills
│   │   └── __init__.py           # 发出弃用警告并重定向
│   │
│   ├── core/                     # [核心层] 数据模型与工具（所有助手共享）
│   │   ├── models.py             # [数据模型] 所有 Pydantic 模型定义
│   │   ├── memorytools.py        # [记忆工具] 记忆的增删改查操作
│   │   ├── navigationtools.py    # [导航工具] 导航记录的增删改查操作
│   │   ├── tools.py              # [助手工具] 所有 assistant 可调用的工具
│   │   ├── preference_manager.py # [偏好管理] ⚠️ 有状态的单例
│   │   ├── time_utils.py         # [时间工具] 相对日期解析
│   │   ├── repair.py             # [修复] JSON修复工具
│   │   └── output_patches.py     # [补丁] LLM输出修复链
│   │
│   ├── presentation/             # [表现层] 输出管理
│   │   ├── output_manager.py     # [输出管理] ⚠️ 统一输出入口
│   │   └── formatters/
│   │       ├── base.py           # [格式化基类] OutputFormatter抽象类
│   │       └── console.py        # [控制台输出] 彩色输出，线程安全
│   │
│   ├── config.py                 # [配置中心] 路径、颜色、LLM、助手配置
│   ├── llm.py                    # [LLM工厂] get_llm()
│   ├── resgistry.py              # [注册表] 场景/话题加载
│   │
│   └── utils/                    # [工具层] 开发辅助工具
│       ├── profiler.py           # [性能监控] LLM调用计时
│       ├── token_tracker.py      # [Token追踪] Token使用统计
│       └── checkpoint.py         # [状态保存] Pipeline断点恢复
│
├── prompts/                      # [提示词] 所有Agent的提示词模板
│   ├── Screenwriter/
│   │   ├── screenwriter_standard.md
│   │   ├── screenwriter_pre.md
│   │   └── screenwriter_memory.md
│   ├── TimeScheduler/
│   │   ├── time_scheduler_standard.md
│   │   ├── time_scheduler_pre.md
│   │   └── time_scheduler_memory.md
│   ├── Navigator/
│   │   ├── navigator_extract.md  # 导航目的地提取
│   │   └── navigator_recall.md   # 导航记录回溯
│   ├── User/
│   │   ├── user_standard.md      # 标准/记忆/导航场景
│   │   └── user_pre.md           # Pre场景（处理pre_memories）
│   ├── Assistant/assistant.md
│   ├── Director/director.md
│   ├── Manager/manager.md
│   ├── Recaller/recaller.md
│   ├── Reviewer/reviewer.md
│   ├── ProfileGenerator/profile_generator.md
│   └── ScenarioValidator/scenario_validator.md
│
├── data/                         # [静态数据] YAML/JSON 配置文件
│   ├── scenarios.yaml            # 场景
│   ├── topics.yaml               # 通用话题
│   ├── preference_topic.yaml     # 偏好话题
│   ├── runtime/
│   │   ├── contacts.json         # 通讯录（动态积累，运行时生成）
│   │   ├── navigation.json       # 导航数据
│   │   └── memories.json         # 记忆数据
│   ├── memories.json             # 运行时记忆存储（会被清空）
│   └── navigation.json           # 导航记录存储
│   # 注：工具话题从 tools.py 动态生成，无需 tool_topics.yaml
│
└── output/                       # [输出目录] 自动生成的时间戳子目录
    └── yyyy-mm-dd-hh-mm-ss/
        ├── conversation.json     # 对话数据
        ├── user_profile.json     # 用户档案
        ├── script.log            # 脚本日志
        ├── pipeline.log          # 流水线日志
        └── agents/               # 各Agent的提示词记录
            ├── user/
            ├── assistant/
            └── ...
```

---

## 2. 🏗️ 核心架构模式 (Architecture Patterns)

### 2.0 评估框架与助手分离架构 ⭐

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

**SuperMate 集成说明**（详见 `miletalk/assistants/supermate/ARCHITECTURE.md`）：

SuperMate 有两种使用方式：
1. **SuperMateAPIAdapter**：通过 HTTP API 调用远程 SuperMate 服务（推荐）
2. **SuperMateAssistant**：使用 MileTalk 的工具（用于对比测试）

```
MileTalk 评估框架                      SuperMate 服务
┌─────────────────┐                   ┌─────────────────┐
│ SuperMateAPI    │  HTTP POST /chat  │ eval_api_server │
│ Adapter         │ ─────────────────→│                 │
│                 │  {"message": ..., │      ↓ Redis    │
│                 │   "current_time": │ supermate_      │
│                 │   "2026-01-14"}   │ service         │
└─────────────────┘                   └─────────────────┘
```

关键特性：
- **时间注入**：通过 `current_time` 参数控制 SuperMate 的时间感知
- **工具映射**：`SuperMateToolMapper` 将 SuperMate 工具格式转换为标准格式
- **黑盒记忆**：无法获取 SuperMate 内部的记忆操作

**核心接口**：

```python
# miletalk/assistants/interface.py

class AssistantInterface(ABC):
    @abstractmethod
    def respond(
        self,
        user_input: str,
        context: AssistantContext,
        callbacks: list = None,
        formatter = None,
    ) -> AssistantResponse:
        """生成助手回复"""
        pass
    
    @property
    @abstractmethod
    def assistant_type(self) -> str:
        """助手类型: 'carmenta' | 'evermemos' | 'supermate'"""
        pass
```

**使用方式**：

```python
# 在 config.py 中配置
ASSISTANT_TYPE = "carmenta"  # 或 "evermemos" 或 "supermate"

# 或在代码中创建
from miletalk.assistants import create_assistant, AssistantType

assistant = create_assistant(
    AssistantType.CARMENTA,
    memory_tools=memory_tools,
    navigation_tools=navigation_tools,
)
```

### 2.1 生产者-消费者模式（并行流水线）

```
┌────────────────┐     schedule_queue     ┌──────────────────┐     script_queue      ┌────────────────┐
│   Scheduler    │ ──────────────────────▶│   Screenwriter   │ ────────────────────▶ │    Pipeline    │
│  (Schedule工厂) │    ScriptSchedule      │     (生产者)      │        Script         │    (消费者)     │
└────────────────┘                        └──────────────────┘                       └────────────────┘
        │                                          │                                         │
        │ create_schedule()                        │ run()                                   │ generate_session_from_script()
        │ 创建 Standard/Pre/Memory                 │ 随机选择话题                             │ 调用 User/Assistant/Director
        │ Schedule 并入队                           │ 调用 TimeScheduler                       │ 调用 Manager/Recaller
        ▼                                          │ 生成 Script 并入队                       │ 生成 Session
    schedule_queue                                 ▼                                         ▼
                                             script_queue                               Conversation
```

**关键队列**：
- `scheduler.script_schedule_factory.schedule_queue`: 存放 ScriptSchedule（由 Scheduler 生产）
- `screenwriter.script_queue`: 存放 Script（由 Screenwriter 生产，Pipeline 消费）

**线程模型**：
- **生产者线程**：`producer_thread` 在 `pipeline.py` 中启动
- **消费者**：主线程执行，循环从 `script_queue` 取 Script 生成对话

### 2.2 状态管理与 Source of Truth

| 状态类型 | 存储位置 | 生命周期 | 说明 |
|---------|---------|---------|------|
| **用户档案** | `pipeline.py: user_profile` | 流水线开始时生成，全程传递 | 由 `profile_generator` 生成或外部传入 |
| **脚本调度工厂** | `scheduler.script_schedule_factory` | 每次流水线重置 | ⚠️ 必须通过 `reset_schedule_factory()` 重置 |
| **偏好话题状态** | `preference_manager._preference_topic_manager` | 延迟初始化的全局单例 | 跟踪话题解锁状态 |
| **时间状态** | `screenwriter.pre_time`, `screenwriter.memory_topic_time` | Screenwriter 实例级 | 跨脚本传递时间 |
| **记忆** | `MemoryTools._memories` | 从文件加载，流水线结束时可清空 | 字典存储 |
| **导航记录** | `NavigationTools._records` | 从文件加载，流水线结束时可清空 | 字典存储，用于记录和回溯 |

### 2.3 记忆脚本组（Memory Schedule Group）

当选择生成记忆脚本时，会创建一组关联的脚本：

```
┌─────────────────────────────────────────────────────────────────────┐
│                     Memory Schedule Group                           │
├─────────────┬─────────────────────────────┬─────────────────────────┤
│  PreSchedule │   StandardSchedule × N      │    MemorySchedule       │
│   (存记忆)    │      (间隔脚本)              │      (回忆)             │
├─────────────┼─────────────────────────────┼─────────────────────────┤
│ 执行顺序: 1  │         2 ~ N+1             │          N+2            │
└─────────────┴─────────────────────────────┴─────────────────────────┘
              ◄──────── insert_number ────────►
```

**入队顺序**：Pre → (Standard × N) → Memory
**不优雅的硬编码**：agent 无法很好处理 memory_topic_time = start_time + insert_number + 1，因此选择把insert_number先加 1 再送进去

### 2.4 导航记忆模块（Navigation Memory）

导航记忆模块负责记录和回溯用户的导航行为。

#### 2.4.1 数据模型

```python
class NavigationRecord(BaseModel):
    """导航记录数据模型"""
    id: str                      # UUID
    destination: str             # 模糊地点描述（如"健身房"、"花店"）
    timestamp: datetime          # 导航行为发生的时间
    metadata: dict               # 额外元数据
        # - original_destination: 原始具体 POI 名称（如"舒适堡健身中心"）
        # - session_id, turn_id: 记录来源

class NavigationSchedule(ScriptSchedule):
    """导航回忆场景调度"""
    user_time_expression: str    # "上周五"、"昨天"（用户说的时间）
    pre_link_number: int         # 用户说的时间对应往前多少天（1-7）
    correct: bool                # 用户记得的时间是否正确
    # target_session_index: [废弃] 等待条件在 screenwriter 中基于 script_id 动态计算
    destination: str             # 目的地（阻塞等待后填充）
    actual_time_expression: str  # 实际访问时间表达（correct=False时与user不同）
    actual_date: datetime        # 实际访问的日期时间
    is_ready: bool               # 地点信息是否已填充
```

#### 2.4.2 概率分配

三种脚本类型的概率分配（配置于 `run_pipeline.py`）：
- `standard_ratio = 1 - memory_ratio - navigation_ratio`
- `memory_ratio`: 使用记忆脚本的概率
- `navigation_ratio`: 使用导航脚本的概率（仅在 7 个会话后可用）

#### 2.4.3 工作流程

**导航记录流程**：
```
Assistant 调用 start_navigation(具体地点) 
    → Navigator.extract_destination() 提取模糊地点类型
    → 记录到 navigation.json（destination=模糊地点，metadata.original_destination=具体地点）
```

**导航回溯流程（阻塞等待模式）**：
```
┌──────────────────────────────────────────────────────────────────────┐
│ 1. ScriptScheduleFactory 创建 NavigationSchedule                      │
│    - 随机 pre_link_number (1-7)                                       │
│    - 随机 correct (True/False)                                        │
│    - 生成 user_time_expression（如"三天前"、"上周五"）                 │
│    - ⚠️ 不再计算 target_session_index（废弃）                         │
├──────────────────────────────────────────────────────────────────────┤
│ 2. Screenwriter 检测到 NavigationSchedule 后动态计算等待条件           │
│    - wait_for_session = script_id - pre_link_number                  │
│    - 意义：第N个script对应Day N，pre_link天前是Day (N - pre_link)     │
├──────────────────────────────────────────────────────────────────────┤
│ 3. 阻塞等待                                                           │
│    - 使用 NavigationSyncState.condition.wait()                        │
│    - 等待 sessions_completed >= wait_for_session                      │
├──────────────────────────────────────────────────────────────────────┤
│ 4. Pipeline 消费者完成会话后通知                                       │
│    - NavigationSyncState.notify_session_complete()                    │
├──────────────────────────────────────────────────────────────────────┤
│ 5. 等待结束后从 NavigationTools 查询导航记录                           │
│    - user_date = pre_time + 1天 - pre_link_number天                   │
│    - 查询 nav_tools.query_by_date(user_date)                          │
│    - 填充 destination, actual_date, actual_time_expression            │
├──────────────────────────────────────────────────────────────────────┤
│ 6. 继续生成 Script（场景描述被动态替换）                                │
└──────────────────────────────────────────────────────────────────────┘
```

**等待条件计算示例**：
```
script_id = 10, pre_link_number = 3
→ wait_for_session = 10 - 3 = 7
→ 意义：Day 10 的 3 天前是 Day 7，需要等待 session 7 完成
```

**导航脚本生成（场景描述动态构建）**：

Screenwriter 在处理 NavigationSchedule 时，会动态构建场景描述：

```python
# correct=True 时：
description = "用户询问{时间}去过的{地点}，助手搜索导航信息给出正确导航。"
# 示例：用户询问昨天去过的健身房，助手搜索导航信息给出正确导航。

# correct=False 时：
description = "用户询问{时间}去过的{错误地点}（实际去的是{正确地点}），助手搜索导航信息并纠正用户的记忆。"
# 示例：用户询问昨天去过的商场（实际去的是健身房），助手搜索导航信息并纠正用户的记忆。
```

#### 2.4.4 目的地提取规则

Navigator Agent 将具体 POI 名称转换为模糊地点类型：

| 输入（具体POI） | 输出（模糊类型） |
|----------------|------------------|
| 杭州西湖银泰城 | 商场 |
| 浙江大学紫金港校区 | 学校 |
| 舒适堡健身中心 | 健身房 |
| 叮咚鲜花西湖店 | 花店 |
| 家/回家 | 家 |
| 公司/上班 | 公司 |

### 2.5 工厂模式

- `PromptLoggingCallbackFactory`: 为不同 Agent 创建独立的提示词记录回调
- `ScriptScheduleFactory`: 创建不同类型的 ScriptSchedule（包括 Navigation）

### 2.6 单例模式（延迟初始化）

```python
# preference_manager.py
_preference_topic_manager: Optional[PreferenceTopicManager] = None

def get_preference_topic_manager() -> PreferenceTopicManager:
    global _preference_topic_manager
    if _preference_topic_manager is None:
        from miletalk.resgistry import PREFERENCE_TOPICS
        _preference_topic_manager = PreferenceTopicManager(PREFERENCE_TOPICS)
    return _preference_topic_manager
```

### 2.7 场景验证（Scenario Validation）

场景验证确保随机选取的场景适合当前用户档案。

**工作流程**：
```
┌─────────────────────────────────────────────────────────────┐
│ 1. scheduler.random_extract_scenario() 随机选取场景          │
├─────────────────────────────────────────────────────────────┤
│ 2. scheduler._validate_scenario() 调用 ScenarioValidator    │
│    - 传入场景信息和用户档案                                   │
│    - Agent 进行语义判断（家庭状况、生活方式等）                │
├─────────────────────────────────────────────────────────────┤
│ 3. 验证结果处理                                              │
│    - 通过 → 返回场景                                         │
│    - 失败 → 移除该场景，重试选取（最多 10 次）                │
└─────────────────────────────────────────────────────────────┘
```

**验证规则**（由 ScenarioValidator Agent 语义判断）：
- 家庭状况：涉及子女的场景需用户有子女
- 生活方式：通勤场景需用户有工作
- 宽松判断：只排除明显不合理的情况

**配置**：
- 最大重试次数：`MAX_SCENARIO_VALIDATION_RETRIES = 10`（scheduler.py）
- Agent 模型：`scenario_validator`（llmconfig.py）

### 2.8 Skill 系统（专家技能模式）

Assistant Agent 采用 **Router -> Specialist** 模式，将复杂的垂直领域逻辑封装为独立的 Skill。

**架构图**：
```
┌─────────────────────────────────────────────────────────────────────┐
│                    Assistant Agent (Skill System)                    │
├─────────────────────────────────────────────────────────────────────┤
│  用户输入: "我3天前去哪儿了"                                          │
│      ↓                                                              │
│  主 Agent 识别为导航历史问题                                          │
│      ↓                                                              │
│  调用 activate_navigation_history(query="我3天前去哪儿了")          │
│      ↓                                                              │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │ [Skill: navigation_history]                                  │   │
│  │   1. calculate_date("2026-01-10", "3天前") → "2026-01-07"   │   │
│  │   2. query_navigation_by_date("2026-01-07") → [健身房]      │   │
│  │   3. 生成回复                                                │   │
│  └─────────────────────────────────────────────────────────────┘   │
│      ↓                                                              │
│  返回: "您3天前去了健身房"                                           │
└─────────────────────────────────────────────────────────────────────┘
```

**Skill 目录结构**：
```
miletalk/skills/
├── __init__.py
├── base.py                    # Skill 基类
├── registry.py                # Skill 加载与路由
└── navigation_history/        # [导航历史 Skill]
    ├── __init__.py
    └── SKILL.md               # 核心定义 (YAML + Markdown SOP)
```

**Skill 定义格式**（SKILL.md）：
```yaml
---
name: navigation_history
description: 当用户询问过去去过哪里...
tools:
  - calculate_date
  - query_navigation_by_date
  - query_navigation_by_destination
---

# SOP 指令（Markdown）
...
```

**工具分类**：

| 工具类型 | 说明 | 示例 |
|---------|------|------|
| **基础工具** | 主 Agent 直接使用 | `car_control`, `search_poi`, `get_weather` |
| **Skill 专用工具** | 只在 Skill 内使用 | `calculate_date`, `query_navigation_by_date` |
| **Skill 激活器** | 路由到对应 Skill | `activate_navigation_history` |

**优势**：
1. **主提示词精简**：复杂逻辑剥离，Token 更少
2. **上下文隔离**：Skill 执行时专注于特定任务
3. **可扩展性**：新增 Skill 只需添加 SKILL.md

### 2.9 POI 搜索协议（两阶段交互）

User Agent 在需要具体地点时，采用**两阶段交互协议**，确保所有提及的地点都来自真实的高德 API 搜索结果，防止 LLM 编造虚假地址。

**协议流程**：

```
┌─────────────────────────────────────────────────────────────────────┐
│ 第一阶段：用户请求搜索                                                │
├─────────────────────────────────────────────────────────────────────┤
│  User Agent 判断需要具体地点                                          │
│      ↓                                                              │
│  返回 type="search_poi" 请求:                                        │
│  {                                                                  │
│    "type": "search_poi",                                            │
│    "category": "restaurant",                                        │
│    "keywords": "川菜",                                               │
│    "city": "杭州",                                                   │
│    "near": "work"                                                   │
│  }                                                                  │
├─────────────────────────────────────────────────────────────────────┤
│ Pipeline 处理                                                        │
├─────────────────────────────────────────────────────────────────────┤
│  Pipeline._build_poi_candidates()                                    │
│      ↓ 调用 address_provider.search_poi_candidates()                 │
│      ↓ 返回 [{poi_id, name, address, category}, ...]                │
├─────────────────────────────────────────────────────────────────────┤
│ 第二阶段：用户选择地点                                                │
├─────────────────────────────────────────────────────────────────────┤
│  再次调用 User Agent，传入 poi_candidates                             │
│      ↓                                                              │
│  返回 type="say" 并附带 poi_id:                                      │
│  {                                                                  │
│    "type": "say",                                                   │
│    "text": "帮我导航到外婆家(西湖店)吧",                              │
│    "poi_id": "poi_1"                                                │
│  }                                                                  │
└─────────────────────────────────────────────────────────────────────┘
```

**关键文件**：

| 文件 | 职责 |
|-----|------|
| `prompts/User/user_standard.md` | 定义协议格式和规则 |
| `miletalk/evaluation/pipeline.py` | `_build_poi_candidates()` 执行 POI 搜索 |
| `miletalk/evaluation/agents/user.py` | `_normalize_action()` 规范化输出 |
| `miletalk/core/address_provider.py` | `search_poi_candidates()` 调用高德 API |

**Pipeline 处理逻辑**（`pipeline.py` 约 775-800 行）：

```python
user_action = user.generate_action(...)  # 第一次调用

if user_action.get("type") == "search_poi":
    # 执行真实的 POI 搜索
    poi_candidates = self._build_poi_candidates(user_action, user_profile)
    
    # 再次调用用户 LLM，传入搜索结果
    user_action = user.generate_action(..., poi_candidates=poi_candidates)
    
    # 保险措施：如果 LLM 仍返回 search_poi，自动选第一个
    if user_action.get("type") == "search_poi":
        user_action = {"type": "say", "text": f"就去{poi_candidates[0]['name']}吧。"}
```

**设计目的**：
- 防止用户 LLM 编造虚假地点名称
- 确保所有导航目的地都是高德 API 返回的真实 POI
- 保证后续导航调用的地址可被正确解析

---

## 3. 🧩 功能-文件映射表 (Feature Location Map)

### 核心流程

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 运行入口 | `scripts/run_pipeline.py` | `main()` |
| 并行流水线 | `miletalk/workflows/pipeline.py` | `generate_pipeline()` |
| 脚本调度创建 | `miletalk/workflows/scheduler.py` | `ScriptScheduleFactory.create_schedule()` |
| 脚本生成 | `miletalk/agents/screenwriter.py` | `ScreenwriterAgent.run()` |
| 话题随机选择 | `miletalk/agents/screenwriter.py` | `random_select_topics()` |
| 时间调度 | `miletalk/agents/time_scheduler.py` | `TimeSchedulerAgent.schedule_time()` |
| 单会话生成 | `miletalk/workflows/pipeline.py` | `generate_session_from_script()` |
| 阶段判断 | `miletalk/agents/director.py` | `DirectorAgent.judge_next_stage()` |
| 场景验证 | `miletalk/agents/scenario_validator.py` | `ScenarioValidatorAgent.validate()` |

### 记忆管理

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 记忆增删改 | `miletalk/core/memorytools.py` | `MemoryTools.execute_operations()` |
| 记忆召回（Carmenta专用） | `miletalk/assistants/carmenta/recaller.py` | `RecallerAgent.recall()` |
| 记忆管理判断（Carmenta专用） | `miletalk/assistants/carmenta/manager.py` | `MemAgent.run()` |
| 单轮记忆处理 | `miletalk/evaluation/pipeline.py` | `process_memory_for_turn()` |

### 导航管理

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 导航记录增删查 | `miletalk/core/navigationtools.py` | `NavigationTools` |
| 目的地提取 | `miletalk/agents/navigator.py` | `NavigatorAgent.extract_destination()` |
| 时间解析与回溯 | `miletalk/agents/navigator.py` | `NavigatorAgent.recall_navigation()` |
| 导航回忆调度创建 | `miletalk/workflows/scheduler.py` | `ScriptScheduleFactory.create_navigation_schedule()` |
| 导航脚本生成（阻塞等待） | `miletalk/agents/screenwriter.py` | `ScreenwriterAgent.run_navigation_schedule()` |
| 导航同步状态 | `miletalk/agents/screenwriter.py` | `NavigationSyncState` |
| 单轮导航处理 | `miletalk/workflows/pipeline.py` | `process_navigation_for_turn()` |

### 助手工具调用与 Skill 系统

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 所有工具定义 | `miletalk/core/tools.py` | `ALL_TOOLS`, `TOOL_MAP` |
| 工具注入 | `miletalk/core/tools.py` | `set_navigation_tools()`, `set_current_time()` |
| 通讯录管理 | `miletalk/core/tools.py` | `_load_contacts()`, `_add_contact()` |
| Skill 基类 | `miletalk/skills/base.py` | `SkillDefinition` |
| Skill 注册表 | `miletalk/skills/registry.py` | `SkillRegistry`, `get_skill_registry()` |
| Skill 执行 | `miletalk/agents/assistant.py` | `AssistantAgent._run_skill()` |
| 工具调用循环 | `miletalk/agents/assistant.py` | `AssistantAgent._run_tool_loop()` |
| 世界知识生成 | `miletalk/agents/world_knowledge.py` | `WorldKnowledgeAgent.generate_result()` |

### 质量审核

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 记忆调用质量审核 | `miletalk/agents/reviewer.py` | `ReviewerAgent.review()` |

### 输出管理

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 统一输出 | `miletalk/presentation/output_manager.py` | `OutputManager` |
| 提示词记录 | `miletalk/presentation/output_manager.py` | `PromptLoggingCallback` |
| 控制台输出 | `miletalk/presentation/formatters/console.py` | `ConsoleOutputFormatter` |
| 审核结果输出 | `miletalk/presentation/formatters/console.py` | `ConsoleOutputFormatter.review_output()` |

### 数据加载

| 功能 | 文件 | 变量/函数 |
|-----|------|----------|
| 场景列表 | `miletalk/resgistry.py` | `SCENARIOS` |
| 通用话题 | `miletalk/resgistry.py` | `TOPICS` |
| 工具话题 | `miletalk/resgistry.py` | `TOOL_TOPICS`（从 tools.py 动态生成）|
| 偏好话题 | `miletalk/resgistry.py` | `PREFERENCE_TOPICS` |
| 所有工具 | `miletalk/core/tools.py` | `ALL_TOOLS`, `get_all_tools()` |

### 地址生成与 POI 搜索

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 地址提供者接口 | `miletalk/core/address_provider.py` | `AddressProviderInterface` |
| 高德地图 API 客户端 | `miletalk/core/amap_client.py` | `AMapClient` |
| 高德地图 API 提供者 | `miletalk/core/address_provider.py` | `AMapAddressProvider` |
| 获取地址提供者单例 | `miletalk/core/address_provider.py` | `get_address_provider()` |
| 用户档案生成 | `miletalk/evaluation/agents/profile_generator.py` | `ProfileGeneratorAgent` |
| POI 搜索（两阶段协议） | `miletalk/evaluation/pipeline.py` | `_build_poi_candidates()` |
| 用户动作规范化 | `miletalk/evaluation/agents/user.py` | `_normalize_action()` |

### 性能监控

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 性能监控核心 | `miletalk/utils/profiler.py` | `Profiler` |
| 计时回调集成 | `miletalk/presentation/output_manager.py` | `PromptLoggingCallback._record_start/end()` |
| 启用检查 | `miletalk/utils/profiler.py` | `is_profiling_enabled()` |

### Checkpoint（状态保存与恢复）

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 状态数据结构 | `miletalk/utils/checkpoint.py` | `PipelineState` |
| 状态保存/恢复 | `miletalk/utils/checkpoint.py` | `CheckpointManager.save/load()` |
| 状态提取 | `miletalk/utils/checkpoint.py` | `extract_state_from_pipeline()` |
| 状态恢复 | `miletalk/utils/checkpoint.py` | `restore_pipeline_from_state()` |

---

## 4. ⚠️ 技术债与硬编码 (Patches & Hardcodes)

### 4.1 🔴 补丁：Memory 脚本首阶段首轮强制唤醒词

**位置**：`miletalk/agents/user.py:153-162`

```python
# 补丁：memory 脚本的第一个阶段（memory_topic）且是 session 的第一个 turn，用户直接说唤醒词
# 后续 turn 即使 memory_topic 开头也让用户正常回答
is_first_turn_of_session = len(session.turns) == 0
if schedule_type == "memory" and stage_index == 0 and is_first_turn_of_session:
    print(f"👤 [{timestamp}] [memory脚本首阶段·首轮] 自动返回唤醒词: \"面壁同学。\"")
    return Turn(
        id=turn_id,
        speaker="user",
        text="面壁同学。",  # ⚠️ 硬编码的唤醒词
    )
```

**说明**：memory 场景的第一个阶段是用户唤醒助手，**仅在 session 的第一个 turn** 时不调用 LLM，直接返回硬编码文本。后续 turn 即使仍在 memory_topic 阶段也会正常调用 LLM 生成用户回复。
**原因**：不强制说唤醒词容易导致用户说出与记忆不符的信息，但是如果把记忆提供给用户又很容易导致用户泄露正确答案。
**后续优化**：应该会选择依旧半硬编码：（1）面壁同学（2）用户记得大致内容但是询问具体信息[TODO]（3）用户忘记但是被助手提醒之后选择接受[TODO]。

### 4.2 🟡 硬编码：导航固定地点排除

**位置**：
- `miletalk/agents/screenwriter.py` (`run_navigation_schedule` 方法)

```python
# 固定地点列表（用户不会去这些地方"回忆导航"）
FIXED_DESTINATIONS = {"家", "学校", "公司"}

# 查询时排除固定地点
valid_records = [r for r in records if r.destination not in FIXED_DESTINATIONS]
```

**规则**：
1. 固定地点（家、学校、公司）不会被选作导航回忆的目的地
2. 导航回忆只针对非日常固定路线的地点

**原因**：用户不需要回忆"回家"、"去公司"这类熟悉路线。

### 4.3 🟡 补丁：ManagerAgent 输出 reason 字段内双引号预处理

**位置**：`miletalk/core/memorytools.py` (`_preprocess_reason_field` 方法)

```python
def _preprocess_reason_field(self, text: str) -> str:
    """预处理 ManagerAgent 输出中的 reason 字段，将内部的双引号替换为单引号"""
    import re
    pattern = r'(reason\s*=\s*")([^"]*)"([^"]*)"'
    
    def replace_inner_quotes(match):
        prefix = match.group(1)
        before = match.group(2)
        after = match.group(3)
        return prefix + before + "'" + after + '"'
    
    while re.search(pattern, text):
        text = re.sub(pattern, replace_inner_quotes, text)
    return text
```

**说明**：ManagerAgent 的 `reason` 字段有时会包含双引号（如 `reason="用户说"我喜欢吃苹果""`），导致正则表达式解析失败。此补丁在解析前将 reason 字段内部的双引号替换为单引号。

**原因**：LLM 输出不可控，无法保证 reason 字段内容不包含双引号。

**后续优化**：考虑使用更稳定的 JSON 解析方式，或在提示词中强调 reason 字段不得包含双引号。

## 5. 📝 开发规范与禁忌 (Rules of Engagement)

> ⚠️ **重要**：每次完成代码修改后，必须立即执行 `git add` 和 `git commit` 提交更改，防止代码意外丢失！

### 5.1 版本控制规范

| ✅ 正确做法 | ❌ 禁止做法 |
|-----------|-----------|
| 每次修改后立即 `git add && git commit` | 完成多个修改后才一次性提交 |
| 使用清晰的中文 commit message | 使用模糊或无意义的提交信息 |
| 按功能/模块分批提交 | 将不相关的修改混在一个 commit |

**提交频率**：
- 完成一个功能点 → 立即提交
- 修复一个 bug → 立即提交
- 修改配置或文档 → 立即提交
- **绝不等待**，避免代码丢失

### 5.2 输出规

| ✅ 正确做法 | ❌ 禁止做法 |
|-----------|-----------|
| 使用 `OutputManager` 保存文件 | 直接使用 `open()` 写文件 |
| 使用 `_pipeline_log()` 记录流水线日志 | 直接 `print()` 重要日志 |
| 使用 `PromptLoggingCallback` 记录提示词 | 手动拼接提示词到文件 |

### 5.3 线程安全

| 模块 | 保护机制 |
|-----|---------|
| `OutputManager` | `self._lock = threading.Lock()` |
| `ConsoleOutputFormatter` | `self._output_lock = threading.Lock()` |
| `_pipeline_log()` | `_pipeline_log_lock = threading.Lock()` |

**规则**：所有共享输出必须通过上述线程安全的入口。

### 5.4 新增 Agent 规范

1. 在 `miletalk/agents/` 下创建文件
2. 在 `prompts/AgentName/` 下创建提示词 `.md` 文件
3. 在 `OutputManager.AGENT_NAMES` 列表中添加 agent 名称（否则提示词记录会自动创建目录）
4. 在 `config.py` 的 `AGENT_MODELS` 和 `AGENT_TEMPERATURES` 中配置模型参数
5. Agent 类需要接受 `callbacks` 参数以支持提示词记录
6. **调用 Agent 时必须传入 callbacks 参数**，确保提示词被记录到 checkpoint

```python
# Agent 定义
def some_method(self, ..., callbacks: list = None):
    config = {}
    if callbacks:
        config["callbacks"] = callbacks
    result = self.chain.invoke(payload, config=config if config else None)

# 调用时传入 callbacks（在 pipeline.py 中）
result = some_agent.some_method(
    ...,
    callbacks=callback_factory.create_callbacks("agent_name", session_id, turn_id)
)
```

### 5.5 配置修改规范

所有配置集中在 `miletalk/config.py`：

| 配置项 | 修改位置 |
|-------|---------|
| 对话组数量 | `config.py: PipelineConfig.NUMBER_OF_CONVERSATION_GROUPS` |
| 记忆脚本概率 | `config.py: PipelineConfig.MEMORY_RATIO` |
| 导航回忆脚本概率 | `config.py: PipelineConfig.NAVIGATION_RATIO` |
| 插入脚本数量范围 | `config.py: PipelineConfig.INSERT_RANGE` |
| 记忆文件路径 | `config.py: PipelineConfig.MEMORY_FILE` |
| 导航记录文件路径 | `config.py: PipelineConfig.NAVIGATION_FILE` |
| 是否启用导航记录 | `config.py: PipelineConfig.ENABLE_NAVIGATION_RECORDING` |
| 结束时清空导航记录 | `config.py: PipelineConfig.CLEAR_NAVIGATION_ON_EXIT` |
| 话题选择数量 | `config.py: PipelineConfig.TOPIC_COUNTS` |
| Checkpoint 启用 | `config.py: PipelineConfig.ENABLE_CHECKPOINT` |
| Checkpoint 间隔 | `config.py: PipelineConfig.CHECKPOINT_INTERVAL` |
| Checkpoint 恢复路径 | `config.py: PipelineConfig.CHECKPOINT_PATH` |
| 审核推理展示长度 | `config.py: PipelineConfig.REVIEW_REASONING_MAX_LENGTH` |
| 调度器详细输出 | `config.py: PipelineConfig.VERBOSE_SCHEDULER` |
| 输出目录 | `config.py: OUTPUT_DIR` |
| LLM 模型/温度 | `config.py: AGENT_MODELS`, `AGENT_TEMPERATURES` |
| 颜色配置 | `config.py: COLORS` |

### 5.6 数据模型修改规范

1. 所有模型定义在 `miletalk/core/models.py`
2. 使用 `model_config = ConfigDict(extra="forbid")` 禁止额外字段
3. 修改模型字段后，检查所有使用该模型的 Agent 提示词

### 5.7 Pydantic 模型 JSON 序列化规范

```python
# ❌ 错误：中文会变成 \u4e2d\u6587
content = conversation.model_dump_json(indent=2)

# ✅ 正确：保留中文原文
import json
content = json.dumps(conversation.model_dump(mode="json"), indent=2, ensure_ascii=False)
```

### 5.8 提示词修改规范

1. 提示词文件在 `prompts/` 目录下
2. 使用 Jinja2 模板语法（通过 LangChain 的 `ChatPromptTemplate`）
3. 变量用 `{variable_name}` 格式
4. 修改提示词后运行测试验证输出格式
5. **KVCache 优化结构**：提示词必须遵循以下结构以支持 API 层面的缓存
   - `## 输入信息` 或 `## 输入变量` 之前：静态规则、定义（会被缓存）
   - `## 输入信息` 或 `## 输入变量` 之后：动态变量，使用 XML 标签包裹

### 5.9 KVCache 优化规范

**工作原理**：
```
┌─────────────────────────────────────────────────────────────────┐
│                     提示词结构                                   │
├─────────────────────────────────────────────────────────────────┤
│  # 角色定义                                                      │
│  ## 规则说明                        ← system message（被缓存）    │
│  ## 输出格式                                                     │
│  ...                                                            │
├─────────────────────────────────────────────────────────────────┤
│  ## 输入信息                        ← 分隔标记                    │
├─────────────────────────────────────────────────────────────────┤
│  <user_text>                                                    │
│  {user_text}                        ← human message（每次变化）  │
│  </user_text>                                                   │
│  <memories>                                                     │
│  {memories}                                                     │
│  </memories>                                                    │
└─────────────────────────────────────────────────────────────────┘
```

**核心函数**（`miletalk/llm.py`）：
```python
# 拆分提示词为 system + human 两部分
def split_prompt_for_kvcache(prompt_content: str) -> Tuple[str, str]

# 创建支持 KVCache 的 ChatPromptTemplate
def create_kvcache_prompt(prompt_content: str) -> ChatPromptTemplate

# 从文件加载并自动应用 KVCache 优化
def load_prompt_with_kvcache(prompt_path: Path) -> ChatPromptTemplate

# 获取 LLM 实例
def get_llm(provider: str, temperature: float, ...) -> ChatOpenAI
```

**使用方式**：
```python
# ❌ 旧方式（不支持缓存）
self.prompt = ChatPromptTemplate.from_template(self._load_prompt_from_file("xxx.md"))

# ✅ 新方式（支持 KVCache）
from miletalk.llm import load_prompt_with_kvcache
self.prompt = load_prompt_with_kvcache(PROMPTS_DIR / "xxx.md")
```

**分隔标记**：
- `## 输入信息`
- `## 输入变量`
- `## Input`

**性能提升**：
- DeepSeek API：自动 prefix caching，相同前缀命中缓存
- OpenAI API：自动 prompt caching
- 预期减少 30-50% token 计算量

### 5.10 调试技巧

```bash
# 查看完整的提示词记录
ls output/yyyy-mm-dd-hh-mm-ss/agents/

# 查看脚本生成顺序
cat output/yyyy-mm-dd-hh-mm-ss/script.log

# 查看流水线执行日志
cat output/yyyy-mm-dd-hh-mm-ss/pipeline.log

# 启用性能监控（分析 LLM 调用耗时）
MILETALK_PROFILING=1 python scripts/run_pipeline.py

# 实时查看性能日志
tail -f output/yyyy-mm-dd-hh-mm-ss/profiling.log
```

### 5.11 性能监控

**启用方式**：
```bash
MILETALK_PROFILING=1 python scripts/run_pipeline.py
```

**输出位置**：`output/{timestamp}/profiling.log`

**输出内容**：
- 实时记录每次 LLM 调用（Agent、耗时、tokens、会话/轮次）
- 最终统计报告（按 Agent 汇总、最慢调用排行）

**示例输出**：
```
[   5.2s] user                  2.31s [S1/T1] (4532 tokens)
[   8.1s] assistant             2.89s [S1/T1] (5438 tokens)
[  10.3s] director              0.71s [S1/T1] (1283 tokens)
```

### 5.12 Checkpoint（断点恢复）

**用途**：调试导航等需要 7+ 会话的功能时，避免每次从头运行。

**启用方式**：
```python
# run_pipeline.py
ENABLE_CHECKPOINT = True         # 启用 checkpoint
CHECKPOINT_INTERVAL = 5          # 每 5 个会话自动保存
CHECKPOINT_PATH = None           # 从头开始
```

**恢复运行**：
```python
# 设置恢复路径
CHECKPOINT_PATH = "output/2026-01-04-14-41-11/checkpoint.json"
```

**自动保存时机**：
- 每 N 个会话自动保存（N = CHECKPOINT_INTERVAL）
- Ctrl+C 中断时自动保存

**保存内容**：
- 用户档案（user_profile）
- 已完成的对话（conversation）
- 记忆状态（memories）
- 导航记录（navigation_records）
- 配置参数（config）

**注意**：调度队列不保存，恢复时会重新生成剩余的 Schedule。

---

## 6. 📋 快速检查清单

在修改代码前，问自己：

- [ ] 是否需要重置 `script_schedule_factory`？→ 调用 `reset_schedule_factory()`
- [ ] 是否涉及文件输出？→ 使用 `OutputManager`
- [ ] 是否涉及控制台打印？→ 使用 `ConsoleOutputFormatter` 或 `_pipeline_log()`
- [ ] 是否修改了数据模型？→ 检查提示词和 Agent 代码
- [ ] 是否需要传递 `user_profile`？→ 确保在整个调用链中传递
- [ ] 是否修改了场景过滤逻辑？→ 检查 `ScenarioValidator` Agent
- [ ] 是否新增了 Agent？→ 更新 `llmconfig.py` 和 `OutputManager.AGENT_NAMES`

---

## 7. 🐛 已知问题与修复

### 7.1 ✅ 已修复：NavigationSchedule 死锁问题

**问题描述**：
当 `NAVIGATION_RATIO = 1.0`（100% 导航调度）时，会导致死锁。

**原因**：
1. `_can_use_navigation()` 使用 `schedule_count`（创建计数）而非完成计数
2. 第 7 个 schedule 创建时 `schedule_count = 7 >= 7`，满足条件被创建为 NavigationSchedule
3. 但此时只完成了 6 个会话
4. NavigationSchedule 的 `target_session_index` 可能 >= 7，需要等待自己完成
5. 死锁

**修复**：
1. **`_can_use_navigation()`**：使用 `schedule_count - 1` 检查（当前 schedule 不算完成）
2. **废弃 `target_session_index`**：不再在 scheduler 中计算
3. **动态等待条件**：在 screenwriter 中基于 `script_id - pre_link_number` 计算

**修复后的时序**：
- 第 7 个 schedule：`7 - 1 = 6 >= 7` ❌ → Standard
- 第 8 个 schedule：`8 - 1 = 7 >= 7` ✅ → 可以是 Navigation

### 7.2 ✅ 已修复：NavigationSchedule 等待条件改进

**问题描述**：
原 `target_session_index` 在 scheduler 中计算，语义不清晰且可能导致等待条件不准确。

**原因**：
- `target_session_index = pre_link_number` 假设 NavigationSchedule 在特定位置
- 但实际上 NavigationSchedule 可能在任何位置
- 导致等待条件计算不准确

**修复**（2026-01-05）：
1. **废弃 `target_session_index`**：模型字段改为 `Optional[int]`
2. **简化 scheduler**：只生成 `pre_link_number`、`correct`、`user_time_expression`
3. **动态计算等待条件**：在 `screenwriter.run_navigation_schedule()` 中基于 `script_id` 计算

```python
# screenwriter.py
wait_for_session = script_id - schedule.pre_link_number
# 意义：第 N 个 script 对应 Day N，pre_link 天前是 Day (N - pre_link)
```

**改进效果**：
- 等待条件语义清晰：等待"用户说的时间"对应的 session 完成
- 支持任意位置的 NavigationSchedule
- 避免潜在的死锁和竞态条件

---

## 8. 📝 提示词路由机制

以下 Agent 根据 `schedule_type` 使用不同的提示词：

### Screenwriter
| schedule_type | 提示词文件 |
|---------------|-----------|
| standard | `screenwriter_standard.md` |
| pre | `screenwriter_pre.md` |
| memory | `screenwriter_memory.md` |
| navigation | `screenwriter_standard.md`（动态修改 scenario.description） |

### TimeScheduler
| schedule_type | 提示词文件 |
|---------------|-----------|
| standard | `time_scheduler_standard.md` |
| pre | `time_scheduler_pre.md` |
| memory | `time_scheduler_memory.md` |

### User
| schedule_type | 提示词文件 |
|---------------|-----------|
| standard | `user_standard.md` |
| memory | `user_standard.md` |
| navigation | `user_standard.md` |
| pre | `user_pre.md` |

**User 提示词差异**：
- `user_standard.md`：简洁版，只关注当前场景和阶段演绎
- `user_pre.md`：包含 pre_memories 处理逻辑，明确主线（当前场景）/副线（pre_memories）关系

---

*最后更新：2026-02-04*

**更新记录**：

### 2026-02-04（位置模拟导航系统 & POI 搜索协议文档）⭐

**位置模拟导航系统**：实现基于导航路线的车辆位置模拟。

**新增/修改文件**：
- `miletalk/core/models.py`: 新增 `Location`、`Stage` 数据模型，`Script.stages` 类型改为 `List[Stage]`
- `miletalk/core/amap_client.py`: 
  - 新增 v5 API 支持（`plan_driving_route_v5`、`navigate_to_v5`）
  - 新增位置状态管理（`set_stage_locations`、`get_current_location`、`advance_stage`）
  - `RouteResult` 新增 `polyline` 字段和 `sample_waypoints()` 方法
- `miletalk/evaluation/pipeline.py`: 
  - 新增 `_get_origin_info`、`_get_random_origin`、`_fill_navigation_waypoints` 方法
  - Session 开始时初始化位置状态，导航调用时填充途径点
- `miletalk/core/tools.py`: `get_current_location` 改为从位置状态管理器获取
- `prompts/Screenwriter/*.md`: 新增 `origin_type` 字段（`home`/`work`/`random`）

**工作流程**：
```
Screenwriter 生成 stages + origin_type
    → Pipeline 解析 origin_type → 从 user_profile 或高德 API 获取起点
    → 第一次 start_navigation 调用 → v5 API 获取 polyline → 采样途径点填充 stages
    → get_current_location → 根据当前 stage_index 返回位置
    → Director 判断阶段变化 → advance_stage()
```

**POI 搜索协议文档**：新增 2.9 节详细说明 User Agent 的两阶段 POI 搜索交互协议。

---

### 2026-01-31（Mem0 适配 & 新记忆系统接入指南）⭐

**教训总结**：接入新的记忆系统时，遵循**最小侵入原则**。

**错误做法**（避免）：
- 复制整个第三方仓库到项目中
- 过度封装：创建 Adapter → Manager → Client 多层包装
- 重复定义工具（与 `miletalk.core.tools` 重复）
- 手动编写 OpenAI Function Calling 格式的工具定义列表

**正确做法**：
1. **使用 pip 安装**：`pip install mem0ai`，不要复制仓库代码
2. **单文件实现**：只创建一个 `server.py`，直接调用第三方 API
3. **复用已有工具**：使用 `miletalk.core.tools.get_tool_by_name()` 执行工具
4. **动态生成工具定义**：使用 `convert_to_openai_function` 从 LangChain 工具转换
5. **遵循协议**：实现 `ASSISTANT_PROTOCOL.md` 定义的 HTTP 端点
6. **使用 GenericAPIAdapter**：符合协议的服务可直接用 `GENERIC_API` 类型

**新记忆系统接入清单**：
```
miletalk/assistants/<new_system>/
├── server.py      # HTTP 服务器，实现协议端点
├── Dockerfile     # 容器化配置
└── README.md      # 使用说明
```

**必须实现的端点**：
- `GET /health` - 健康检查
- `POST /reset` - 重置用户数据
- `POST /chat` - 核心对话（含 current_time 时间注入）

**工具定义**：从 `miletalk.core.tools` 动态生成，不要手写：
```python
from langchain_core.utils.function_calling import convert_to_openai_function
from miletalk.core.tools import get_all_tools

def get_openai_tools():
    tools = get_all_tools()
    return [{"type": "function", "function": convert_to_openai_function(t)} for t in tools]
```

**工具执行**：调用 `miletalk.core.tools` 而不是重新实现：
```python
from miletalk.core.tools import get_tool_by_name, set_current_time

def execute_tool(name, args, current_time):
    set_current_time(current_time)
    tool = get_tool_by_name(name)
    return tool.invoke(args)
```

**配置新助手类型**：
1. 在 `miletalk/assistants/__init__.py` 的 `AssistantType` 枚举中添加
2. 在 `miletalk/config.py` 的 `get_assistant_config()` 中添加配置
3. 如果符合协议，直接使用 `GenericAPIAdapter`

### 2026-01-16（SuperMate 会话上下车 & 全量清理）⭐

**SuperMate 端**：
- 新增 `/face_id` 上下车接口（显式注册/清除用户）
- `/reset` 新增 `all_fresh`：清理记忆/数据库/对话历史但不重新导入默认偏好
- TTS 事件关联增加 `query_id/s_session_id` 兜底，避免丢回复

**MileTalk 端**：
- 评估启动时对 SuperMate 使用 `all_fresh` 清理
- 每个 session 开始/结束模拟上车/下车（`start_session` / `end_session`）
- API Client 支持 `send_face_id()`，Adapter 显式触发上车/下车

### 2026-01-14（真实地址生成系统）⭐

**新增 AddressProvider 模块**：解决 user_profile 中地址可能不真实的问题。

**架构设计**：
```
┌─────────────────────────────────────────────────────────────────────┐
│                    ProfileGeneratorAgent                             │
├─────────────────────────────────────────────────────────────────────┤
│  第一阶段：LLM 生成                                                   │
│  - 姓名、年龄、性别、职业                                              │
│  - 偏好信息、车辆信息                                                  │
│  - 选择城市（北京/上海/杭州/深圳/广州/成都）                            │
├─────────────────────────────────────────────────────────────────────┤
│  第二阶段：AddressProvider 填充真实地址                                │
│  - home_address: 真实小区地址                                         │
│  - work_address: 真实写字楼地址                                        │
│  - frequent_places: 真实 POI 地址（健身房、超市、餐厅等）               │
└─────────────────────────────────────────────────────────────────────┘
```

**地址数据源（优先级从高到低）**：
1. **高德地图 API**：需要设置 `AMAP_API_KEY` 环境变量
   - 免费额度：每日 30 万次
   - 自动缓存到 `data/address_cache/`
2. **本地预置数据**：6 个城市的真实 POI 数据（从高德地图获取）
   - 支持城市：北京、上海、杭州、深圳、广州、成都
   - 每个城市包含：5 个住宅小区、5 个写字楼、7 个常去地点

**新增文件**：
- `miletalk/core/address_provider.py`: 地址提供者模块
  - `AddressProviderInterface`: 抽象接口
  - `AMapAddressProvider`: 高德地图 API 实现
  - `LocalAddressProvider`: 本地预置数据实现
  - `CombinedAddressProvider`: 组合提供者（带回退机制）

**修改文件**：
- `miletalk/evaluation/agents/profile_generator.py`: 重构为两阶段生成，支持 formatter 输出
- `miletalk/evaluation/pipeline.py`: 传入 formatter 以输出地址选取过程
- `miletalk/presentation/formatters/console.py`: 新增地址选取输出方法

**控制台输出示例**：
```
  📍 [地址选取] 城市: 杭州 | 数据源: 本地预置数据
    ✓ 住宅: 绿城西溪诚园
      杭州市西湖区文三路199号
    ✓ 办公: 阿里巴巴西溪园区
      杭州市余杭区文一西路969号
    ✓ 健身房: 健身房
      杭州市西湖区文二西路551号威尔士健身
    ✓ 超市: 超市
      杭州市西湖区文一西路588号银泰城盒马鲜生
    ✓ 咖啡厅: 咖啡厅
      杭州市西湖区文三路121号星巴克
    ── 共选取 5 个真实地址 ──
```

**ConsoleOutputFormatter 新增方法**：
- `address_selection_start(city, use_api)`: 地址选取开始
- `address_selection_result(address_type, name, address, from_cache)`: 地址选取结果
- `address_selection_fallback(reason, fallback_city)`: 地址选取回退
- `address_selection_complete(total_count)`: 地址选取完成

**使用方式**：
```python
# 默认使用真实地址（推荐）
profile_generator = ProfileGeneratorAgent(llm, use_real_addresses=True)

# 生成时传入 formatter 以输出地址选取过程
profile = profile_generator.generate_profile(formatter=console_formatter)

# 如需禁用真实地址（完全依赖 LLM）
profile_generator = ProfileGeneratorAgent(llm, use_real_addresses=False)
```

**配置高德地图 API**（可选，用于获取更多样的地址）：
```bash
# 在 .env 文件中添加
AMAP_API_KEY=your_amap_api_key
```

---

### 2026-01-14（SuperMate API 集成 & 时间注入）⭐

**SuperMate 端修改**：
- `scripts/eval_api_server.py`: 添加 `current_time` 参数支持
- `processing/.../chat_processor.py`: 提取并传递 `eval_current_time`
- `agents/intention_agent_router.py`: 启用时间注入，注入系统消息
- `agents/planner_router.py`: 确保 `eval_current_time` 传递给工具
- `tools/.../datetime_tools.py`: `GetDateTime` 支持使用注入时间

**MileTalk 端重构**：
- 将 `api_adapter.py` 拆分为 `adapter.py` + `api_client.py` + `response_parser.py` + `tool_mapper.py`
- 新增 `ARCHITECTURE.md` 文档，详细描述 SuperMate 集成架构

**时间注入数据流**：
```
context.current_time → SuperMateAPIAdapter → HTTP /chat 
→ eval_api_server → Redis metadata → chat_processor 
→ intention_agent_router → planner_router → GetDateTime.call()
```

---

### 2026-01-13（评估框架与助手分离架构）⭐

**重大架构重构**：将评估框架与被评估助手分离，支持评估不同的助手系统。

**新增目录结构**：
- `miletalk/evaluation/`: 评估框架层
  - `pipeline.py`: EvaluationPipeline 类
  - `agents/__init__.py`: 导出评估相关 Agent
- `miletalk/assistants/`: 助手抽象层
  - `interface.py`: AssistantInterface 抽象基类、AssistantContext、AssistantResponse
  - `carmenta/`: Carmenta 自研白盒助手
  - `evermemos/`: EverMemOS 专用记忆系统适配器
  - `supermate/`: SuperMate 通用记忆系统

**三种助手类型**：
1. **Carmenta** (白盒): 自研助手，完全可控，内置 Skill 系统
2. **EverMemOS** (黑盒专用): 调用外部 API，有自己的工具和记忆系统
3. **SuperMate** (黑盒通用): 使用我们的工具，记忆管理透明

**配置变更**：
- `config.py` 新增 `ASSISTANT_TYPE`、`EVERMEMOS_API_ENDPOINT`、`SUPERMATE_MODEL` 配置
- `run_pipeline.py` 支持 `assistant_type` 和 `assistant_config` 参数

**使用方式**：
```python
# 方式1: 通过配置
ASSISTANT_TYPE = "carmenta"  # 或 "evermemos" 或 "supermate"

# 方式2: 通过代码
from miletalk.assistants import create_assistant, AssistantType
assistant = create_assistant(AssistantType.CARMENTA)
```

**向后兼容**：
- `generate_pipeline()` 函数保持向后兼容
- 默认使用 Carmenta 助手

### 2026-01-13（删除 TopicSelector + 导航记录模糊地点）

**删除 TopicSelector Agent**：
- 删除 `miletalk/agents/topic_selector.py`
- 删除 `prompts/TopicSelector/topic_selector.md`
- 新增 `random_select_topics()` 函数（在 `screenwriter.py` 中）
- 话题选择改为完全随机，不再依赖 LLM
- **优势**：更快（无 API 调用）、更省 token、话题分布更均匀

**导航记录保存模糊地点**：
- 修改 `pipeline.py`：保存导航记录时调用 `Navigator.extract_destination()` 提取模糊地点
- `destination` 字段：保存模糊地点（如"健身房"）
- `metadata.original_destination`：保存原始具体名称（如"舒适堡健身中心"）

**Bug 修复**：
- 修复 `calculate_date` 工具将"大前天"错误计算为"前天"的问题
- 原因：`special_days` 字典迭代时"前天"先于"大前天"匹配
- 修复：改为列表并按长度降序排列，确保长词优先匹配

### 2026-01-12（配置集中化 + 工具话题动态化 + 通讯功能）

**配置集中化**：
- 新增 `miletalk/config.py`：集中所有配置（路径、颜色、LLM配置、PipelineConfig）
- 新增 `miletalk/llm.py`：LLM 工厂函数（`get_llm()`、`load_prompt_with_kvcache()`）
- 删除 `miletalk/llmconfig.py`：合并到上述两个文件
- 所有 Agent 使用统一的 `colorize()` 和 `get_prompts_dir()`

**工具话题动态生成**：
- `TOOL_TOPICS` 从 `miletalk/core/tools.py` 的 `ALL_TOOLS` 动态生成
- 删除 `data/tool_topics.yaml`：不再需要手动维护
- 新增工具自动成为新的工具话题

**工具系统重构**：
- 重命名 `assistant_tools.py` → `tools.py`
- 删除 `data/tools.json` 和 `data/tools_cur.json`：工具定义在 `tools.py` 中是单一数据源
- 新增工具：
  - `get_current_location`：获取车辆当前位置
  - `add_contact`：添加联系人到通讯录
  - `make_phone_call`：拨打电话（支持追问号码、重名确认）
  - `send_message`：发送微信/短信（支持追问号码、复述确认）
  - `read_latest_message`：播报未读消息
  - `take_picture`：拍照识别（地锁、车位等）
- 完善 `car_control`：新增 `radar_warning`, `lane_assist`, `auto_hold`, `parking_sensor`, `drive_mode`
- 完善 `get_system_status`：添加状态项白名单验证，防止幻觉

**通讯录机制**：
- `data/runtime/contacts.json`：通讯录数据（运行时生成，初始为空，动态积累）
- 通讯录由用户通过对话提供联系人信息
- 拨打电话/发消息时，若通讯录无号码则触发追问

**问题修复**：
- 修复工具幻觉：禁止助手编造未查询信息、假装执行操作
- 修复提醒重复：当前 session 创建的记忆不提醒，已提到过的不重复提醒
- 加强助手简洁性：限制回复 2-3 句话

### 2026-01-10（Skill 系统）
- **引入 Skill 系统**：采用 Router -> Specialist 模式，将复杂逻辑封装为独立 Skill
  - 新增 `miletalk/skills/` 目录：Skill 基础设施
  - 新增 `miletalk/skills/base.py`：SkillDefinition 类，从 SKILL.md 加载配置
  - 新增 `miletalk/skills/registry.py`：SkillRegistry 管理所有 Skill
  - 新增 `miletalk/skills/navigation_history/SKILL.md`：导航历史专家 Skill
  - 重构 `miletalk/agents/assistant.py`：支持 Skill 激活和执行
  - 精简 `prompts/Assistant/assistant.md`：移除复杂的导航逻辑
- **优势**：
  - 主提示词精简（Token 更少）
  - 上下文隔离（Skill 执行时专注特定任务）
  - 可扩展（新增 Skill 只需添加 SKILL.md）
- **导航工具更名**：
  - `query_navigation` → `query_navigation_by_date`
  - 新增 `query_navigation_by_destination`

### 2026-01-10（全真实工具调用）
- **彻底移除虚拟工具概念**：所有工具都是真实工具，会被实际执行
  - 新增 `miletalk/agents/world_knowledge.py`：WorldKnowledgeAgent 为信息查询类工具生成返回值
  - 重构 `miletalk/core/assistant_tools.py`：整合所有工具实现
  - 更新 `data/tools.json` 和 `data/tools_cur.json`：添加 category 字段
- **消除补丁 4.3**：不再需要预计算 `navigation_context`

### 2026-01-10（KVCache 优化）
- **KVCache 优化**：全面重构所有提示词（18个文件），支持 API 层面的 prefix caching
  - 新增 `split_prompt_for_kvcache()`、`create_kvcache_prompt()`、`load_prompt_with_kvcache()` 函数
  - 所有 agent 使用 `load_prompt_with_kvcache()` 加载提示词
  - 提示词结构：静态规则在前（system message），动态变量在后（human message，使用 XML 标签包裹）
- **审核输出重构**：将 `reviewer.py` 中的格式化输出逻辑移至 `ConsoleOutputFormatter`
  - 新增 `review_output()`、`review_empty()`、`review_count()`、`review_error()` 方法
  - 新增 `REVIEW_REASONING_MAX_LENGTH` 可配置参数（在 `run_pipeline.py` 中暴露）
- **文档完善**：新增 KVCache 优化规范章节（5.8）

### 2026-01-09
- 新增 `reviewer` Agent
- 更新 `AGENT_NAMES` 列表包含所有 Agent
- 完善新增 Agent 规范，强调 callbacks 参数传递
- 重构 `output_patches.py`，统一引号处理逻辑

