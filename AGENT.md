# MileTalk Developer Handoff Guide

> **警告**：本文档面向 AI 助手。在修改任何代码之前，必须先阅读本文档。

---

## 1. 全局代码地形图 (The Map)

```
agent_memory_evaluation/
│
├── scripts/
│   ├── run_pipeline.py              # [入口] 主运行入口
│   ├── test_new_features.py         # [测试] 强制测试特定记忆场景
│   ├── test_avoidance.py            # [测试] 回避/幻觉抵抗专项测试
│   └── test_preference_reasoning.py # [测试] 偏好推理专项测试
│
├── miletalk/                        # [核心包] 业务逻辑实现
│   │
│   ├── evaluation/                  # [评估框架层] 数据编排和质量评估
│   │   ├── __init__.py
│   │   ├── pipeline.py              # [评估流水线] EvaluationPipeline 类
│   │   ├── scheduler.py             # [调度器] ScriptScheduleFactory
│   │   ├── session_checker.py       # [会话质量] 重复/角色互换检测
│   │   └── agents/                  # [评估 Agents]
│   │       ├── screenwriter.py      # [编剧] 生成对话脚本 + 话题选择
│   │       ├── time_scheduler.py    # [时间调度] 为脚本填充时间
│   │       ├── director.py          # [导演] 判断对话阶段进展
│   │       ├── user.py              # [用户] 模拟用户发言
│   │       ├── profile_generator.py # [用户档案] 生成用户画像
│   │       ├── scenario_validator.py# [场景验证] 验证场景适配
│   │       ├── reviewer.py          # [审核] 评审助手质量（聚焦 trigger_turns）
│   │       ├── session_quality.py   # [会话质量] 角色互换检测 Agent
│   │       ├── location_planner.py  # [位置规划] 起终点位置规划
│   │       └── world_knowledge.py   # [世界知识] 生成工具返回值
│   │
│   ├── assistants/                  # [助手抽象层] 可插拔的助手实现
│   │   ├── __init__.py              # 助手工厂 create_assistant()
│   │   ├── interface.py             # AssistantInterface 抽象基类
│   │   ├── carmenta/                # [Carmenta] 自研白盒助手
│   │   │   ├── assistant.py         # CarmentaAssistant 实现
│   │   │   ├── manager.py           # [记忆管理] 判断增删改记忆
│   │   │   ├── recaller.py          # [记忆召回] 召回相关记忆
│   │   │   ├── navigator.py         # [导航] 提取导航目的地
│   │   │   └── skills/              # [Skill系统]
│   │   │       ├── base.py          # SkillDefinition 基类
│   │   │       ├── registry.py      # SkillRegistry 注册表
│   │   │       └── navigation_history/SKILL.md
│   │   ├── supermate/               # [SuperMate] 通用记忆系统
│   │   ├── evermemos/               # [EverMemOS] 专用记忆系统
│   │   ├── mem0/                    # [Mem0] mem0 + LLM
│   │   └── generic/                 # [GenericAPI] 通用 HTTP API
│   │
│   ├── core/                        # [核心层] 数据模型与工具
│   │   ├── models.py                # [数据模型] 所有 Pydantic 模型
│   │   ├── memorytools.py           # [记忆工具] 记忆的增删改查
│   │   ├── navigationtools.py       # [导航工具] 导航记录管理
│   │   ├── answer_store.py          # [答案预存] AnswerStore + SourcedText
│   │   ├── tools.py                 # [助手工具] 所有 assistant 可调用的工具
│   │   ├── preference_manager.py    # [偏好/程序性管理] 话题解锁状态
│   │   ├── user_profile_manager.py  # [档案管理] 运行时档案更新
│   │   ├── address_provider.py      # [地址提供] 高德 API + 本地数据
│   │   ├── amap_client.py           # [高德客户端] API 调用 + 位置模拟
│   │   ├── time_utils.py            # [时间工具] 相对日期解析
│   │   ├── repair.py                # [修复] JSON 修复工具
│   │   └── output_patches.py        # [补丁] LLM 输出修复链
│   │
│   ├── presentation/                # [表现层] 输出管理
│   │   ├── output_manager.py        # 统一输出 + save_answers()
│   │   └── formatters/
│   │       ├── base.py              # OutputFormatter 抽象类
│   │       └── console.py           # 彩色控制台输出
│   │
│   ├── config.py                    # [配置中心] 路径、LLM、流水线参数
│   ├── llm.py                       # [LLM工厂] get_llm() + KVCache
│   ├── resgistry.py                 # [注册表] 场景/话题/程序性记忆加载
│   │
│   └── utils/
│       ├── profiler.py              # [性能监控]
│       ├── token_tracker.py         # [Token追踪]
│       └── checkpoint.py            # [状态保存] PipelineState（含 answers）
│
├── prompts/                         # [提示词] 所有 Agent 的提示词模板
│   ├── Screenwriter/                # screenwriter_standard/pre/memory.md
│   ├── TimeScheduler/               # time_scheduler_standard/pre/memory.md
│   ├── User/                        # user_standard.md, user_pre.md
│   ├── Assistant/                   # assistant.md
│   ├── Director/                    # director.md
│   ├── Manager/                     # manager.md
│   ├── Recaller/                    # recaller.md
│   ├── Reviewer/                    # reviewer.md（含 ground_truth + trigger_turns）
│   ├── SessionQuality/              # session_quality.md
│   ├── LocationPlanner/             # location_planner.md
│   └── ...
│
├── data/                            # [静态数据]
│   ├── scenarios.yaml               # 场景（含时间冲突、回避、偏好推理）
│   ├── topics.yaml                  # 通用话题
│   ├── preference_topic.yaml        # 偏好话题（含推理子偏好组）
│   ├── procedural_topic.yaml        # 程序性记忆话题
│   └── runtime/
│       ├── memories.json            # 运行时记忆
│       ├── navigation.json          # 导航记录
│       ├── contacts.json            # 通讯录
│       └── answers/                 # 答案预存
│           ├── schedules/           # 日程答案
│           ├── preferences/         # 偏好答案
│           ├── avoidance/           # 回避答案
│           └── reasoning/           # 偏好推理答案
│
├── output/                          # [输出] 自动生成的时间戳子目录
│   └── yyyy-mm-dd-hh-mm-ss/
│       ├── conversation.json        # 对话数据
│       ├── user_profile.json        # 用户档案
│       ├── answers.json             # 答案快照
│       ├── reviews.json             # 审核结果
│       ├── checkpoint.json          # 断点恢复
│       ├── script.log               # 脚本日志
│       └── agents/                  # 各 Agent 的提示词记录
│
└── docs/
    ├── ARCHITECTURE.md              # 核心架构详解
    ├── PATCHES.md                   # 技术债与硬编码
    ├── KNOWN_ISSUES.md              # 已知问题与修复
    ├── PROMPT_ROUTING.md            # 提示词路由机制
    ├── CHANGELOG.md                 # 完整更新记录
    ├── TESTING_GUIDE.md             # 测试指南
    └── ASSISTANT_PROTOCOL.md        # 助手接入协议
```

