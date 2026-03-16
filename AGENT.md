# MileTalk Developer Handoff Guide

> **警告**：本文档面向 AI 助手。在修改任何代码之前，必须先阅读本文档。

---

## 1. 全局代码地形图 (The Map)

```
agent_memory_evaluation/
│
├── scripts/
│   ├── run_eval.py                  # [统一入口] 评测 CLI（子命令：build-workload / eval / live-eval / ...）
│   ├── test_new_features.py         # [测试] 强制测试特定记忆场景
│   ├── test_supermate_api.py        # [测试] SuperMate API 适配器测试
│   ├── test_mem0_adapter.py         # [测试] Mem0 适配器测试
│   └── test_memory_refactoring.py   # [测试] 记忆重构验证
│
├── miletalk/                        # [核心包] 业务逻辑实现
│   │
│   ├── evaluation/                  # [评估框架层] 数据编排和质量评估
│   │   ├── __init__.py
│   │   ├── pipeline/                # [评估流水线] 拆分为子包
│   │   │   ├── __init__.py          # 统一导出 EvaluationPipeline, generate_pipeline 等
│   │   │   ├── orchestrator.py      # [编排] EvaluationPipeline.run() + generate_pipeline()
│   │   │   ├── session_runner.py    # [会话执行] SessionRunnerMixin.generate_session()
│   │   │   ├── answer_capture.py    # [答案捕获] AnswerCaptureMixin（日程/偏好/记忆更新）
│   │   │   ├── navigation_runtime.py# [导航运行时] NavigationRuntimeMixin（起点/途经点/导航填充）
│   │   │   └── helpers.py           # [辅助] PipelineResult, SessionContext, 工具函数
│   │   ├── testchain/               # [测试链] 显式测试链的数据模型与运行时
│   │   │   ├── __init__.py          # 统一导出 TestCaseDefinition, resolver, registry 等
│   │   │   ├── models.py            # TestCaseType, TestSessionRole, SessionTestBinding, TestCaseDefinition
│   │   │   ├── resolver.py          # 话题查找、binding 解析、trigger 检测、ground_truth 解析
│   │   │   ├── registry.py          # TestCaseRegistry 运行时注册与恢复
│   │   │   ├── topic_lifecycle.py   # PreferenceTopicManager / ProceduralTopicManager 状态管理
│   │   │   └── session_topics.py    # binding→topic 投影：build_session_topics_from_bindings()
│   │   ├── benchmark/               # [Benchmark] 冻结 profile + answer bank + 审计
│   │   │   ├── __init__.py          # 统一导出
│   │   │   ├── profiles.py          # ProfileRegistry：加载冻结 benchmark profile
│   │   │   ├── answer_bank.py       # BenchmarkAnswerBank：topic_id+profile_id→canonical answer
│   │   │   ├── auditor.py           # BenchmarkAuditor：一致性校验 + coverage 统计
│   │   │   └── schema.py            # Pydantic 模型（BenchmarkProfile, AuditReport 等）
│   │   ├── workload_builder.py       # [三阶段构建] build_workload() 入口（Stage1→2→3 + CLI输出）
│   │   ├── testcase_allocator.py    # [Stage2] TestCaseAllocator 链式分配（setup→recall→update→recall）
│   │   ├── workload.py              # [Workload] 冻结的 workload bundle
│   │   ├── scheduler.py             # [调度器] ScriptScheduleFactory（含三阶段平铺嵌套算法）
│   │   ├── session_checker.py       # [会话质量] 重复检测（纯算法）
│   │   ├── memory_manager.py        # [记忆管理] Carmenta 记忆操作（从 pipeline 分离）
│   │   └── agents/                  # [评估 Agents]
│   │       ├── screenwriter.py      # [编剧] 生成对话脚本 + 话题选择
│   │       ├── time_scheduler.py    # [时间调度] 为脚本填充时间
│   │       ├── director.py          # [导演] 判断对话阶段进展
│   │       ├── user.py              # [用户] 模拟用户发言（使用 resolved_destination）
│   │       ├── profile_generator.py # [用户档案] 生成初始用户画像
│   │       ├── scenario_validator.py# [场景验证] 验证场景适配
│   │       ├── reviewer.py          # [审核] 评审助手质量（聚焦 trigger_turns + expected_action）
│   │       ├── location_planner.py  # [位置规划] 起终点规划 → resolved_destination
│   │       └── world_knowledge.py   # [世界知识] 生成工具返回值
│   │
│   ├── assistants/                  # [助手抽象层] 可插拔的助手实现
│   │   ├── __init__.py              # 助手工厂 create_assistant() + AssistantType 枚举
│   │   ├── interface.py             # AssistantInterface 抽象基类
│   │   ├── server_launcher.py       # [服务器启动器] 通用助手服务器进程管理
│   │   ├── carmenta/                # [Carmenta] 自研白盒助手
│   │   │   ├── assistant.py         # CarmentaAssistant 实现
│   │   │   ├── manager.py           # [记忆管理] 判断增删改记忆
│   │   │   ├── recaller.py          # [记忆召回] 召回相关记忆
│   │   │   ├── navigator.py         # [导航] 提取导航目的地
│   │   │   └── skills/              # [Skill系统]
│   │   │       ├── base.py          # SkillDefinition 基类
│   │   │       ├── registry.py      # SkillRegistry 注册表
│   │   │       └── navigation_history/SKILL.md
│   │   ├── supermate/               # [SuperMate] 黑盒 API 适配器
│   │   │   ├── adapter.py           # SuperMateAPIAdapter 实现
│   │   │   ├── api_client.py        # HTTP 客户端
│   │   │   ├── response_parser.py   # 响应解析器
│   │   │   └── tool_mapper.py       # 工具格式映射
│   │   ├── evermemos/               # [EverMemOS] 专用记忆系统适配器
│   │   │   └── adapter.py           # EverMemOSAdapter 实现
│   │   ├── mem0/                    # [Mem0] mem0 + LLM（协议兼容服务器）
│   │   │   ├── server.py            # ASSISTANT_PROTOCOL v1.1 服务器
│   │   │   └── launcher.py          # 自动启动器
│   │   ├── rag/                     # [RAG] 向量检索增强生成
│   │   │   ├── server.py            # ASSISTANT_PROTOCOL v1.1 服务器（Qwen3-Embedding-8B）
│   │   │   └── launcher.py          # 自动启动器
│   │   ├── letta/                   # [Letta] MemGPT 有状态记忆
│   │   │   ├── server.py            # ASSISTANT_PROTOCOL v1.1 服务器
│   │   │   └── launcher.py          # 自动启动器
│   │   ├── fullcontext/             # [FullContext] 长上下文基线（全量历史加载）
│   │   │   ├── server.py            # ASSISTANT_PROTOCOL v1.1 服务器（端口 8004）
│   │   │   └── launcher.py          # 自动启动器
│   │   └── generic/                 # [GenericAPI] 通用 HTTP API 适配器
│   │       └── adapter.py           # GenericAPIAdapter + ResponseMapper
│   │
│   ├── core/                        # [核心层] 数据模型与工具
│   │   ├── models.py                # [数据模型] 所有 Pydantic 模型
│   │   ├── memorytools.py           # [记忆工具] 记忆的增删改查
│   │   ├── navigationtools.py       # [导航工具] 导航记录管理
│   │   ├── answer_store.py          # [答案预存] AnswerStore + Answer 数据类
│   │   ├── tools.py                 # [助手工具] 聚合导出（实现拆分到 tools_*.py）
│   │   ├── tools_vehicle.py         # [车辆控制] car_control, control_seat, music_play 等
│   │   ├── tools_navigation.py      # [导航工具] start_navigation, query_traffic 等
│   │   ├── tools_communication.py   # [通讯工具] send_message, make_phone_call 等
│   │   ├── tools_runtime.py         # [运行时状态] set_current_time, set_world_context 等
│   │   ├── address_provider.py      # [地址提供] 高德 API + 本地数据
│   │   ├── amap_client.py           # [高德客户端] POI/路径规划/交通态势 API + 位置模拟
│   │   ├── time_utils.py            # [时间工具] 相对日期解析
│   │   └── output_patches.py        # [补丁] LLM 输出修复链
│   │
│   ├── presentation/                # [表现层] 输出管理
│   │   ├── output_manager.py        # 统一输出 + save_answers() + save_workload()
│   │   ├── html_report.py           # [HTML报告] 对话可视化报告生成器
│   │   ├── workload_report.py       # [Workload报告] CLI 摘要 + HTML（含 Test Chain 链路视图）
│   │   └── formatters/
│   │       ├── base.py              # OutputFormatter 抽象类
│   │       └── console.py           # 彩色控制台输出
│   │
│   ├── configs/                     # [配置中心] 模块化配置（替代旧 config.py）
│   │   ├── __init__.py              # 统一导出入口
│   │   ├── paths.py                 # 路径配置 + get_prompts_dir()（自动语言路由）
│   │   ├── language.py              # 语言配置（MILETALK_LANGUAGE → zh/en）
│   │   ├── llm.py                   # LLM 模型与温度参数
│   │   ├── pipeline.py              # 流水线参数 + Profile（smoke/test/production）
│   │   ├── display.py               # 显示与调试配置
│   │   ├── assistant.py             # 助手类型与 API 端点配置
│   │   └── topic.py                 # 话题数量与优先级配置
│   │
│   ├── i18n.py                      # [国际化] 硬编码字符串中英映射，t(key) 函数
│   ├── llm.py                       # [LLM工厂] get_llm() + KVCache
│   ├── resgistry.py                 # [注册表] 场景/话题/程序性记忆加载
│   │
│   └── utils/
│       ├── profiler.py              # [性能监控]
│       ├── token_tracker.py         # [Token追踪] 按 Agent/模型/会话统计
│       ├── checkpoint.py            # [状态保存] PipelineState（含 answers + scripts + 记忆快照索引）
│       ├── pipeline_controller.py   # [Bad Case 重放] 键盘交互控制器（暂停/恢复/回溯）
│       ├── memory_tracker.py        # [Bad Case 重放] 按需记忆快照（变化检测 + hash 比较）
│       └── rewind.py                # [Bad Case 重放] 回溯引擎（截断/恢复/继续）
│
├── prompts/                         # [提示词] 按语言分层的提示词模板
│   ├── zh/                          # 中文提示词（17 个子目录）
│   │   ├── Assistant/               # assistant.md
│   │   ├── Screenwriter/            # screenwriter_standard/pre/memory.md
│   │   ├── User/                    # user_standard.md, user_pre.md（使用 resolved_destination）
│   │   ├── Reviewer/                # reviewer.md（含 ground_truth + trigger_turns + expected_action）
│   │   ├── Mem0/                    # mem0_system.md
│   │   ├── RAG/                     # rag_system.md
│   │   ├── Letta/                   # letta_persona.md
│   │   └── ...                      # Director, Manager, Recaller, LocationPlanner 等
│   └── en/                          # 英文提示词（与 zh/ 完全镜像）
│       └── ...                      # 同上
│
├── data/                            # [静态数据]
│   ├── scenarios.yaml               # 场景定义（description 只写用户处境，不写"需xxx"/助手指令）
│   ├── topics.yaml                  # 通用话题
│   ├── preference_topic.yaml        # 偏好话题（含推理子偏好组）
│   ├── procedural_topic.yaml        # 程序性记忆话题
│   ├── schedule_answer_pool.yaml    # 日程答案候选池（支持 {city} 占位符 + car_brand 过滤）
│   ├── schedules.json               # 用户日程记录（测试数据）
│   ├── benchmark/                   # [Benchmark 冻结数据]
│   │   ├── profiles.yaml            # 冻结 benchmark profiles（由 LLM 生成）
│   │   ├── preference_answers.yaml  # profile×topic 偏好 canonical answers
│   │   ├── procedural_answers.yaml  # profile×topic 程序性 canonical answers
│   │   ├── schedule_answer_overrides.yaml  # 按 profile 覆盖日程候选
│   │   └── coverage_targets.yaml    # 审计覆盖率目标
│   └── runtime/
│       ├── memories.json            # 运行时记忆
│       ├── navigation.json          # 导航记录
│       ├── contacts.json            # 通讯录
│       └── answers/                 # 答案预存
│           ├── schedules/           # 日程答案
│           ├── preferences/         # 偏好答案
│           ├── avoidance/           # 回避答案
│           ├── reasoning/           # 偏好推理答案
│           └── memory_updates/      # 记忆更新答案（新旧版本 truth）
│
├── output/                          # [输出] workloads + runs 两级结构
│   ├── workloads/<id>/
│   │   └── workload.json            # 冻结的 workload bundle
│   └── runs/<id>/
│       ├── run_manifest.json        # 运行元信息（workload 来源、助手类型等）
│       ├── conversation.json        # 对话数据
│       ├── conversation.html        # 可视化 HTML 报告
│       ├── user_profile.json        # 用户档案
│       ├── answers.json             # 答案快照
│       ├── reviews.json             # 审核结果（含 overall_statistics）
│       ├── scoring_report.json      # 正式评分报告
│       ├── case_scores.json         # 每个 case 的明细分数
│       ├── case_annotations.json    # 每个 case 的标注信息
│       ├── workload.json            # 冻结 workload bundle（可供不同助手回放）
│       ├── workload.html            # workload 可视化报告
│       ├── checkpoint.json          # 断点恢复（含 scripts 存档 + 记忆快照索引）
│       ├── script.log               # 脚本日志
│       ├── memory_snapshots/        # 记忆快照（按需保存，s{S}_t{T}.json）
│       └── agents/                  # 各 Agent 的提示词记录
│
└── docs/
    ├── ARCHITECTURE.md              # 核心架构详解
    ├── CONFIGURATION_GUIDE.md       # 配置指南（profile / assistant / llm / env / benchmark 建议）
    ├── EVALUATION_SYSTEM.md         # 评审指标体系（成功率 + 工具分类 + 反幻觉）
    ├── PATCHES.md                   # 技术债与硬编码
    ├── KNOWN_ISSUES.md              # 已知问题与修复
    ├── PROMPT_ROUTING.md            # 提示词路由机制
    ├── CHANGELOG.md                 # 完整更新记录
    ├── TESTING_GUIDE.md             # 测试指南
    └── ASSISTANT_PROTOCOL.md        # 助手接入协议（v1.1）
```

