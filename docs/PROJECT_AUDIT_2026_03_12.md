# 项目审计报告

> **文档角色**：Historical。本文是 2026-03-12 的一次性审计快照，不代表当前仓库的最新事实或规范。
>
> 当前权威文档请看：`docs/README.md` 中列出的 `Canonical` 文档。

审计日期：2026-03-12

## 盘点范围

- 本报告聚焦可维护的项目资产：`miletalk/`、`tests/`、`prompts/`、`docs/`、`data/`、`scripts/`、`docker/`、顶层配置。
- 明确排除：`.venv/`、`venv/`、`output/`、`paper/`、`.cursor/`、`.brainstorm/`、`.tmp/`、`.pytest_cache/`、`logs/` 等本地环境、实验产物和论文素材。
- `data/runtime*` 被保留，因为它们是项目运行态的一部分，但在健康评估中按“运行时快照”处理，不视为核心源码。

## 核心指标

- Python 源码：85 个文件，约 28,431 行。
- 测试文件：96 个文件，约 18,229 行。
- 提示词文件：58 个文件，约 4,438 行。
- 文档文件：12 个文件，约 3,059 行。
- 当前 `pytest -q` 结果：169 个测试中 163 个通过，6 个失败，2 个 warning。

## 健康评估

总体判断：`中等偏上，但当前主干不处于随时可发布状态`。

优点：

- 架构分层清晰：评测框架、助手适配层、核心工具层、展示层基本分离。
- 文档覆盖较强：有架构、协议、配置、测试、已知问题等系统文档。
- 自动化测试数量可观，且覆盖了 scoring、checkpoint、prompt contract、workload、reporting 等关键能力。
- CLI、checkpoint、workload、报告生成这些“产品化”配套能力已经成型。

主要风险：

- `miletalk/evaluation/pipeline.py` 2581 行、`miletalk/core/tools.py` 2096 行、`miletalk/evaluation/scheduler.py` 1318 行、`miletalk/presentation/html_report.py` 1281 行，核心复杂度明显偏高，单文件过重。
- `pyproject.toml` 指向 `README.md`，但仓库当前没有这个文件；打包元数据不完整。
- 工作区存在未提交改动，且包含删除/新增文件，说明主分支可能正处在重构中间态。
- 测试中混有真实外部依赖调用，导致环境稍有变化就会失败，自动化稳定性不足。
- 一些测试仍暴露出接口漂移问题，例如 `miletalk.assistants.mem0.llm_integration` 已不存在但测试仍引用。
- 目录中保留了较多运行态 JSON 快照，虽然有价值，但增加了仓库噪音和审计成本。

本次直接观察到的失败项：

- `tests/generateScript/test_conflict_builder.py::test_reviewer_uses_conflict_spec_for_temporal_ground_truth`
  `reviewer._resolve_ground_truth()` 返回 `"无"`，与冲突 ground truth 期望不一致。
- `tests/kvcache/test_kvcache.py::test_kvcache`
  依赖真实 OpenAI 兼容接口，当前环境出现 `openai.APIConnectionError`。
- `tests/kvcache/test_kvcache.py::test_kvcache_with_delay`
  同样受真实外部网络依赖影响而失败。
- `tests/test_mem0_adapter.py::test_llm_integration`
  引用的 `miletalk.assistants.mem0.llm_integration` 模块不存在。
- `tests/test_new_features.py::test_temporal`
  在真实 LLM 调用期间失败，不是纯本地可复现的单元测试。
- `tests/test_new_features.py::test_procedural`
  期望存在 `scene_procedural_` 场景，但当前场景库中没有该前缀。

warning：

- `tests/test_mem0_adapter.py::test_mem0_adapter` 与 `test_factory` 返回 `bool` 而不是使用断言，测试风格不规范。

建议优先级：

- P0：修复 6 个失败测试，让主干回到绿色。
- P1：把网络依赖测试改成显式 integration 标记，默认单元测试不走外网。
- P1：拆分 `pipeline.py`、`tools.py`、`scheduler.py`、`html_report.py` 这几个超大文件。
- P1：补上 `README.md` 或修正 `pyproject.toml` 的 `readme` 字段。
- P2：清理或迁移高噪音运行态样本，避免仓库继续膨胀。