---

## 2. 核心架构模式

> 详细文档：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

- **评估框架与助手分离**：Pipeline + AssistantInterface 抽象，支持 Carmenta/EverMemOS/SuperMate/Mem0
- **并行流水线**：Producer-Consumer 模式，Screenwriter 生产脚本，Pipeline 消费生成对话
- **记忆脚本组**：Pre → Insert → Memory 两段式触发
- **答案预存系统**：AnswerStore 保存用户原文作为 ground truth，Reviewer 聚焦 trigger_turns 评估
- **导航记忆**：隐式埋点 + 阻塞等待触发
- **程序性记忆**：ProceduralTopic（setup/recall），与偏好同构的解锁机制，触发时注入工作流原文
- **Skill 系统**：Router → Specialist 模式
- **POI 搜索**：两阶段交互协议，防止 LLM 编造地址

---

## 3. 功能-文件映射表

### 核心流程

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 运行入口 | `scripts/run_pipeline.py` | `main()` |
| 并行流水线 | `miletalk/evaluation/pipeline.py` | `EvaluationPipeline.run()` |
| 向后兼容入口 | `miletalk/evaluation/pipeline.py` | `generate_pipeline()` |
| 脚本调度创建 | `miletalk/evaluation/scheduler.py` | `ScriptScheduleFactory.create_schedule()` |
| 脚本生成 | `miletalk/evaluation/agents/screenwriter.py` | `ScreenwriterAgent.run()` |
| 话题随机选择 | `miletalk/evaluation/agents/screenwriter.py` | `random_select_topics()` |
| 时间调度 | `miletalk/evaluation/agents/time_scheduler.py` | `TimeSchedulerAgent.schedule_time()` |
| 单会话生成 | `miletalk/evaluation/pipeline.py` | `EvaluationPipeline.generate_session()` |
| 阶段判断 | `miletalk/evaluation/agents/director.py` | `DirectorAgent.judge_next_stage()` |
| 场景验证 | `miletalk/evaluation/agents/scenario_validator.py` | `ScenarioValidatorAgent.validate()` |
| 会话质量检测 | `miletalk/evaluation/session_checker.py` | `should_terminate_session()` |
| 位置规划 | `miletalk/evaluation/agents/location_planner.py` | `LocationPlanner.plan_locations()` |