---

## 2. 核心架构模式

> 详细文档：[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

- **评估框架与助手分离**：Pipeline + AssistantInterface 抽象，支持 8 种助手类型（Carmenta / SuperMate / EverMemOS / Mem0 / RAG / Letta / FullContext / GenericAPI）。**助手不接收 scenario 信息**——scenario 仅供 Screenwriter/User Agent/WorldKnowledge 等框架组件使用，助手只能从对话本身推断上下文
- **通用助手接入协议**：[ASSISTANT_PROTOCOL v1.1](docs/ASSISTANT_PROTOCOL.md)，双向黑盒、最小化接口，协议兼容助手（Mem0/RAG/Letta）通过 GenericAPIAdapter 统一接入
- **服务器自动启动**：`server_launcher.py` 管理协议兼容助手的本地服务器生命周期（启动、健康检查、退出清理）
- **并行流水线**：Producer-Consumer 模式，Screenwriter 生产脚本，Pipeline 消费生成对话
- **Workload Bundle**：在线生成模式会在 output 目录额外导出 `workload.json`，冻结 `user_profile`、execution-ready `scripts`、显式 `test_cases`、导航事实、world fixtures 与 `AnswerStore` ground truth
- **Workload 回放模式**：`run_eval.py eval --workload <path>` 会跳过 scheduler / screenwriter / time_scheduler / location_planner 的 workload 生成，直接回放 bundle 内冻结脚本，对不同助手做同 workload 对比
- **Workload Profile**：`--profile` 控制 workload 生成规模，有 `smoke`（冒烟验证）、`test`（~30 session 功能测试）和 `production`（完整覆盖）三档。Profile 参数为精确计数：`MEMORY_COUNT`/`NAVIGATION_COUNT`/`GAP_RANGE`（Stage 1）、`PREFERENCE_COUNT`/`PROCEDURAL_COUNT`/`AVOIDANCE_COUNT`/`SECOND_ROUND_*`（Stage 2）
- **三阶段 Workload 构建**：Stage 1（Session Scheduler）→ Stage 2（TestCase Allocator）→ Stage 3（Screenwriter）。`workload_builder.py` 为统一入口，含彩色 CLI 输出、中断保护和性能报告
- **Stage 1 平铺嵌套调度**：`generate_all_skeletons()` 使用平铺式算法：按 gap 大小降序放置 memory group 锚点，小 group 可嵌套在大 group 的 gap 内。Navigation 和 Standard 填充剩余位置。不再使用概率/比例/保底机制
- **Stage 2 链式测试分配**：`TestCaseAllocator` 为每个选中的偏好/程序性话题构建完整链条 `setup → recall → update → recall`（可选第二轮 `→ update2 → recall2`）。setup 分层随机分散，recall/update 在 setup 之后随机放置。额外支持：procedural implicit recall（匹配 `linked_scenario_ids` 自动触发）、preference reasoning（多 setup → 一次 recall）、avoidance
- **Topic 生命周期统一**：`verify` 概念合并入 `recall`（评分器通过链结构推断）。`lifecycle_stage` 仅有 4 种：`setup`、`recall`、`implicit_recall`、`update`。`TopicAssignment` 已重命名为 `TestAssignment`
- **多 Case/Session 支持**：一个 session 可承载多个 primary binding（多个 test-case 的 trigger 阶段落在同一 session）。Reviewer 通过 `_get_primary_test_bindings()`（复数）逐 case 调用 LLM 审核，返回 `case_reviews` 列表；Scoring 通过 `score_session_cases()` 逐 case 评分。`Script` 新增 `case_metadata_items` 字段持有 per-case 元数据
- **Benchmark 数据层**：`miletalk/evaluation/benchmark/` 包提供冻结 profile 加载（`ProfileRegistry`）、canonical answer 查找（`BenchmarkAnswerBank`：topic_id + profile_id → 标准答案）和一致性审计（`BenchmarkAuditor`）。`BenchmarkAnswerCompiler` 编译 `CompiledAnswerSpec` 时优先查 answer bank，回退到 topic 候选值。`data/benchmark/` 下存放冻结的 profiles / preference_answers / procedural_answers / schedule_answer_overrides / coverage_targets
- **Benchmark CLI 工作流**：`benchmark-generate-profiles`（LLM 批量生成冻结 profile）→ `benchmark-build`（指定 profile 构建可复现 workload）→ `benchmark-replay`（回放 workload 对比不同助手）→ `benchmark-audit`（运行审计）
- **记忆脚本组**：Pre → Insert → Memory 两段式触发
- **记忆更新生命周期**：偏好/程序性话题支持链式生命周期 `setup → recall → update → recall`。Stage 2 的 `TestCaseAllocator` 负责为每条链分配具体 session 位置，不再由 scheduler 管理 topic 生命周期。`PreferenceTopicManager` / `ProceduralTopicManager`（位于 `testchain/topic_lifecycle.py`）仅供 live-eval 路径使用
- **答案预存系统**：AnswerStore 在 setup 阶段按 binding 生命周期逐轮捕获用户原文（回避/推理直接构造），stage 切换时 flush 到磁盘。触发阶段双消费者读取：Reviewer 构建完整 ground truth（含 `expected_action` 契约）做 LLM-as-Judge 评估，User Agent 获取简化摘要做有据回应。truth 解析逻辑集中在 `testchain/resolver.py`，优先走 primary binding，不再依赖 topic suffix 或 legacy schedule 字段。详见 [ARCHITECTURE.md §6](docs/ARCHITECTURE.md)
- **评审指标体系**：多维度分类指标替代旧版 1-5 分制。正式评分对象优先读取显式 `test_id / primary_case_type`，session 级展示保留但不再作为唯一主语义来源。按记忆类型统计 `memory_success_rates`（correct/partial/incorrect），统计键名：`schedule_recall` / `preference_recall` / `procedural_recall_explicit` / `procedural_recall_implicit`。按工具调用分类统计 `tool_statistics`（5种 classification）。Reviewer 注入 `<known_preferences>` 防止已建立偏好被误判为幻觉。`expected_action` 契约格式：`{'tool': '工具名', 'check_params': {'参数名': '期望值或 "semantic"'}}`，`"semantic"` 表示 reviewer 按语义判断。详见 [EVALUATION_SYSTEM.md](docs/EVALUATION_SYSTEM.md)
- **导航记忆**：隐式埋点 + 阻塞等待触发
- **程序性记忆**：ProceduralTopic（setup/recall），与偏好同构的解锁机制，触发时注入工作流原文
- **Skill 系统**：Router → Specialist 模式
- **显式终点**：LocationPlanner 规划终点后写入 `Script.resolved_destination`，User Agent 直接使用，不再需要两阶段 POI 搜索交互
- **实时路况**：接入高德交通态势 v3 API（道路/圆形区域查询），`query_traffic` 工具供助手在回复前获取真实路况
- **导航途经点**：`start_navigation` 支持 `waypoints` 参数（地点名称自动解析为坐标），用于绕行/途经场景
- **Bad Case 重放**：支持在任意 turn 暂停（按 `p`）、交互式回溯到指定 session/turn、从 checkpoint 直接回溯启动。记忆快照按需保存（hash 变化检测），回溯时自动恢复内部记忆（Carmenta）或外部助手记忆（Mem0 通过 `delete_all` + `add(infer=False)` 去重导入，Letta 通过删除/重建 Agent + 写入 blocks/passages）。CLI: `python scripts/run_eval.py replay --checkpoint <path> --session <S> --turn <T>`
- **统一 CLI 子命令**：所有运行模式通过 `scripts/run_eval.py` 的子命令调用：`build-workload`（出题，自动输出 CLI 摘要 + HTML 报告）、`eval`（考试）、`live-eval`（边出题边考）、`resume`（续跑）、`replay`（回放 bad case）、`batch-eval`（同一 workload 跑多个助手）、`compare`（对比结果）、`benchmark-generate-profiles`（LLM 批量生成冻结 profile）、`benchmark-build`（指定 profile 构建 workload）、`benchmark-replay`（回放 workload）、`benchmark-audit`（审计 workload）

---

## 3. 功能-文件映射表

### 核心流程

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 运行入口 | `scripts/run_eval.py` | `main()` (子命令：build-workload / eval / live-eval / replay) |
| 并行流水线 | `miletalk/evaluation/pipeline/orchestrator.py` | `EvaluationPipeline.run()` |
| 向后兼容入口 | `miletalk/evaluation/pipeline/orchestrator.py` | `generate_pipeline()` |
| 单会话生成 | `miletalk/evaluation/pipeline/session_runner.py` | `SessionRunnerMixin.generate_session()` |
| 答案捕获 | `miletalk/evaluation/pipeline/answer_capture.py` | `AnswerCaptureMixin`（日程/偏好/记忆更新） |
| 导航运行时 | `miletalk/evaluation/pipeline/navigation_runtime.py` | `NavigationRuntimeMixin`（起点/途经点/导航填充） |
| Pipeline 辅助 | `miletalk/evaluation/pipeline/helpers.py` | `PipelineResult`, `SessionContext` |
| Workload schema | `miletalk/evaluation/workload.py` | `WorkloadBundle` |
| Workload 导出 | `miletalk/evaluation/pipeline/orchestrator.py` | `_export_workload()` |
| Workload 回放 | `miletalk/evaluation/pipeline/orchestrator.py` | `run(workload_path=...)` |
| 三阶段构建入口 | `miletalk/evaluation/workload_builder.py` | `build_workload()`（CLI 输出 + 中断保护 + 性能报告） |
| Stage 1 骨架生成 | `miletalk/evaluation/scheduler.py` | `generate_all_skeletons()`（平铺嵌套算法） |
| Stage 2 测试分配 | `miletalk/evaluation/testcase_allocator.py` | `TestCaseAllocator.allocate()`（链式：setup→recall→update→recall） |
| Stage 3 脚本生成 | `miletalk/evaluation/agents/screenwriter.py` | `ScreenwriterAgent.generate_script()` + `_assignment_to_dict()` |
| 脚本调度创建(live) | `miletalk/evaluation/scheduler.py` | `ScriptScheduleFactory.create_schedule()` |
| 脚本生成(live) | `miletalk/evaluation/agents/screenwriter.py` | `ScreenwriterAgent.run()` |
| 话题随机选择 | `miletalk/evaluation/agents/screenwriter.py` | `random_select_topics()` |
| 时间调度 | `miletalk/evaluation/agents/time_scheduler.py` | `TimeSchedulerAgent.schedule_time()` |
| 阶段判断 | `miletalk/evaluation/agents/director.py` | `DirectorAgent.judge_next_stage()` |
| 场景验证 | `miletalk/evaluation/agents/scenario_validator.py` | `ScenarioValidatorAgent.validate()` |
| 会话质量检测 | `miletalk/evaluation/session_checker.py` | `should_terminate_session()` |
| 位置规划 | `miletalk/evaluation/agents/location_planner.py` | `LocationPlanner.plan_locations()` → `resolved_destination` |

### 助手适配层

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 助手工厂 | `miletalk/assistants/__init__.py` | `create_assistant()`, `AssistantType` |
| 抽象接口 | `miletalk/assistants/interface.py` | `AssistantInterface`（含 `export_memories`/`import_memories`/`supports_memory_snapshot`）, `AssistantResponse`, `AssistantContext` |
| 服务器生命周期 | `miletalk/assistants/server_launcher.py` | `ensure_server_running()`, `shutdown_server()` |
| Carmenta 白盒助手 | `miletalk/assistants/carmenta/assistant.py` | `CarmentaAssistant` |
| SuperMate API 适配 | `miletalk/assistants/supermate/adapter.py` | `SuperMateAPIAdapter` |
| EverMemOS 适配 | `miletalk/assistants/evermemos/adapter.py` | `EverMemOSAdapter` |
| Mem0 协议服务器 | `miletalk/assistants/mem0/server.py` | FastAPI (端口 8001) |
| RAG 协议服务器 | `miletalk/assistants/rag/server.py` | FastAPI (端口 8002, Qwen3-Embedding-8B) |
| Letta 协议服务器 | `miletalk/assistants/letta/server.py` | FastAPI (端口 8003) |
| FullContext 协议服务器 | `miletalk/assistants/fullcontext/server.py` | FastAPI (端口 8004, 全量历史加载) |
| 通用 API 适配 | `miletalk/assistants/generic/adapter.py` | `GenericAPIAdapter`, `ResponseMapper` |

### 记忆管理

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 记忆增删改 | `miletalk/core/memorytools.py` | `MemoryTools.execute_operations()` |
| 记忆管理调度（Pipeline 层） | `miletalk/evaluation/memory_manager.py` | `process_memory_for_turn()` |
| 记忆召回（Carmenta） | `miletalk/assistants/carmenta/recaller.py` | `RecallerAgent.recall()` |
| 记忆管理判断（Carmenta） | `miletalk/assistants/carmenta/manager.py` | `MemAgent.run()` |

### 记忆更新（Memory Update）

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 话题模型（Update/Verify 变体） | `miletalk/core/models.py` | `Preference{Update,Verify}Topic`, `Procedural{Update,Verify}Topic`, `TopicType.*_UPDATE/*_VERIFY` |
| 答案 & Truth 解析 | `miletalk/core/answer_store.py` | `MemoryUpdateAnswer`, `resolve_effective_truth()`, `resolve_truth_versions()` |
| 生命周期状态 | `miletalk/evaluation/testchain/topic_lifecycle.py` | `get_updatable_topics()`, `mark_recalled()`, `mark_updated()`, `build_topic_for_stage()` |
| Pipeline 集成 | `miletalk/evaluation/pipeline/session_runner.py`, `answer_capture.py` | `_capture_user_answer()`, `_apply_topic_manager_lifecycle()`, Producer lookahead 限制 |
| Reviewer 集成 | `miletalk/evaluation/agents/reviewer.py` | `_extract_trigger_turns()`, `_resolve_ground_truth()` |

### 显式测试链 (TestCase Chain)

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 测试链数据模型 | `miletalk/evaluation/testchain/models.py` | `TestCaseDefinition`, `SessionTestBinding`, `TestSessionRole`, `TestCaseType` |
| 话题查找 & binding 解析 | `miletalk/evaluation/testchain/resolver.py` | `build_preference_lookup()`, `get_primary_test_binding()`, `get_primary_test_bindings()`, `is_trigger_stage()`, `resolve_ground_truth_for_user()`, `find_compiled_spec_for_binding()` |
| binding→topic 投影 | `miletalk/evaluation/testchain/session_topics.py` | `build_session_topics_from_bindings()`, `build_runtime_topics_from_bindings()` |
| 运行时 test 注册 | `miletalk/evaluation/testchain/registry.py` | `TestCaseRegistry.register_script()`, `.register_session()`, `.restore_from_dicts()` |
| 话题生命周期管理 | `miletalk/evaluation/testchain/topic_lifecycle.py` | `PreferenceTopicManager`, `ProceduralTopicManager` |
| 调度阶段 test 绑定 | `miletalk/evaluation/scheduler.py` | `_register_test_case()`, `_attach_test_bindings()`, `_plan_recall_overlay()`, `_plan_update_overlay()`, `PlannedTopicCase`, `_assign_topic_cases_to_schedule()` |
| payload 解析 | `miletalk/evaluation/agents/screenwriter.py` | `_resolve_session_topics()`（优先 schedule.session_topics，回退 bindings 投影） |
| Benchmark profile 加载 | `miletalk/evaluation/benchmark/profiles.py` | `ProfileRegistry`, `get_benchmark_profile()` |
| Benchmark answer bank | `miletalk/evaluation/benchmark/answer_bank.py` | `BenchmarkAnswerBank`, `get_answer_bank()` |
| Benchmark 审计 | `miletalk/evaluation/benchmark/auditor.py` | `BenchmarkAuditor.audit()`, `BenchmarkAuditor.audit_and_save()` |
| 正式评分对象 | `miletalk/evaluation/scoring.py` | `ScoreableCase`, `CaseScore`, `build_scoreable_case()`, `score_session_cases()` |
| expected_action 传播 | `miletalk/evaluation/scoring.py` | `_resolve_expected_action()`, `populate_case_metadata()` |
| Workload / Checkpoint 持久化 | `miletalk/evaluation/workload.py`, `miletalk/utils/checkpoint.py` | `WorkloadBundle.test_cases`, `PipelineState.test_cases` |

### 导航与路况

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 导航记录增删查 | `miletalk/core/navigationtools.py` | `NavigationTools` |
| 目的地提取 | `miletalk/assistants/carmenta/navigator.py` | `NavigatorAgent.extract_destination()` |
| 导航回忆调度 | `miletalk/evaluation/scheduler.py` | `create_navigation_schedule()` |
| 导航脚本生成 | `miletalk/evaluation/agents/screenwriter.py` | `run_navigation_schedule()` |
| 实时路况查询（道路/区域） | `miletalk/core/amap_client.py` | `AMapClient.query_traffic_road()`, `query_traffic_circle()` |
| 路况查询工具 | `miletalk/core/tools_navigation.py` | `query_traffic()` |
| 导航启动（含途经点） | `miletalk/core/tools_navigation.py` | `start_navigation(waypoints=...)` |
| 驾车路径规划（含途经点） | `miletalk/core/amap_client.py` | `AMapClient.plan_driving_route(waypoints=...)` |

### 答案预存评估

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 答案存储管理器 | `miletalk/core/answer_store.py` | `AnswerStore` |
| 答案数据模型 | `miletalk/core/answer_store.py` | `ScheduleAnswer`, `PreferenceAnswer`, `AvoidanceAnswer`, `PreferenceReasoningAnswer`, `MemoryUpdateAnswer`, `ResolvedTruthVersions`, `SourcedText` |
| 偏好话题查找 | `miletalk/evaluation/testchain/resolver.py` | `build_preference_lookup()`, `get_preference_recall_setup_id()` |
| 程序性话题查找 | `miletalk/evaluation/testchain/resolver.py` | `build_procedural_lookup()`, `get_procedural_recall_setup_id()` |
| 答案捕获(日程) | `miletalk/evaluation/pipeline/answer_capture.py` | `_save_schedule_answer()` |
| 答案捕获(偏好/程序性) | `miletalk/evaluation/pipeline/answer_capture.py` | `_save_preference_answer()` |
| 生命周期初始化 | `miletalk/evaluation/pipeline/session_runner.py`, `orchestrator.py` | `_init_answer_capture_state()`, `_apply_topic_manager_lifecycle()` |
| ground_truth 解析 | `miletalk/evaluation/agents/reviewer.py` | `_resolve_ground_truth()`, `_resolve_ground_truth_from_primary_binding()` |
| trigger_turns 提取 | `miletalk/evaluation/agents/reviewer.py` | `_extract_trigger_turns()`（binding 驱动） |

### 调度（新记忆类型）

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 回避调度 | `miletalk/evaluation/scheduler.py` | `create_avoidance_schedule()` |
| 偏好推理调度 | `miletalk/evaluation/scheduler.py` | `create_preference_reasoning_group()` |
| 偏好管理器 | `miletalk/evaluation/testchain/topic_lifecycle.py` | `PreferenceTopicManager` |
| 程序性管理器 | `miletalk/evaluation/testchain/topic_lifecycle.py` | `ProceduralTopicManager` |

### 质量审核与评审指标

> 详细文档：[docs/EVALUATION_SYSTEM.md](docs/EVALUATION_SYSTEM.md)

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 记忆调用质量审核 | `miletalk/evaluation/agents/reviewer.py` | `ReviewerAgent.review()` |
| 主测试链 truth 解析 | `miletalk/evaluation/agents/reviewer.py` | `_resolve_ground_truth_from_primary_binding()` |
| 已知偏好反幻觉 | `miletalk/evaluation/agents/reviewer.py` | `review()` 中构建 `known_preferences_text` |
| 已知偏好查询 | `miletalk/core/answer_store.py` | `AnswerStore.list_current_truths()` |
| 全局聚合（成功率+工具统计） | `miletalk/presentation/output_manager.py` | `save_reviews()` → `overall_statistics` |
| 正式评分报告 | `miletalk/presentation/output_manager.py` | `save_scoring_report()` |
| 答案快照输出 | `miletalk/presentation/output_manager.py` | `OutputManager.save_answers()` |
| Workload 输出 | `miletalk/presentation/output_manager.py` | `OutputManager.save_workload()` |

### Bad Case 重放

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 交互控制 & 回溯引擎 | `miletalk/utils/pipeline_controller.py`, `rewind.py` | `KeyboardController`, `RewindEngine.rewind_to()` |
| 记忆快照 | `miletalk/utils/memory_tracker.py` | `MemoryTracker.check_and_snapshot()` |
| 助手记忆导入导出 | `miletalk/assistants/interface.py` + 各 server | `export_memories()`, `import_memories()`, `/memories/export`, `/memories/import` |
| Pipeline 集成 | `miletalk/evaluation/pipeline/orchestrator.py`, `session_runner.py` | turn 边界检查 + `RewindRequest` 捕获 + `TestCaseRegistry` 运行态恢复 |
| CLI 入口 | `scripts/run_eval.py` | `replay --checkpoint <path> --session <S> --turn <T>` |
| Workload 回放 CLI | `scripts/run_eval.py` | `eval --workload <path>` |

### 可视化与报告

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| HTML 报告生成 | `miletalk/presentation/html_report.py` | `generate_html_report()`, `save_html_report()` |
| Workload 报告 | `miletalk/presentation/workload_report.py` | `cli_summary()`, `save_workload_html()`（含 Test Chain 链路视图） |

### 国际化 (i18n)

| 功能 | 文件 | 类/函数 |
|-----|------|---------|
| 语言配置 | `miletalk/configs/language.py` | `LANGUAGE`（环境变量 `MILETALK_LANGUAGE`） |
| 提示词路径路由 | `miletalk/configs/paths.py` | `get_prompts_dir(agent_name)` → `prompts/{lang}/{agent}/` |
| 硬编码字符串映射 | `miletalk/i18n.py` | `t(key, **kwargs)` — 中英双语字典 |
| 服务器惰性导入版 | `miletalk/assistants/*/server.py` | `_t(key, **kwargs)` — 避免循环依赖 |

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
2. 在 `prompts/zh/AgentName/` 和 `prompts/en/AgentName/` 下创建中英双语提示词
3. 在 `miletalk/configs/llm.py` 的 `AGENT_MODELS` 和 `AGENT_TEMPERATURES` 中配置
4. Agent 类需要接受 `callbacks` 参数以支持提示词记录

### 新增记忆类型规范

1. 在 `data/` 下定义场景或话题 YAML
2. 在 `core/models.py` 中定义 Schedule/Topic 类型；在 `testchain/models.py` 中补齐 `TestCaseDefinition` / `SessionTestBinding` 所需 payload
3. 在 `scheduler.py` 中为新类型注册 testcase，并明确它是 schedule-level 还是 topic-level
4. 在 `screenwriter.py` 中从 binding payload 解析脚本输入，禁止新增 `forced_*` / `package_id` 旁路
5. 在 `core/answer_store.py` 中定义 Answer 类型；在 `testchain/resolver.py` 中补齐 truth 解析工具
6. 在 `pipeline/answer_capture.py` 中添加捕获逻辑，在 `pipeline/session_runner.py` 中确保生命周期状态来自 binding
7. 在 `reviewer.py` / `scoring.py` 中补齐 primary binding 的 truth 解析与评分分类（如有 `expected_action` 需在 `scoring.py` 的 `_resolve_expected_action()` 补齐）

### 提示词规范

- Jinja2 模板语法，变量用 `{variable_name}`
- KVCache 结构：`## 输入信息`（中文）/ `## Input Variables`（英文）之前为静态（缓存），之后为动态（XML 标签）
- Pydantic JSON 序列化：`json.dumps(obj.model_dump(mode="json"), ensure_ascii=False)`
- 提示词文件存放在 `prompts/zh/` 和 `prompts/en/` 下，通过 `get_prompts_dir("AgentName")` 自动按语言加载
- 代码中影响 LLM 行为的硬编码字符串使用 `from miletalk.i18n import t` 的 `t(key)` 函数获取，禁止直接写中文字面量
- 助手服务器（mem0/rag/letta）中使用 `_t(key)` 惰性导入版本避免循环依赖

### 配置修改

> 详细文档：[docs/CONFIGURATION_GUIDE.md](docs/CONFIGURATION_GUIDE.md)

配置已模块化拆分到 `miletalk/configs/` 目录，统一通过 `from miletalk.configs import XXX` 导入：

| 模块 | 关键参数 |
|------|---------|
| `configs/paths.py` | `PROJECT_ROOT`, `PROMPTS_DIR`, `DATA_DIR`, `OUTPUT_DIR`, `ANSWER_STORE_DIR`, `get_prompts_dir()` |
| `configs/llm.py` | `AGENT_MODELS`, `AGENT_TEMPERATURES`, `DEFAULT_PROVIDER` |
| `configs/pipeline.py` | `WORKLOAD_PROFILE`(`test`/`production`), `MEMORY_COUNT`, `NAVIGATION_COUNT`, `GAP_RANGE`, `PREFERENCE_COUNT`, `PROCEDURAL_COUNT`, `AVOIDANCE_COUNT`, `SECOND_ROUND_*`; live-eval 兼容: `NUMBER_OF_GROUPS`, `MEMORY_RATIO` 等 |
| `configs/assistant.py` | `ASSISTANT_TYPE`, Mem0/RAG/Letta/FullContext API 端点与超时，RAG v2 环境变量（`RAG_EMBEDDING_BACKEND`/`RAG_RETRIEVAL_MODE`/`RAG_CHUNK_STRATEGY` 等） |
| `configs/topic.py` | `TOPIC_COUNTS`, `FIXED_DESTINATIONS` |
| `configs/language.py` | `LANGUAGE`（`MILETALK_LANGUAGE` 环境变量，`zh`/`en`，默认 `zh`） |
| `configs/display.py` | `COLORS`, 调试开关 |
| `i18n.py` | `t(key, **kwargs)` — 硬编码字符串国际化映射（唤醒词、时间表达、虚假记忆等） |

注意：

- `configs/pipeline.py` 当前支持 `smoke` / `test` / `production` 三个 profile（三阶段用精确计数，不再用比例/保底）
- `WORKLOAD_PROFILE` 当前是**文件内常量**，CLI 可通过 `--profile smoke|test|production` 运行时覆盖
- 一次性运行时优先使用 CLI `--assistant-type`，这样会自动隔离 `data/runtime/<assistant>/`

---

## 5. 快速检查清单

> **⚠️ 强制规则（每次修改必须遵守）**：
>
> 1. **前端同步**：如果本次修改影响到前端显示（CLI 输出、HTML 报告），**必须同步修改前端代码**。涉及文件：`miletalk/presentation/output_manager.py`、`miletalk/presentation/html_report.py`、`miletalk/presentation/workload_report.py`、`miletalk/presentation/formatters/console.py`。
> 2. **文档同步**：每次修改完成后，**必须同步更新文档**。涉及文件：`docs/ARCHITECTURE.md`（架构变更）、`docs/TESTING_GUIDE.md`（测试流程变更）、`docs/PROMPT_ROUTING.md`（提示词路由变更）、`AGENT.md`（本文件中的地形图/规范/检查清单）。

修改代码前，问自己：

- [ ] 是否需要重置 `script_schedule_factory`？→ 调用 `reset()`
- [ ] 是否涉及文件输出？→ 使用 `OutputManager`
- [ ] 是否修改了数据模型？→ 检查提示词和 Agent 代码
- [ ] 是否新增了 Agent？→ 更新 `configs/llm.py`
- [ ] 是否新增了记忆类型？→ 参考"新增记忆类型规范"
- [ ] 是否新增了助手类型？→ 更新 `AssistantType` 枚举、`configs/assistant.py` 和 [ARCHITECTURE.md](docs/ARCHITECTURE.md) 助手类型表
- [ ] 是否新增了面向 LLM 的中文字符串？→ 添加到 `i18n.py` 并使用 `t()` 调用，同时提供英文翻译
- [ ] 是否新增了提示词文件？→ 在 `prompts/zh/` 和 `prompts/en/` 下同时创建
- [ ] 是否新增了外部助手类型？→ 考虑实现 `/memories/export` 和 `/memories/import` 端点以支持 Bad Case 重放
- [ ] **是否影响了 CLI/HTML 前端显示？→ 必须同步修改 `presentation/` 下对应展示代码**
- [ ] **是否修改了功能、架构或行为？→ 必须同步更新 `docs/` 和 `AGENT.md` 中相关说明**
- [ ] 是否修改了评审维度或指标？→ 同步更新 [EVALUATION_SYSTEM.md](docs/EVALUATION_SYSTEM.md)、Reviewer 提示词、`output_manager.py` 聚合逻辑和 `console.py`/`html_report.py` 展示逻辑
- [ ] 是否修改了 test-level 绑定 / `primary_case_type` / `test_cases` 结构？→ 同步检查 `scheduler.py`、`screenwriter.py`、`testchain/`（models/resolver/registry）、`pipeline/orchestrator.py`、`reviewer.py`、`scoring.py`、`workload.py`、`checkpoint.py`、`workload_report.py`
- [ ] 是否修改了 scheduler / screenwriter / time_scheduler / location_planner 的产物结构？→ 同步检查 `workload.py` 序列化/反序列化是否仍兼容
- [ ] 是否修改了 workload 产物结构？→ 检查 workload.py 序列化兼容

---

## 6. 测试

> 详细指南：[docs/TESTING_GUIDE.md](docs/TESTING_GUIDE.md)

| 子命令 | 用途 | 命令 |
|--------|------|------|
| `build-workload` | 只生成冻结 workload（出题，自动输出摘要 + HTML） | `python scripts/run_eval.py build-workload --profile production [-o]` |
| `eval` | 基于冻结 workload 评测某个助手 | `python scripts/run_eval.py eval --workload output/workloads/<id>/workload.json --assistant-type mem0` |
| `live-eval` | 在线生成 + 评测（一步到位） | `python scripts/run_eval.py live-eval --assistant-type carmenta --profile smoke` |
| `resume` | 从 checkpoint 继续 | `python scripts/run_eval.py resume --checkpoint output/runs/<id>/checkpoint.json` |
| `replay` | Bad case 回放到指定位置 | `python scripts/run_eval.py replay --checkpoint output/runs/<id>/checkpoint.json --session 5 --turn 3` |
| `batch-eval` | 同一 workload 跑多个助手 | `python scripts/run_eval.py batch-eval --workload <path> --assistants carmenta,mem0,letta` |
| `compare` | 对比多个 run 结果 | `python scripts/run_eval.py compare output/runs/run_a output/runs/run_b` |
| `benchmark-generate-profiles` | LLM 批量生成冻结 benchmark profiles | `python scripts/run_eval.py benchmark-generate-profiles --count 10` |
| `benchmark-build` | 指定固定 profile 构建可复现 workload | `python scripts/run_eval.py benchmark-build --benchmark-profile p001 --profile smoke --audit` |
| `benchmark-replay` | 基于冻结 workload 回放 | `python scripts/run_eval.py benchmark-replay --workload <path> --assistant-type mem0` |
| `benchmark-audit` | 对已有 workload 运行审计 | `python scripts/run_eval.py benchmark-audit --workload <path>` |

其他测试脚本：

| 脚本 | 用途 | 命令 |
|------|------|------|
| `scripts/test_new_features.py` | 强制测试特定记忆场景 | `python scripts/test_new_features.py --only temporal` |
| `tests/generateScript/test_schedule_packages.py` | testcase binding 调度与序列化 | `pytest -q tests/generateScript/test_schedule_packages.py` |
| `tests/generateScript/test_memory_update_pipeline.py` | memory update 生命周期与 capture | `pytest -q tests/generateScript/test_memory_update_pipeline.py` |
| `tests/generateScript/test_memory_update_reviewer.py` | reviewer 按 binding 解析 truth | `pytest -q tests/generateScript/test_memory_update_reviewer.py` |
| `tests/evaluation/test_scoring.py` | scoreable case / case type 分类 | `pytest -q tests/evaluation/test_scoring.py` |
| `tests/evaluation/test_workload_bundle.py` | workload 持久化与 round-trip | `pytest -q tests/evaluation/test_workload_bundle.py` |

**Workload Profile 说明**：

| Profile | Memory/Nav | Preference/Procedural/Avoidance | Gap Range | 适用场景 |
|---------|-----------|--------------------------------|-----------|---------|
| `smoke` | 2M / 2N | 5 pref / 3 proc / 1 avoid | (0, 5) | 冒烟验证 |
| `test` | 7M / 7N | 8 pref / 4 proc / 3 avoid | (0, 15) | 功能测试（~30 sessions） |
| `production` | 20M / 20N | all pref / all proc / 10 avoid | (0, 50) | 正式评测 |

**测试后检查**：
```bash
# 答案文件
find data/runtime/answers/ -name "*.json"
# run 输出目录
ls output/runs/<timestamp>/answers.json reviews.json conversation.json
# workload 输出目录（build-workload 完成后自动生成 CLI 摘要 + HTML）
ls output/workloads/<timestamp>/workload.json workload.html
```

---

## 7. 技术债与已知问题

> 详细文档：[docs/PATCHES.md](docs/PATCHES.md) | [docs/KNOWN_ISSUES.md](docs/KNOWN_ISSUES.md)

- 导航固定地点排除、reason 字段双引号预处理
- 已修复：唤醒词硬编码（→ `i18n.t("wake_word")`）、NavigationSchedule 死锁、sourced_texts 改名遗漏、Reviewer list 返回处理
- **搬家场景住址硬编码更新**：`pipeline/orchestrator.py` `_post_session_processing` 中，当 `scenario.id == "scene_move_house_shuttle"` 时，从 script stages 的 destination location 提取新地址写入 `user_profile.home_address`，并同步保存到 output 目录。后续若有更多场景需要类似档案更新（如换工作→work_address），应考虑抽成通用机制

---

## 8. 提示词路由

> 详细文档：[docs/PROMPT_ROUTING.md](docs/PROMPT_ROUTING.md)

Stage 前缀（三阶段）：`preference_setup:` / `preference_recall:` / `preference_update:` / `procedural_setup:` / `procedural_recall_explicit:` / `procedural_recall_implicit:` / `procedural_update:` / `reasoning_recall:` / `avoidance:` / `pre_memories:` / `memory_topic:`

---

*最后更新：2026-03-16* | [完整更新记录](docs/CHANGELOG.md)