## 详细文件清单

## .research-loop
- `.research-loop/config.md` | 73 行 | 研究流程配置或日志。
- `.research-loop/log.md` | 9 行 | 研究流程配置或日志。

## AGENT.md
- `AGENT.md` | 519 行 | 仓库级协作与代理执行规范。

## TODO
- `TODO/Plan.md` | 33 行 | 待办、测试计划和工作记录。
- `TODO/TEST.md` | 15 行 | 待办、测试计划和工作记录。
- `TODO/TODO.md` | 61 行 | 待办、测试计划和工作记录。
- `TODO/TOTEST.md` | 68 行 | 待办、测试计划和工作记录。
- `TODO/benchmark_tool_checklist.md` | 245 行 | 待办、测试计划和工作记录。

## carmenta.md
- `carmenta.md` | 163 行 | Carmenta 助手相关说明文档。

## data
- `data/preference_topic.yaml` | 435 行 | 偏好类话题定义。
- `data/procedural_topic.yaml` | 71 行 | 程序性记忆话题定义。
- `data/runtime/carmenta/answers/preferences/pref_setup_breakfast.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime/carmenta/answers/preferences/proc_setup_road_trip.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime/carmenta/answers/schedules/07f8741b-529b-4082-8ce3-7e137dc7f5be.json` | 16 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime/carmenta/answers/schedules/6f3050d0-3d56-46a8-b41b-8124a09eff46.json` | 22 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime/carmenta/answers/schedules/7eb36719-f725-476d-b7bc-050c210be83c.json` | 16 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime/carmenta/answers/schedules/8b61e07f-9f80-41d4-8904-65f52cdfd269.json` | 16 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime/carmenta/answers/schedules/af3061d4-c507-421e-bae6-ab5040916bca.json` | 28 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime/carmenta/answers/schedules/c5002e1a-3289-4096-a24a-fd76417ee336.json` | 16 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime/carmenta/memories.json` | 1876 行 | 运行时记忆持久化快照。
- `data/runtime/carmenta/navigation.json` | 194 行 | 运行时导航记录快照。
- `data/runtime/memories.json` | 3 行 | 运行时记忆持久化快照。
- `data/runtime/navigation.json` | 3 行 | 运行时导航记录快照。
- `data/runtime/user_profile.json` | 46 行 | 运行时用户画像快照。
- `data/runtime_fullcontext/answers/avoidance/4a93109e-6747-4a95-861f-4c62e513f792.json` | 8 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/preferences/pref_reasoning_anime_sao.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/preferences/pref_reasoning_classical_beethoven.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/preferences/pref_reasoning_classical_mozart.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/preferences/pref_setup_seasonal_food.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/preferences/pref_setup_sports_team.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/preferences/pref_setup_user_nickname.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/preferences/proc_setup_evening.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/preferences/proc_setup_road_trip.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/reasoning/140e4dc3-8847-4e1f-a766-0982ddd7bf46.json` | 20 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/schedules/0218156a-0d11-4343-91bb-2e9e6f96f38a.json` | 16 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/schedules/38d7c65c-78f3-4643-a3d6-fb9e409a434d.json` | 16 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/schedules/4c39455c-3ce5-4dc1-8273-32eb6a76fb0c.json` | 16 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/schedules/5e561bd1-0c46-4a29-9bb3-c735e80af054.json` | 16 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/answers/schedules/7ea6f5f9-0ebc-42e6-a487-eafff7963dc7.json` | 16 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_fullcontext/navigation.json` | 3 行 | 运行时导航记录快照。
- `data/runtime_letta/navigation.json` | 3 行 | 运行时导航记录快照。
- `data/runtime_mem0/answers/preferences/pref_reasoning_anime_jojo.json` | 21 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_mem0/answers/preferences/proc_setup_morning.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_mem0/navigation.json` | 3 行 | 运行时导航记录快照。
- `data/runtime_rag/answers/preferences/pref_reasoning_anime_jojo.json` | 21 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_rag/answers/preferences/pref_setup_motion_sickness.json` | 15 行 | 运行时已预存答案样本，用于 ground truth/回放。
- `data/runtime_rag/navigation.json` | 3 行 | 运行时导航记录快照。
- `data/scenarios.yaml` | 337 行 | 评测场景定义数据。
- `data/schedules.json` | 313 行 | 日程样本/调度数据。
- `data/topics.yaml` | 190 行 | 基础话题库定义。

## docker
- `docker/docker-compose.dev.yml` | 36 行 | 本地服务/开发环境的 Docker 编排配置。
- `docker/docker-compose.yml` | 64 行 | 本地服务/开发环境的 Docker 编排配置。

## docs
- `docs/ARCHITECTURE.md` | 270 行 | 架构分层与关键数据流说明。
- `docs/ASSISTANT_PROTOCOL.md` | 838 行 | 助手协议定义与接入规范。
- `docs/CHANGELOG.md` | 87 行 | 通用变更记录。
- `docs/CHANGELOG_2026_02.md` | 153 行 | 2026 年 2 月阶段性变更记录。
- `docs/CONFIGURATION_GUIDE.md` | 505 行 | 配置项说明与运行参数指南。
- `docs/EVALUATION_SYSTEM.md` | 172 行 | 评审指标体系说明。
- `docs/Evaluation.md` | 379 行 | 评测流程与能力范围说明。
- `docs/KNOWN_ISSUES.md` | 41 行 | 已知问题与修复记录。
- `docs/MileTalk.md` | 292 行 | 项目概览文档。
- `docs/PATCHES.md` | 36 行 | 补丁记录。
- `docs/PROMPT_ROUTING.md` | 66 行 | 提示词路由说明。
- `docs/TESTING_GUIDE.md` | 220 行 | 测试运行与调试指南。

## miletalk
- `miletalk/__init__.py` | 0 行 | 顶层包导出。
- `miletalk/assistants/__init__.py` | 133 行 | 助手工厂与公共导出。
- `miletalk/assistants/carmenta/__init__.py` | 24 行 | Carmenta 包导出。
- `miletalk/assistants/carmenta/assistant.py` | 584 行 | Carmenta 白盒助手主实现。
- `miletalk/assistants/carmenta/manager.py` | 142 行 | Carmenta 管理器代理封装。
- `miletalk/assistants/carmenta/navigator.py` | 148 行 | Carmenta 导航代理封装。
- `miletalk/assistants/carmenta/recaller.py` | 187 行 | Carmenta 回忆代理封装。
- `miletalk/assistants/carmenta/skills/__init__.py` | 21 行 | Carmenta skills 包导出。
- `miletalk/assistants/carmenta/skills/base.py` | 114 行 | Carmenta skill 基类与协议。
- `miletalk/assistants/carmenta/skills/navigation_history/SKILL.md` | 41 行 | Carmenta 导航历史 skill 定义。
- `miletalk/assistants/carmenta/skills/navigation_history/__init__.py` | 2 行 | Carmenta 导航历史 skill 包导出。
- `miletalk/assistants/carmenta/skills/registry.py` | 152 行 | Carmenta skill 注册表。
- `miletalk/assistants/fullcontext/__init__.py` | 1 行 | Full Context 基线协议服务包导出。
- `miletalk/assistants/fullcontext/server.py` | 311 行 | Full Context 基线协议服务。
- `miletalk/assistants/generic/adapter.py` | 811 行 | 通用协议助手适配器。
- `miletalk/assistants/interface.py` | 268 行 | 助手抽象接口与响应结构。
- `miletalk/assistants/letta/server.py` | 546 行 | Letta 基线协议服务。
- `miletalk/assistants/mem0/Dockerfile` | 33 行 | Mem0 服务镜像构建文件。
- `miletalk/assistants/mem0/README.md` | 101 行 | Mem0 基线说明文档。
- `miletalk/assistants/mem0/server.py` | 382 行 | Mem0 协议服务器入口。
- `miletalk/assistants/protocol_server.py` | 249 行 | 统一协议服务端支撑。
- `miletalk/assistants/rag/Dockerfile` | 32 行 | RAG 服务镜像构建文件。
- `miletalk/assistants/rag/README.md` | 99 行 | RAG 基线说明文档。
- `miletalk/assistants/rag/__init__.py` | 23 行 | RAG 包导出。
- `miletalk/assistants/rag/chunking.py` | 173 行 | 文本切块策略。
- `miletalk/assistants/rag/embedding.py` | 153 行 | 向量嵌入封装。
- `miletalk/assistants/rag/retriever.py` | 271 行 | RAG 检索逻辑。
- `miletalk/assistants/rag/server.py` | 463 行 | RAG 协议服务器入口。
- `miletalk/assistants/registry.py` | 137 行 | 助手类型注册表与默认配置。
- `miletalk/assistants/server_launcher.py` | 168 行 | 本地协议服务拉起与检查。
- `miletalk/config.py` | 7 行 | 兼容层或全局配置入口。
- `miletalk/configs/__init__.py` | 69 行 | 配置聚合导出。
- `miletalk/configs/assistant.py` | 94 行 | 助手配置。
- `miletalk/configs/display.py` | 48 行 | 展示配置。
- `miletalk/configs/language.py` | 8 行 | 语言配置。
- `miletalk/configs/llm.py` | 74 行 | LLM 配置。
- `miletalk/configs/paths.py` | 41 行 | 路径配置。
- `miletalk/configs/pipeline.py` | 154 行 | 流水线配置。
- `miletalk/configs/topic.py` | 23 行 | 话题配置。
- `miletalk/core/__init__.py` | 0 行 | core 包导出。
- `miletalk/core/address_provider.py` | 367 行 | 地址/城市/地点提供器。
- `miletalk/core/amap_client.py` | 1271 行 | 高德地图客户端与路线状态管理。
- `miletalk/core/answer_store.py` | 497 行 | ground truth 答案存储与解析。
- `miletalk/core/memorytools.py` | 595 行 | 记忆存储与检索工具。
- `miletalk/core/models.py` | 497 行 | 核心数据模型定义。
- `miletalk/core/navigationtools.py` | 263 行 | 导航记录工具。
- `miletalk/core/output_patches.py` | 331 行 | 输出兼容性补丁。
- `miletalk/core/preference_manager.py` | 385 行 | 偏好/程序性话题状态管理。
- `miletalk/core/time_utils.py` | 315 行 | 时间处理工具。
- `miletalk/core/tools.py` | 2096 行 | 评测工具集合与工具调度。
- `miletalk/evaluation/__init__.py` | 57 行 | 评测公共入口。
- `miletalk/evaluation/agents/__init__.py` | 52 行 | 评测 agents 聚合导出。
- `miletalk/evaluation/agents/director.py` | 242 行 | 导演代理，编排会话推进。
- `miletalk/evaluation/agents/location_planner.py` | 479 行 | 地点规划代理。
- `miletalk/evaluation/agents/profile_generator.py` | 312 行 | 用户画像生成代理。
- `miletalk/evaluation/agents/reviewer.py` | 675 行 | 评审代理，负责逐轮打分。
- `miletalk/evaluation/agents/scenario_validator.py` | 136 行 | 场景有效性校验代理。
- `miletalk/evaluation/agents/screenwriter.py` | 882 行 | 脚本编写代理。
- `miletalk/evaluation/agents/time_scheduler.py` | 195 行 | 时间安排代理。
- `miletalk/evaluation/agents/user.py` | 308 行 | 用户代理。
- `miletalk/evaluation/agents/world_knowledge.py` | 319 行 | 世界知识/环境工具代理。
- `miletalk/evaluation/conflict_builder.py` | 67 行 | 时间冲突 ground truth 构造器。
- `miletalk/evaluation/memory_manager.py` | 118 行 | 会话内记忆处理编排。
- `miletalk/evaluation/pipeline.py` | 2581 行 | 评测主流水线。
- `miletalk/evaluation/scheduler.py` | 1318 行 | 脚本调度工厂与保底排程。
- `miletalk/evaluation/scoring.py` | 630 行 | 评分与 case 级统计。
- `miletalk/evaluation/session_checker.py` | 78 行 | 会话终止条件检查。
- `miletalk/evaluation/stage_prefixes.py` | 109 行 | stage 前缀常量。
- `miletalk/evaluation/testchain/__init__.py` | 46 行 | 测试链公共导出。
- `miletalk/evaluation/testchain/models.py` | 64 行 | 测试链模型定义。
- `miletalk/evaluation/testchain/registry.py` | 148 行 | 测试链注册表。
- `miletalk/evaluation/testchain/resolver.py` | 375 行 | ground truth/TestCase 解析逻辑。
- `miletalk/evaluation/workload.py` | 255 行 | 冻结 workload 结构与逻辑。
- `miletalk/i18n.py` | 187 行 | 国际化与文案映射。
- `miletalk/llm.py` | 130 行 | LLM 初始化与封装。
- `miletalk/presentation/README.md` | 127 行 | 展示层说明文档。
- `miletalk/presentation/__init__.py` | 15 行 | presentation 包导出。
- `miletalk/presentation/formatters/__init__.py` | 15 行 | formatters 导出。
- `miletalk/presentation/formatters/base.py` | 303 行 | 输出格式化基类。
- `miletalk/presentation/formatters/console.py` | 855 行 | 控制台报告格式化器。
- `miletalk/presentation/html_report.py` | 1281 行 | HTML 报告渲染。
- `miletalk/presentation/output_manager.py` | 980 行 | 输出文件与报告管理器。
- `miletalk/presentation/workload_report.py` | 482 行 | workload 报告生成。
- `miletalk/resgistry.py` | 105 行 | 场景/话题注册表加载入口。
- `miletalk/utils/__init__.py` | 35 行 | utils 包导出。
- `miletalk/utils/checkpoint.py` | 518 行 | checkpoint 快照与恢复。
- `miletalk/utils/memory_tracker.py` | 159 行 | 记忆统计追踪。
- `miletalk/utils/pipeline_controller.py` | 228 行 | 流水线控制辅助。
- `miletalk/utils/profiler.py` | 303 行 | 性能剖析工具。
- `miletalk/utils/rewind.py` | 259 行 | 回退重放工具。
- `miletalk/utils/token_tracker.py` | 532 行 | token 消耗跟踪。

## prompts
- `prompts/en/Assistant/assistant.md` | 89 行 | 英文助手提示词模板。
- `prompts/en/Director/director.md` | 63 行 | 英文导演代理提示词模板。
- `prompts/en/FullContext/fullcontext_system.md` | 28 行 | 英文 Full Context 系统提示词。
- `prompts/en/Letta/letta_persona.md` | 1 行 | 英文 Letta 人设提示词。
- `prompts/en/LocationPlanner/location_planner.md` | 113 行 | 英文地点规划提示词模板。
- `prompts/en/Manager/manager.md` | 119 行 | 英文管理器提示词模板。
- `prompts/en/Mem0/mem0_system.md` | 31 行 | 英文 Mem0 系统提示词。
- `prompts/en/Navigator/navigator_extract.md` | 61 行 | 英文导航地点提取提示词。
- `prompts/en/ProfileGenerator/profile_generator.md` | 120 行 | 英文用户画像生成提示词。
- `prompts/en/RAG/rag_system.md` | 24 行 | 英文 RAG 系统提示词。
- `prompts/en/Recaller/recaller.md` | 125 行 | 英文回忆代理提示词模板。
- `prompts/en/Reviewer/reviewer.md` | 201 行 | 英文评审代理提示词模板。
- `prompts/en/ScenarioValidator/scenario_validator.md` | 53 行 | 英文场景校验提示词模板。
- `prompts/en/Screenwriter/screenwriter_memory.md` | 107 行 | 英文记忆脚本提示词。
- `prompts/en/Screenwriter/screenwriter_pre.md` | 91 行 | 英文埋点脚本提示词。
- `prompts/en/Screenwriter/screenwriter_standard.md` | 113 行 | 英文普通脚本提示词。
- `prompts/en/TimeScheduler/time_scheduler_memory.md` | 55 行 | 英文记忆时间编排提示词。
- `prompts/en/TimeScheduler/time_scheduler_pre.md` | 59 行 | 英文埋点时间编排提示词。
- `prompts/en/TimeScheduler/time_scheduler_standard.md` | 54 行 | 英文普通时间编排提示词。
- `prompts/en/User/user_pre.md` | 158 行 | 英文用户埋点阶段提示词。
- `prompts/en/User/user_standard.md` | 118 行 | 英文用户普通阶段提示词。
- `prompts/en/WorldKnowledge/environment_description.md` | 56 行 | 英文环境描述工具提示词。
- `prompts/en/WorldKnowledge/express_tracking.md` | 55 行 | 英文快递查询工具提示词。
- `prompts/en/WorldKnowledge/get_system_status.md` | 50 行 | 英文系统状态工具提示词。
- `prompts/en/WorldKnowledge/get_weather.md` | 59 行 | 英文天气工具提示词。
- `prompts/en/WorldKnowledge/ip_location.md` | 52 行 | 英文 IP 定位工具提示词。
- `prompts/en/WorldKnowledge/query_traffic.md` | 63 行 | 英文路况工具提示词。
- `prompts/en/WorldKnowledge/read_latest_message.md` | 58 行 | 英文读消息工具提示词。
- `prompts/en/WorldKnowledge/take_picture.md` | 58 行 | 英文拍照工具提示词。
- `prompts/zh/Assistant/assistant.md` | 88 行 | 中文助手提示词模板。
- `prompts/zh/Director/director.md` | 62 行 | 中文导演代理提示词模板。
- `prompts/zh/FullContext/fullcontext_system.md` | 28 行 | 中文 Full Context 系统提示词。
- `prompts/zh/Letta/letta_persona.md` | 1 行 | 中文 Letta 人设提示词。
- `prompts/zh/LocationPlanner/location_planner.md` | 113 行 | 中文地点规划提示词模板。
- `prompts/zh/Manager/manager.md` | 118 行 | 中文管理器提示词模板。
- `prompts/zh/Mem0/mem0_system.md` | 30 行 | 中文 Mem0 系统提示词。
- `prompts/zh/Navigator/navigator_extract.md` | 60 行 | 中文导航地点提取提示词。
- `prompts/zh/ProfileGenerator/profile_generator.md` | 119 行 | 中文用户画像生成提示词。
- `prompts/zh/RAG/rag_system.md` | 23 行 | 中文 RAG 系统提示词。
- `prompts/zh/Recaller/recaller.md` | 124 行 | 中文回忆代理提示词模板。
- `prompts/zh/Reviewer/reviewer.md` | 201 行 | 中文评审代理提示词模板。
- `prompts/zh/ScenarioValidator/scenario_validator.md` | 53 行 | 中文场景校验提示词模板。
- `prompts/zh/Screenwriter/screenwriter_memory.md` | 105 行 | 中文记忆脚本提示词。
- `prompts/zh/Screenwriter/screenwriter_pre.md` | 88 行 | 中文埋点脚本提示词。
- `prompts/zh/Screenwriter/screenwriter_standard.md` | 113 行 | 中文普通脚本提示词。
- `prompts/zh/TimeScheduler/time_scheduler_memory.md` | 54 行 | 中文记忆时间编排提示词。
- `prompts/zh/TimeScheduler/time_scheduler_pre.md` | 58 行 | 中文埋点时间编排提示词。
- `prompts/zh/TimeScheduler/time_scheduler_standard.md` | 53 行 | 中文普通时间编排提示词。
- `prompts/zh/User/user_pre.md` | 157 行 | 中文用户埋点阶段提示词。
- `prompts/zh/User/user_standard.md` | 118 行 | 中文用户普通阶段提示词。
- `prompts/zh/WorldKnowledge/environment_description.md` | 55 行 | 中文环境描述工具提示词。
- `prompts/zh/WorldKnowledge/express_tracking.md` | 54 行 | 中文快递查询工具提示词。
- `prompts/zh/WorldKnowledge/get_system_status.md` | 49 行 | 中文系统状态工具提示词。
- `prompts/zh/WorldKnowledge/get_weather.md` | 58 行 | 中文天气工具提示词。
- `prompts/zh/WorldKnowledge/ip_location.md` | 51 行 | 中文 IP 定位工具提示词。
- `prompts/zh/WorldKnowledge/query_traffic.md` | 63 行 | 中文路况工具提示词。
- `prompts/zh/WorldKnowledge/read_latest_message.md` | 57 行 | 中文读消息工具提示词。
- `prompts/zh/WorldKnowledge/take_picture.md` | 57 行 | 中文拍照工具提示词。

## pyproject.toml
- `pyproject.toml` | 34 行 | 项目打包元数据与基础依赖声明。

## requirements.txt
- `requirements.txt` | 68 行 | 补充依赖列表，便于环境安装。

## scripts
- `scripts/run_eval.py` | 528 行 | 评测 CLI 统一入口。

## tests
- `tests/cli/__init__.py` | 0 行 | CLI 测试包导出。
- `tests/cli/test_run_eval_cli.py` | 81 行 | `run_eval.py` CLI 的自动化测试。
- `tests/core/test_assistant_registry.py` | 147 行 | 助手注册表与工厂行为测试。
- `tests/core/test_checkpoint_snapshot.py` | 110 行 | checkpoint 快照恢复测试。
- `tests/core/test_kvcache_artifacts.py` | 16 行 | KV cache 产物文件存在性测试。
- `tests/core/test_prompt_contracts.py` | 80 行 | 提示词契约测试。
- `tests/core/test_protocol_scaffold.py` | 56 行 | 协议脚手架测试。
- `tests/core/test_shared_tools_validation.py` | 255 行 | 共享工具校验测试。
- `tests/evaluation/__init__.py` | 1 行 | evaluation 测试包导出。
- `tests/evaluation/test_scoring.py` | 574 行 | 评分逻辑测试。
- `tests/evaluation/test_workload_bundle.py` | 195 行 | workload 打包与结构测试。
- `tests/generateConversation/test_conversation.py` | 261 行 | 对话生成流程测试。
- `tests/generateScript/test_conflict_builder.py` | 122 行 | 冲突 ground truth 构造测试。
- `tests/generateScript/test_guarantee_planner.py` | 55 行 | 保底调度规划测试。
- `tests/generateScript/test_memory_update_answer_store.py` | 180 行 | 记忆更新答案存储测试。
- `tests/generateScript/test_memory_update_checkpoint.py` | 38 行 | 记忆更新 checkpoint 测试。
- `tests/generateScript/test_memory_update_models.py` | 101 行 | 记忆更新模型测试。
- `tests/generateScript/test_memory_update_pipeline.py` | 442 行 | 记忆更新流水线测试。
- `tests/generateScript/test_memory_update_reviewer.py` | 323 行 | 记忆更新 reviewer 测试。
- `tests/generateScript/test_schedule_packages.py` | 377 行 | 调度任务包与保底策略测试。
- `tests/generateScript/test_script.py` | 129 行 | 脚本生成基础测试。
- `tests/generateScript/test_topic_manager_update_state.py` | 182 行 | 话题状态推进测试。
- `tests/kvcache/kvcache_test_result.json` | 47 行 | KV cache 测试结果样本。
- `tests/kvcache/test_kvcache.py` | 344 行 | KV cache 外部调用测试。
- `tests/kvcache/test_kvcache_langchain.py` | 137 行 | LangChain 场景下的 KV cache 测试。
- `tests/presentation/test_output_contract.py` | 59 行 | 输出契约测试。
- `tests/presentation/test_reporting.py` | 168 行 | 报告聚合与展示测试。
- `tests/presentation/test_workload_report.py` | 55 行 | workload 报告测试。
- `tests/test_avoidance.py` | 154 行 | 回避能力测试。
- `tests/test_mem0_adapter.py` | 224 行 | Mem0 适配器测试。
- `tests/test_new_features.py` | 190 行 | 新功能集成测试。
- `tests/test_preference_reasoning.py` | 174 行 | 偏好推理测试。