### 记忆管理

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 记忆增删改 | `miletalk/core/memorytools.py` | `MemoryTools.execute_operations()` |
| 记忆召回（Carmenta） | `miletalk/assistants/carmenta/recaller.py` | `RecallerAgent.recall()` |
| 记忆管理判断（Carmenta） | `miletalk/assistants/carmenta/manager.py` | `MemAgent.run()` |

### 导航管理

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 导航记录增删查 | `miletalk/core/navigationtools.py` | `NavigationTools` |
| 目的地提取 | `miletalk/assistants/carmenta/navigator.py` | `NavigatorAgent.extract_destination()` |
| 导航回忆调度 | `miletalk/evaluation/scheduler.py` | `create_navigation_schedule()` |
| 导航脚本生成 | `miletalk/evaluation/agents/screenwriter.py` | `run_navigation_schedule()` |

### 答案预存评估

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 答案存储管理器 | `miletalk/core/answer_store.py` | `AnswerStore` |
| 答案数据模型 | `miletalk/core/answer_store.py` | `ScheduleAnswer`, `PreferenceAnswer`, `AvoidanceAnswer`, `PreferenceReasoningAnswer`, `SourcedText` |
| 偏好话题查找 | `miletalk/core/answer_store.py` | `build_preference_lookup()`, `get_preference_recall_setup_id()` |
| 程序性话题查找 | `miletalk/core/answer_store.py` | `build_procedural_lookup()`, `get_procedural_recall_setup_id()` |
| 答案捕获(日程) | `miletalk/evaluation/pipeline.py` | `_save_schedule_answer()` |
| 答案捕获(偏好/程序性) | `miletalk/evaluation/pipeline.py` | `_save_preference_answer()` |
| ground_truth 解析 | `miletalk/evaluation/agents/reviewer.py` | `_resolve_ground_truth()` |
| trigger_turns 提取 | `miletalk/evaluation/agents/reviewer.py` | `_extract_trigger_turns()` |

### 调度（新记忆类型）

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 回避调度 | `miletalk/evaluation/scheduler.py` | `create_avoidance_schedule()` |
| 偏好推理调度 | `miletalk/evaluation/scheduler.py` | `create_preference_reasoning_group()` |
| 偏好管理器 | `miletalk/core/preference_manager.py` | `PreferenceTopicManager` |
| 程序性管理器 | `miletalk/core/preference_manager.py` | `ProceduralTopicManager` |

### 质量审核

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 记忆调用质量审核 | `miletalk/evaluation/agents/reviewer.py` | `ReviewerAgent.review()` |
| 答案快照输出 | `miletalk/presentation/output_manager.py` | `OutputManager.save_answers()` |

### 数据加载

| 功能 | 文件 | 变量 |
|-----|------|------|
| 场景列表 | `miletalk/resgistry.py` | `SCENARIOS` |
| 通用话题 | `miletalk/resgistry.py` | `TOPICS` |
| 工具话题 | `miletalk/resgistry.py` | `TOOL_TOPICS`（动态生成） |
| 偏好话题 | `miletalk/resgistry.py` | `PREFERENCE_TOPICS` |
| 程序性话题 | `miletalk/resgistry.py` | `PROCEDURAL_TOPICS` |

---

## 4. 开发规范与禁忌

> **重要**：每次完成代码修改后，必须立即执行 `git add` 和 `git commit`。

### 输出规范

| 正确做法 | 禁止做法 |
|-----------|-----------|
| 使用 `OutputManager` 保存文件 | 直接使用 `open()` 写文件 |
| 使用 `_pipeline_log()` 记录日志 | 直接 `print()` 重要日志 |
| 使用 `PromptLoggingCallback` 记录提示词 | 手动拼接提示词到文件 |

### 线程安全

`OutputManager`、`ConsoleOutputFormatter`、`_pipeline_log()` 均有 `threading.Lock()` 保护。

### 新增 Agent 规范

1. 在 `miletalk/evaluation/agents/` 下创建文件
2. 在 `prompts/AgentName/` 下创建提示词
3. 在 `config.py` 的 `AGENT_MODELS` 和 `AGENT_TEMPERATURES` 中配置
4. Agent 类需要接受 `callbacks` 参数以支持提示词记录

### 新增记忆类型规范

1. 在 `data/` 下定义场景或话题 YAML
2. 在 `models.py` 中定义 Schedule/Topic 类型
3. 在 `answer_store.py` 中定义 Answer 类型 + 查找工具
4. 在 `pipeline.py` 中添加捕获逻辑（stage 前缀检测）
5. 在 `reviewer.py` 的 `_resolve_ground_truth` 中添加 Case
6. 在 `reviewer.py` 的 `_extract_trigger_turns` 中添加前缀

### 提示词规范

- Jinja2 模板语法，变量用 `{variable_name}`
- KVCache 结构：`## 输入信息` 之前为静态（缓存），之后为动态（XML 标签）
- Pydantic JSON 序列化：`json.dumps(obj.model_dump(mode="json"), ensure_ascii=False)`

### 配置修改

所有配置集中在 `miletalk/config.py`，关键参数：
- `NUMBER_OF_GROUPS` / `MEMORY_RATIO` / `NAVIGATION_RATIO` / `AVOIDANCE_RATIO` / `PREFERENCE_REASONING_RATIO`
- `INSERT_RANGE` / `TOPIC_COUNTS`
- `ENABLE_CHECKPOINT` / `CHECKPOINT_INTERVAL`
- `ANSWER_STORE_DIR` / `ENABLE_ANSWER_STORE`

---

## 5. 快速检查清单

修改代码前，问自己：

- [ ] 是否需要重置 `script_schedule_factory`？→ 调用 `reset()`
- [ ] 是否涉及文件输出？→ 使用 `OutputManager`
- [ ] 是否修改了数据模型？→ 检查提示词和 Agent 代码
- [ ] 是否新增了 Agent？→ 更新 config.py
- [ ] 是否新增了记忆类型？→ 参考"新增记忆类型规范"

---

## 6. 测试

> 详细指南：[docs/TESTING_GUIDE.md](docs/TESTING_GUIDE.md)

| 脚本 | 用途 | 命令 |
|------|------|------|
| `scripts/run_pipeline.py` | 主入口，完整流水线 | `python scripts/run_pipeline.py` |
| `scripts/test_new_features.py` | 强制测试特定记忆场景 | `python scripts/test_new_features.py --only temporal` |
| `scripts/test_avoidance.py` | 最小 token 测试回避 | `python scripts/test_avoidance.py` |
| `scripts/test_preference_reasoning.py` | 最小 token 测试偏好推理 | `python scripts/test_preference_reasoning.py` |

**测试后检查**：
```bash
# 答案文件
find data/runtime/answers/ -name "*.json"
# 输出目录
ls output/<timestamp>/answers.json reviews.json conversation.json
```

---

## 7. 技术债与已知问题

> 详细文档：[docs/PATCHES.md](docs/PATCHES.md) | [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md)

- 唤醒词硬编码（user.py）、导航固定地点排除、reason 字段双引号预处理
- 已修复：NavigationSchedule 死锁、sourced_texts 改名遗漏、Reviewer list 返回处理

---

## 8. 提示词路由

> 详细文档：[docs/PROMPT_ROUTING.md](docs/PROMPT_ROUTING.md)

Stage 前缀：`pre_memories:` / `memory_topic:` / `preference:` / `procedural:` / `avoidance:`

---

*最后更新：2026-02-06* | [完整更新记录](docs/CHANGELOG.md)
