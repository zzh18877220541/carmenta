# 调研记录（Discovery Log）

本文档是调研任务的总索引。**每次开始调研前必读本文件**，避免重复调研。

调研含义：对代码库的内部调研，以及对外部资料（论文 / 开源项目 / 文档 / 网络）的外部调研，都算调研。

- 单次调研正文见 `agent_log/discovery/YYYY-MM-DD-HHMM-<标题>.md`
- 任务记录（实现 / handoff / review）见 `agent_log/updates/`
- 变更总索引见 `agent_log/changelog.md`
- 月度总结、审计和设计草案见 `docs/archive/`

索引条目格式：

```markdown
## YYYY-MM-DD HH:MM 标题
- 正文：`agent_log/discovery/YYYY-MM-DD-HHMM-<标题>.md`
- 任务：接收到的调研任务
- 目的：为什么调研
- 成果：调研得到的核心结论
```

---

## 2026-07

### 2026-07-07 15:50 Mem0 与 Carmenta 上下文差异
- 正文：`agent_log/discovery/2026-07-07-1550-mem0-carmenta-context-diff.md`
- 任务：用户认为 `search web` 场景在当前工具集中没有对应能力，要求输出 mem0 与 Carmenta 的上下文差异以便决策
- 目的：明确两类助手实际收到什么上下文、工具能力如何暴露、哪些错误能归因于上下文差异，哪些应归因于测试场景或被测助手行为
- 成果：确认当前工具集没有 `search_web/news/sports` 类工具；相关场景应标记为工具幻觉/不可用能力测试或从普通测试集中移除。mem0 相比 Carmenta 缺少结构化 turns、记忆召回诊断、sandbox/tool boundary 解释，这会放大误用工具，但无法弥补工具集缺 web 能力的根因

### 2026-07-07 15:09 Carmenta oracle 状态调研
- 正文：`agent_log/discovery/2026-07-07-1509-carmenta-oracle-status.md`
- 任务：用户询问当前 Carmenta 是否是 oracle，即是否把所有正确答案喂给它回答
- 目的：区分 Carmenta 的助手上下文、user-sim 的 canonical truth 注入、trigger feedback 和 AnswerStore/reviewer truth 路径，避免 baseline 解读错误
- 成果：确认 Carmenta 不是直接 oracle；它不会收到 `answer_specs` / `ground_truth_summary`，只看到对话历史和自身 memory store 召回结果。冻结 truth 会注入 user-simulator，使用户在 setup/update 阶段说出 canonical 答案，并在 trigger 后反馈，因此属于从用户话语和反馈中学习的白盒记忆助手，不是全答案 prompt oracle

### 2026-07-07 14:52 Experiment wrap-up gap audit
- 正文：`agent_log/discovery/2026-07-07-1452-experiment-wrapup-gap-audit.md`
- 任务：用户想对当前项目做一次小收束，暂定使用 mem0、full-context、RAG 得到一个结果，并询问目前还差什么；用户强调主要担心 bug，而不是能否跑起来
- 目的：判断当前仓库离一组可信 baseline 结果还差哪些验证、修复或重跑，重点识别会污染结论的 bug 风险
- 成果：确认 baseline 类型注册存在，但本地没有 mem0/RAG/fullcontext 的当前可评分 run；旧 carmenta short-test 产物缺 overall 覆盖且 workload format 2.0 不能被当前 rescore 读取；最短收束路径是重新生成当前格式 workload，先跑 carmenta sanity，再按 fullcontext、RAG、mem0 顺序跑完整 replay 并检查 reset、health、case coverage 与 review/scoring 完整性

## 2026-06

### 2026-06-30 21:57 Codex stream 断连根因排查
- 正文：`agent_log/discovery/2026-06-30-2157-codex-stream-disconnect-root-cause.md`
- 任务：用户反馈 `019f174d-9610-78d2-bce7-8112121299c1` session 频繁出现 `stream disconnected before completion: stream closed before response.completed`，希望定位原因；用户使用 LLM Center 且其他项目同步大规模调用没有同类问题
- 目的：区分当前仓库 runtime 代码、Codex 配置、LLM Center 中转、Responses SSE 协议、上下文膨胀和自动续跑对断流的影响
- 成果：确认短 SSE 探测能收到 `response.completed`，端点不是整体不可用；当前 session 后半段存在 `180k-244k` 单轮输入、`262k` 工具输出、5 次 `last_agent_message=null` 的异常完成，旧 Codex 日志中同类事件显示上游 throughput limit；结论是 LLM Center Responses HTTP stream 在长上下文/高推理/自动续跑/潜在并发下提前结束，Codex 未收到 `response.completed` 后报错

### 2026-06-30 20:34 WorldAgent 当前职责边界调研
- 正文：`agent_log/discovery/2026-06-30-2034-world-agent-role-audit.md`
- 任务：用户提出 traffic jam 相关问题，并希望先确认 `WorldKnowledgeAgent` 当前有哪些作用，再决定如何取缔它
- 目的：梳理 WorldAgent 在 runtime、工具、workload fixture、提示词和真实 run 产物中的实际职责，区分必须替换的事实生成路径、可以规则化的渲染路径，以及现有但未真正发挥作用的 replay 机制
- 成果：确认 WorldAgent 当前主要负责 6 个工具的 LLM 模拟返回、三类工具后的环境描述、以及未被 build 使用起来的 `world_fixtures` replay；`get_system_status` 已走 `VehicleState`；建议按 traffic、read_latest_message、weather、ip/express、take_picture、environment description 顺序迁移

### 2026-06-30 14:58 runtime 接手阅读
- 正文：`agent_log/discovery/2026-06-30-1458-runtime-handoff-read.md`
- 任务：用户说明 data 静态数据和 build workload 已完成，即将进入 runtime 开发，要求阅读当前项目
- 目的：确认目录重构后的当前事实、冻结 workload 产物边界、runtime replay 主链路、case/review/scoring 依赖关系，以及进入 runtime 开发前的优先风险
- 成果：确认 runtime 应直接从 canonical `evaluation/runtime`、`evaluation/cases`、`evaluation/review`、`environment` 开始；最新 workload 已冻结 scripts/test_chains/answer_specs/navigation_facts 且 auditor 通过；进入 runtime 前优先跑 benchmark replay smoke，并处理 user-sim/reviewer 的中文 truth hint、全局 registry/live fallback、日志输出与 `run_all.py --steps replay` 语义漂移

### 2026-06-30 14:53 avoidance 相关 benchmark cards 梳理
- 正文：`agent_log/discovery/2026-06-30-1453-avoidance-related-benchmark-cards.md`
- 任务：用户询问 `docs/research/benchmark_cards` 中是否有 avoidance 相关任务，以及其他 benchmark 是如何实现的
- 目的：从本地 benchmark cards 中梳理 hallucination refusal、abstention、not-answerable、forgetting absence 等与 MileTalk C7 avoidance 相关的方法
- 成果：没有完全等价的“用户主动提起不存在长期记忆”任务；最相关的是 EngramaBench 的 fabricated premise abstention、EMemBench 的 precondition-fail adversarial negatives、CAR-bench 的不可完成车载任务拒答、HaluMem 的 memory hallucination 操作级归因、Memora 的 forgetting_absence/FAMA、PersistBench 的 memory safety/privacy 负向使用约束

### 2026-06-30 10:35 miletalk 目标目录心智模型
- 正文：`agent_log/discovery/2026-06-30-1035-miletalk-target-directory-model.md`
- 任务：用户同意 P0 并追问 P1 迁移影响、`world_knowledge` 去留、registry 依赖、world/benchmark 命名、testchain/pipeline 边界，要求综合给出符合心智模型的树状结构
- 目的：把目录审查从错位清单推进到目标架构命名、职责归属和迁移顺序，为 runtime 前目录整理提供决策依据
- 成果：建议目标五层为 `core/` 纯领域、`data_catalog/` 静态数据资产、`environment/` 工具与沙盒运行环境、`evaluation/` workload/cases/runtime/review、外加 assistants/presentation/configs；`benchmark` 改为 `data_catalog`，`testchain` 改为 `cases`，`pipeline` 改为 `runtime`，`world_knowledge` 抽为 environment external-world service，`profile_truth_pack` 对应代码名收敛为 `profile_answers.py`

### 2026-06-30 10:28 miletalk 目录心智模型审查
- 正文：`agent_log/discovery/2026-06-30-1028-miletalk-directory-mental-model-audit.md`
- 任务：用户指出当前仍是目录匹配心智模型的问题，要求检查 `miletalk/` 目录架构是否匹配当前心智模型
- 目的：对照冻结 workload 两阶段架构，审查 `miletalk/` 实际目录、文件归属和 import 关系，定位会误导后续开发的目录边界
- 成果：目录大方向已经接近，但尚未完全匹配；`workload_build/`、`pipeline/`、`benchmark/`、`testchain/`、`world/` 边界已成形，剩余主要问题是 runtime 回引 build 私有 helper、`core/` 混入工具运行态和 evaluation agent 依赖、active docs 残留旧 `core/map_*` 与 `evaluation/agents/screenwriter.py` 路径，以及根级 `registry.py` 依赖 benchmark 编译规格

### 2026-06-29 23:44 workload test build 链路审查
- 正文：`agent_log/discovery/2026-06-29-2344-workload-test-build-chain-audit.md`
- 任务：用户要求重新完整运行一次 `build workload test`，并检查生成产物里的所有记忆链条和记忆类型是否合理
- 目的：用最新代码生成 `test` profile workload，并在 auditor 之外二次审查 `test_chains`、`answer_specs`、stage 前缀和各记忆类型分布
- 成果：build 与 auditor 通过；确认 pre schedule setup 和 procedural implicit opening 修复有效；发现 temporal schedule recall 缺 `schedule_recall:`、navigation recall 仍为占位符、avoidance 未进入 `test_chains`、coverage target 仍有 procedural 命名漂移

### 2026-06-29 23:11 workload build 前序问题复盘
- 正文：`agent_log/discovery/2026-06-29-2311-workload-build-issue-recap.md`
- 任务：用户说明 `data/` 静态数据已完成一轮清理，要求回看 workload build 相关旧调研和实现记录，梳理曾发现的问题与未解决项
- 目的：在继续 build workload 前对齐已解决问题、当前代码状态和剩余风险，避免重复处理已落地事项
- 成果：确认 build 主链路已规则化并通过 smoke/test benchmark build audit，剩余重点是 stage metadata 迁移、setup canonical 投影、live/debug prefix 捕获错配、coverage target 命名漂移、Stage 3 binding store 线程安全、CLI 文档漂移和重叠入口

### 2026-06-26 14:08 schedule_answer_pool 与 schedules.json 关系
- 正文：`agent_log/discovery/2026-06-26-1408-schedule-pool-vs-schedules-json.md`
- 任务：确认 `data/schedule_answer_pool.yaml` 和 `data/schedules.json` 是否会冲突
- 目的：区分两个同名近似数据文件在当前 build/eval 链路中的职责与读取方
- 成果：当前不会冲突；`schedule_answer_pool.yaml` 是当前 benchmark schedule canonical slot 的候选池，`data/schedules.json` 在当前代码中没有读取方，属于旧中文 pipeline 样本/产物

### 2026-06-26 14:04 answer_generator 写入目标
- 正文：`agent_log/discovery/2026-06-26-1404-answer-generator-write-targets.md`
- 任务：确认 `answer_generator` 会改哪些文件
- 目的：区分生成器自身的读取依赖、内存返回值，以及 CLI 落盘时真实会覆盖的文件
- 成果：`answer_generator.py` 本身不写文件；通过 `scripts/benchmark_generate_answers.py` 默认会写 `data/benchmark/profile_truth_pack.yaml` 与 `data/benchmark/schedule_answer_overrides.yaml`，可用 `--truth-pack` / `--schedule` 改输出路径

### 2026-06-25 15:30 build workload 纯规则化 screenwriter 设计
- 正文：`agent_log/discovery/2026-06-25-1530-build-pure-rule-screenwriter-design.md`
- 任务：把 1530 稿 C4「正确性 100% 规则化」落到 screenwriter；触发自 smoke build 暴露的前缀 contract mismatch、schedule 时间对不上、剧本缺医院名三问题
- 目的：用纯规则生成全部 stage description（去 LLM）、先编译后渲染（剧本=canonical 投影）、修正 schedule 三时间语义；并评估对 runtime 的影响
- 成果：三问题同根=测试 stage 真值由 LLM 即兴/事后随机；确认决策（方案1 分两步先 build 后 runtime / 全部 stage 规则化 / 先编译后渲染 / 三时间=告知=发生、上车提前、到达≈告知）；探查证明 runtime 本步零改动（trigger/capture/review 只读前缀+answer_spec，不读剧本台词；compile 不读 stage.description，调换顺序数据安全）；穷举 11 个测试 stage + 非测试 stage 渲染策略；落地分 4 步（schedule 三时间+先编译后渲染 / 测试 stage 规则渲染去前缀依赖 / 非测试 stage 规则化关 LLM / 波3 runtime 切 metadata）

### 2026-06-24 17:21 workload 执行链路与运行时分层组织
- 正文：`agent_log/discovery/2026-06-24-1721-eval-workload-runtime-organization.md`
- 任务：在 build workload 目录心智模型之外，继续调研“有了 workload 后，agent 如何基于角色档案和剧本对话、调用工具、user-sim/reviewer 如何读取 workload 答案”的代码组织
- 目的：还原 frozen workload replay 的真实代码链路，区分 core 基础层、workload build、evaluation runtime、assistant adapter、review/scoring 和工具环境层
- 成果：当前 `WorkloadBundle` 已是 build/eval 冻结契约；`EvaluationPipeline.run()` 恢复 profile/test_chains/answer_specs/navigation facts 后执行 session；user-sim 通过 compiled spec hint 和 confirmed_memories 消费 workload 答案；reviewer 同时支持 AnswerStore 与 compiled spec，benchmark 方向应收敛到 compiled spec；`core.tools*` 目前混合了业务工具、工具运行时上下文和评测导航状态，建议后续拆出 `evaluation/runtime` 与工具环境层，并让 `assistants/` 只保留被测 agent 适配

### 2026-06-24 16:58 core 与 build frozen-workload 冗余扫描
- 正文：`agent_log/discovery/2026-06-24-1658-core-and-frozen-workload-redundancy.md`
- 任务：扫描 build frozen-workload 目标下的冗余，并补充检查 `miletalk/core` 中多轮重构留下的重复/兼容残留
- 目的：按“世界地图可生成、profile 可生成、主题硬编码、具体人物记忆内容离线生成并冻结”的目标，区分可删、需迁移后删、应保留的模块
- 成果：核心冗余集中在 `core.models` 旧别名、`SessionTestBinding/TestCaseDefinition` compat 层、`AnswerStore` live truth 与 frozen truth 双源、`profile_truth_pack` 与 per-type answers 双源、`answer_compiler` fallback、`build_workload.py`/`benchmark_build.py` 入口重叠、`run_eval.py` stub 与文档漂移、`map_provider` thin wrapper、`address_provider` 过度抽象、未用 Traffic 类型和 `output_patches` 旧 API。`NavigationTools` / `navigation_state` / `tools_navigation` 名字相近但职责不同，不建议直接当重复删除

### 2026-06-24 15:30 build workload 纯规则化：真值唯一化、答案"生成-冻结"流水线与发布形态
- 正文：`agent_log/discovery/2026-06-24-1530-build-workload-pure-rule-truth-and-release.md`
- 任务：承接方案 B 的多轮讨论，把"screenwriter 漏前缀/哪个偏好"上升为根本决策——build workload 是否及如何纯规则化
- 目的：定真值唯一来源、setup/recall 作者权归属、偏好可扩展模型与发布形态，消除运行时即兴真值与不可复现性
- 成果：**共识=build workload 走纯规则**，ground truth 全部"离线生成+冻结"、运行时零 LLM、LLM 仅作可 ablate 的真实感旋钮。核心发现：①方案 B 的 `stage_id` 集合 reconcile 只防漏/重、不防 swap/drift（语义校验是承重墙）；②canonical bank 覆盖率实测仅 **22%（179/230 缺失、17/24 话题零覆盖）**，其余靠运行时即兴/随机——纯规则真实代价=把 179 格搬进离线冻结 bank；③`answer_bank.py:60` 默认只读 `profile_truth_pack`，`preference_answers`/`procedural_answers` 是死的重复源；④`canonical_value` 本就是第一人称原话→setup 逐字渲染即可，"两个真值/说错"消失；⑤偏好=工具 schema 投影，扩展性与打分耦合成反比；⑥发布=主发干净冻结集+harness、生成器（≈本 pipeline 暴露 seed）为加分，validation(schema/一致性/judge 一致率/provenance) 必做。待定：claim 类型、ICLR runway、setup 模板 vs 小模型揉乱。承接 2026-06-24-1137

### 2026-06-24 11:37 方案 B：stage 槽位 + LLM 编排回填（stage 身份结构化）设计稿
- 正文：`agent_log/discovery/2026-06-24-1137-stage-slot-binding-plan-b.md`
- 任务：把 screenwriter 漏前缀/无法定位“哪个偏好 setup”的问题，收敛成方案 B 的可落地设计
- 目的：保留 LLM 剧本编排能力的同时，把 stage 测试身份结构化（kind/topic_id/test_id/answer_spec_id/capture_bucket/is_trigger），并为 turn 级语义校验、prefix 降级、answer truth 唯一化打基础
- 成果：定方案 B=“规则发带 stage_id 的测试 stage 卡片 → LLM 编排整段剧本并按 stage_id 回填 description → 规则确定性 reconcile 注入控制字段”；stage_id=`{test_id}:{payload_kind}:{lifecycle_stage}` 与 answer_spec_id 同源；Stage 加 Optional 字段对 round-trip 安全；运行时分双轨期/降级期迁移，prefix 暂留逐步删；承接 2026-06-23-1808 调研

### 2026-06-23 18:08 screenwriter stage 前缀作用与替代方案
- 正文：`agent_log/discovery/2026-06-23-1808-screenwriter-stage-prefix-alternatives.md`
- 任务：分析 screenwriter 生成剧本漏掉前缀导致最终结果错误的问题，思考前缀作用、可替代办法及替代办法是否能覆盖现有功能
- 目的：判断 stage 前缀是否只是文本格式，还是 pipeline 控制信号，并给出更稳的架构方向
- 成果：前缀当前承担 stage 类型、AnswerStore 捕获、trigger 检测、Reviewer 抽取、case type 归类、User/Screenwriter 行为提示与展示等多重职责；可用结构化 stage metadata 替代，把 `stage_kind`/`capture_bucket`/`is_trigger_stage`/`binding_id` 等作为权威来源，前缀降级为展示和历史兼容。短期可自动补前缀，中期推荐 `Stage` 增加 metadata 并让运行时优先读结构化字段

### 2026-06-23 16:00 scenario_validator 规则化方案：脱离 LLM
- 正文：`agent_log/discovery/2026-06-23-1600-scenario-validator-rule-based-proposal.md`
- 任务：让 scenario_validator 不依赖 LLM，用规则式实现
- 目的：消除 scenario_validator 的 LLM 成本（smoke 18 次/27s，切 benchmark_time_planner 后第二大瓶颈）
- 成果：LLM 实际只做 4 条规则（能源类型匹配/子女要求/通勤需工作/其他宽松判断），且基础设施已齐备——`profiles.py:infer_tags_from_profile` 已能判断 electric/phev/fuel，`Scenario.requires_children` 字段已标记，scenarios.yaml 有明确补能场景 id（scene_ev_charge_urgent/scene_gas_station_refuel）。方案：复用 profiles.py 能源判断 + scenario.id/destination 关键词匹配 + requires_children + occupation 判断，默认通过符合 prompt"宽松判断"意图。风险低，预期 validator 耗时 27s→0

### 2026-06-23 12:45 benchmark_time_planner 切换风险 + Stage 3 并发可行性评估
- 正文：`agent_log/discovery/2026-06-23-1245-benchmark-planner-and-concurrency-risk-assessment.md`
- 任务：评估走 benchmark_time_planner 的风险，以及 Stage 3 并发是否存在数据依赖
- 目的：为优化 build-workload 耗时提供风险判断与实施方案
- 成果：**重大发现**——`build_workload.py:52` 硬编码 `schedule_layout="legacy-flat"`，覆盖了 profile 的 `weekday-template`，导致 benchmark_time_planner（纯规则、已实现）被完全旁路，所有 session 都走 LLM time_scheduler（~39s/次）。①切 benchmark_time_planner：weekday_template 路径下字段齐全零风险，但需先修硬编码；②Stage 3 并发：切 benchmark_time_planner 后 screenwriter 实例状态（pre_time/memory_topic_time）不再参与计算，session 间无状态依赖，可安全线程池并发（LLM 调用主体可并发，结果回主线程聚合）；③进一步可规则化 screenwriter 消除 LLM+重试。组合"修硬编码+并发"可把 test 从 ~40min 降到 ~10min

### 2026-06-23 12:36 build-workload 耗时瓶颈量化分析
- 正文：`agent_log/discovery/2026-06-23-1236-build-workload-bottleneck-analysis.md`
- 任务：定位 `build_workload.py --profile test` 耗时极长的瓶颈
- 目的：找出耗时主因并给出优化方向
- 成果：smoke 实测单 session 77s（含嵌套 time_scheduler 39s），test ~30 session 串行 → 35-45 分钟。主因=Stage 3 完全串行无并发；次因=first_session 未走 benchmark_time_planner 仍调 LLM time_scheduler（可省 39s/session）；screenwriter contract 重试最多 5 次会翻倍。优化建议按 ROI：①修 first_session 走 benchmark planner 省 30-50% ②Stage 3 并发提速 N 倍 ③降重试 ④scenario_validator 缓存预热

### 2026-06-23 11:31 build_workload 404 根因排查：BASE_URL 缺 /v1
- 正文：`agent_log/discovery/2026-06-23-1131-build-workload-404-base-url-missing-v1.md`
- 任务：排查 `build_workload.py --profile test` 在 profile 生成阶段报 `openai.NotFoundError: 404 path: '/llm/chat/completions'`
- 目的：定位 404 根因并恢复 workload 生成链路
- 成果：根因是 `.env:1` `BASE_URL=https://llm-center.ali.modelbest.cn/llm` 缺 `/v1` 后缀；`LLM_CENTER_API_KEY` 未配置 → 走 fallback `ChatOpenAI` 直接用该 BASE_URL，LangChain 拼 `/chat/completions` → `/llm/chat/completions` 404（LLM Center 正确入口含 `/v1`，见 `miletalk/llm_center.py:25`）；修复=`BASE_URL` 改为 `.../llm/v1`，验证 GEMINI 调用返回 OK

### 2026-06-12 20:00 GeoNames/GNIS 虚构名碰撞审计
- 正文：`agent_log/discovery/2026-06-12-2000-geonames-gnis-collision-audit.md`
- 任务：对 14 虚构城市及全词库做 GeoNames 全球 + USGS GNIS 精确碰撞校验，支撑 ICLR 论文 "verified zero-overlap" 声明
- 目的：验证当前虚构命名是否与真实地名词典存在精确重名，给出替换计划
- 成果：**169 个 blocking 碰撞，"zero-overlap" 声明当前不成立**。城市级：Wrenfield=真实宾州居民地（★★★，profiles.yaml 用 8 次），Bramleigh/Thornwick 弱（农庄/农场级），Sedgemoor 精确无命中但历史知名需替换；词库：37 district_stem + 42 road_stem + 11 brand 需替换；POI 碰撞 73 条属通用英文组合，论文可限定声明范围至城市/区/路层；外科替换方案：display-name-keeping-slug 零副作用 + 词库原位替换 + profiles sed-patch + GENERATOR_VERSION bump；替换验证工具 `scripts/check_name_collisions.py` 已落盘

### 2026-06-12 11:00 语言策略决断（英文单语）与虚构英文城市先例调研
- 正文：`agent_log/discovery/2026-06-12-1100-english-monolingual-fictional-city-precedents.md`
- 任务：用户问双语在顶会是否必要、城市该不该选美国/欧洲真实城市、英文纯虚拟城市生成有无已有工作
- 目的：定投稿语言策略与世界命名策略，并为 novelty 声明找可引文献
- 成果：**英文单语 + 纯虚构城市名**双决断（zh 移出投稿范围；真实城市外壳会泛化"北京+曲江区"预训练冲突问题）；两轮检索确认**无 LLM benchmark 用程序化虚构命名城市做防污染沙盒的直接先例**，三条相邻文献线可引（LiveBench/RepliOA 防污染动机、τ-bench/CAR-bench/DeliveryBench 合成环境、图形学 PCG 师承）；CAR-bench 用真实城市名是 related work 正面对比点；决策当日已全栈执行（见 updates 2026-06-12-1900）

### 2026-06-11 19:30 World 生成器机制、可扩展性边界与词库污染诊断
- 正文：`agent_log/discovery/2026-06-11-1930-world-generator-scalability-lexicon-diagnosis.md`
- 任务：用户问 world 生成是不是硬编码、为何区名/路名跨城重复、24×24/1024×1024 可不可行、POI 会不会"名字含 A 区却不在 A 区"，并要求 subagent 搜现成虚拟词库
- 目的：评估世界层是否撑得起 ICLR 规模化与防污染声明
- 成果：生成器是两段式程序化管线非硬编码；**纠正红队误判**——"北京用西安区名"不是 bug，profiles 与合成世界自洽，真 bug 是词库仅 ~10 个 district stem 且含真实地名（曲江区现身 9/14 城）；可扩展边界第一在词库（24×24~36×36 可行，1024×1024 无意义），算法瓶颈 O(E²) 掉边与 300 重试命名；POI 的名/址/区三方由 edge_district 派生**必然一致**，仅几何坐标可跨界 ~80m 且不可观测；无现成虚构词库可复用，程序化生成 + blocklist（THUOCL→后转 GeoNames/GNIS）是正解

### 2026-06-11 18:30 GT 注入起源考古与 feedback 机制评估
- 正文：`agent_log/discovery/2026-06-11-1830-gt-injection-origin-feedback-insight.md`
- 任务：用户问当初给 user-sim 加 GT 的原因，以及"助手错了让用户提醒、看后续能否答对"的 feedback 有无 insight
- 目的：决定红队发现的 GT leak 该怎么处置——纯删还是改造保留
- 成果：起源为 commit d6d594a（2026-02-09）有意设计的"累积反馈机制"非泄漏事故；裁决 **idea 有 insight（correction uptake 是少有覆盖的能力维度），always-on 实现污染数据**（回灌污染/不公平/方法论自我矛盾）；处方 = 默认 verdict-only（铁律项）+ correction-repair 专用测试链（C3 变体，~1-1.5 周弹性项，G1 gate 决断）

### 2026-06-11 13:49 三疑虑审查（工具集/隐私/C6）+ 红队扫描：裁决与工作量重核算
- 正文：`agent_log/discovery/2026-06-11-1349-toolset-privacy-c6-redteam-audit.md`
- 任务：用户提出三个投稿疑虑（工具集标准性 / 车载记忆隐私 / C6 主动服务单薄），并要求沿此思路红队审查仓库
- 目的：在 ICLR 15 周跑道下对疑虑定级给对策，扫出新雷区，重核算工作量
- 成果：工具集中威胁（有效动作面≈80+ 顶回规模质疑；必修动作裁决闭环+schema enum）；隐私低威胁高机会（全合成辩护成立，遗忘链可化为 C7 升级卖点）；C6 用户两前提均不成立（工具集根本没有提醒工具；程序性隐式/时间冲突拦截本质都是主动服务被归错维度）但真软肋是零生成路径+无 precision 侧；**红队新增致命两条：user-sim 持 GT 且会说出正确答案（session_runner L461-491，回灌污染+方法论自我矛盾）、实质单语+"面壁同学"97 处硬编码（双盲匿名风险）**；总工作量超载 ~5 周，给出四条铁律与压缩/牺牲菜单

### 2026-06-11 11:12 ICLR 2027 投稿战略：venue 决断 / story 定稿 / 实验包 / 倒排时间表
- 正文：`agent_log/discovery/2026-06-11-1112-iclr-2027-submission-strategy.md`
- 任务：用户询问如何把 MileTalk 冲 ICLR benchmark 论文，4 路并行（卡片证据底牌 / ICLR 接收标准与拒稿先例实查 / 8 篇 ICLR 接收 benchmark 精读 / 三条 story 压力测试）
- 目的：确定投稿 venue、论文 story、must-have 实验包与时间表
- 成果：主投 ICLR 2027（推算 full DDL ≈ 9/24，剩 15 周），备投 COLM 2027 → NeurIPS 2027 E&D，不占 ARR；story 定为「记忆→可靠动作+主动服务+克制」(C5/C6/C7) 主轴 + 两阶段协议骨架；**跨设备 claim 整条作废（grep 实锤代码零痕迹）**、"确定性沙盒"措辞放弃改报分层方差；must-have 13.5 人·周 vs 15 周跑道零冗余；G1=7/14、G2=8/18 决断点；headline 候选 H1 召回-行动鸿沟 / H4 pass^k 崩塌；judge kappa 与 user-sim 真实性审计必须正文自带（MemoryBench rebuttal 补救无效先例）

### 2026-06-10 21:46 项目现状全面盘点与推进路线图
- 正文：`agent_log/discovery/2026-06-10-2146-project-status-and-roadmap.md`
- 任务：用户询问项目当前应如何继续推进，五路并行核查仓库真实状态（沙盒迁移/测试/论文/git 卫生/实验就绪度）
- 目的：在沙盒迁移当天落地后，找出论文关键路径上的真实阻塞点并给出排序
- 成果：判定处于"基建期收尾、实验期未开局"交界；核心阻塞=历史上从未产出 overall_score 非空的评分（C6 无生产者 + 最新 run total_cases=0）；高危=.env 含 14 个真实 key 已进 codeup 远端历史；沙盒 P2 两项（确定性路况/anchor 接编剧）被跳过无记录；路线图：本周止血+评分出数 → 2-4 周主实验通路（no-memory 基线、外部助手回归、Phase 4 路况）→ 论文前可信性实验；附砍单清单与 5 个待拍板决策点

### 2026-06-10 14:25 离线沙盒地图论文做法对比 + 替换高德 API 设计提案
- 正文：`agent_log/discovery/2026-06-10-1425-offline-sandbox-map-design-proposal.md`
- 任务：为替换高德 API 构建离线沙盒地图，调研相关论文做法并给出适合本项目的提案
- 目的：实时 API 不符合 benchmark 精神（不可复现、数据污染、不可发布），需确定沙盒地图技术路线
- 成果：梳理三条路线（TravelPlanner 快照固化 / CAR-bench 真实骨架+合成内容 / DeliveryBench 纯程序化）；全量盘点出 MileTalk 实际需求面仅"4 查询 + 1 路线"且 polyline/任意中途起点硬需求排除纯查表方案；推荐"合成虚拟城市（代码管结构、LLM 管表皮）+ 在线图路由"杂交方案，附 4 个超越竞品的优化点（连续位置仿真/确定性路况/anchor manifest/零版权可发布）与迁移顺序

### 2026-06-05 15:23 MileTalk claim 与 benchmark cards 快速复核
- 正文：`agent_log/discovery/2026-06-05-1523-miletalk-claim-benchmark-cards-review.md`
- 任务：用户询问 benchmark cards 已有大量论文卡片的前提下，MileTalk 当前 claim 是否成立
- 目的：从已落盘对比表与最接近竞品卡片判断「车载场景 + 长时记忆 + 对话式 on-policy + 工具/问答结合 + 服务动作闭环」这一 claim 的可信度、风险点与更稳妥表述
- 成果：方向成立但独占性不足；不能再主打「on-policy 稀缺」。更稳 claim 是「长期记忆如何在车载服务 Agent 中转化为可靠动作与主动服务，并在不确定时克制」；若实现跨设备/跨端侧一致性，则「跨设备 + on-policy + action 闭环 + 长期记忆」可成为最硬 novelty

### 2026-06-01 03:00 on-policy 记忆评测广覆盖扫描：修正「只有 4 篇」偏低结论
- 正文：`agent_log/discovery/2026-06-01-0300-onpolicy-broad-scan-correction.md`
- 任务：用户质疑「on-policy 只有这么点吗」，承认此前 4 篇不可信(横扫任务空返回+只实锤已知候选)，5 路并行广覆盖扫描(对话/个性化/agent+user-sim/proactive/中文车载端侧)
- 目的：修正 on-policy 名单偏低问题，给出可信终值，重审 MileTalk 独占性
- 成果：**on-policy 远不止 4 个,现知 ≥7 个**——新增 PERMA/π-Bench/STATE-Bench(代码实锤)/PAL-Bench/LifeSim-Eval(中文,待全文核实)；传统对话记忆 benchmark(LoCoMo/MemoryBank/MSC等)经核实全 off-policy；**关键修正:「on-policy 稀缺」论述不再成立,MileTalk 真正核心壁垒是「跨设备」**(五路广扫无任何工作做跨设备记忆迁移评测),独占组合调整为「跨设备+on-policy+action+车载」,最接近威胁 π-Bench(缺跨设备)；3 篇重点(PERMA/STATE-Bench/π-Bench)派精读产卡片中

### 2026-06-01 01:30 AMemGym 种子调研：on-policy 评测版图 + 引用网络 + user-simulator 方法学
- 正文：`agent_log/discovery/2026-06-01-0130-amemgym-onpolicy-citation-network-usersim.md`
- 任务：以 AMemGym(arXiv:2603.01966) 为种子，核实「是否完全 on-policy」并 4 方向并行调研（卡片+4.2 / 引用网络 / on-policy 横扫 / user-sim 方法学）
- 目的：坐实 MileTalk「on-policy 优于 off-policy 回放」理论背书强度 + 摸清 on-policy 评测版图与独占性 + 为 MileTalk on-policy user simulator 设计提供可借方案
- 成果：核实 AMemGym 为「首句 off-policy 锚点 + 后续 on-policy」混合(整体判 on-policy，带 caveat)，非「完全」；补抓 4.2 reuse-bias 实证(off-policy 复用 gpt-4.1 轨迹致 memory 系统排名翻转 ▼3/▲2)，背书强度升「强」；on-policy 清单 2→3 篇(加 AMemGym)；引用网络定位 MemGym/MemoryArena/PerMem-Bench 等候选(3C 待 bg_a8280148 实锤)；所有同期工作均无「跨设备」维度，MileTalk 四元组合仍独占；user-sim 五类机制(schema-hiding/exposure一致/可复现/GT对齐/on-off可比)整理为 MileTalk 可借清单

### 2026-06-01 00:30 Benchmark 深度卡片 批次C-2：个性化 9 篇精读落盘
- 正文：`agent_log/discovery/2026-06-01-0030-benchmark-cards-batch-c2-personalization.md`
- 任务：多 agent 并行全文+代码精读「个性化」批次 9 篇 benchmark，逐篇产 14 维深度卡片并落盘
- 目的：补齐竞品卡片知识库的个性化版图，为 MileTalk related work 与 C3 维度差异化定位提供弹药
- 成果：9 张卡片落盘（MemoryCD/PrefEval/PersonaMem(v1+v2)/MemConflict/Memora/PerMemBench/PersistBench/EngramaBench/LongLaMP）；全部 frozen/离线/off-policy + no action/no device，on-policy 仍仅 2 篇，MileTalk 跨设备+on-policy+action 闭环独占进一步坐实；提炼 C3 可借诊断（FAMA / UOCS+CRS+双层评估 / storage gating F1·FNR·FPR / adversarial preference + collapse curve / 7类 in-situ query / abstention 单独计权 / leakage+sycophancy 安全轴）

## 2026-05

### 2026-05-31 23:44 北航导师匹配与上交大合并排序
- 正文：`agent_log/discovery/2026-05-31-2344-buaa-advisor-fit.md`
- 任务：在上海交大导师建议基础上，加入北航一起比较
- 目的：筛选北航与 MileTalk 项目方向匹配的老师，并和上交大候选合并排序
- 成果：北航首推柳泽明；第二梯队童咏昕、刘祥龙、刘偲；合并排序仍首推上交大张倬胜，柳泽明进入第一梯队

### 2026-05-31 23:40 上海交大导师匹配建议
- 正文：`agent_log/discovery/2026-05-31-2340-sjtu-advisor-fit.md`
- 任务：了解 MileTalk 项目，并判断适合找哪些上海交大老师指导
- 目的：把项目定位与上海交大相关导师方向匹配，给出优先联系建议
- 成果：首推张倬胜；组合建议张倬胜+胡川或张倬胜+温颖；具身扩展可找李永露/穆尧，语音对话产业化可找俞凯

### 2026-05-31 22:51 Benchmark 深度卡片体系 + 动静态三维口径定死 + P0 8 篇精读
- 正文：`agent_log/discovery/2026-05-31-2251-benchmark-cards-and-dynamics-rubric.md`
- 任务：按用户要求把对比表升级为"不读原文也能掌握全貌"的逐篇深度卡片，并把动静态定义定死写进 skill
- 目的：建可引用自解释竞品知识库 + 统一动静态判据
- 成果：3A/3B/3C 口径定死（3B=历史是否 agent 生成；3C 专指 user 语言）；新建 benchmark_cards/ + 8 张深度卡片；重判发现 on-policy 极稀缺（8 篇仅 CAR-bench），MileTalk 在线+on-policy 是真差异化

### 2026-05-31 21:00 U 维 on-policy/off-policy 重判与对比表修正
- 正文：`agent_log/discovery/2026-05-31-2100-on-policy-off-policy-reclassification.md`
- 任务：继续上轮未完成的 U 列重判收尾，把对比表旧 scripted/reactive 口径全面改为 on-policy/off-policy
- 目的：让 benchmark 对比表第 3 子维度口径正确、可用于论文 related work
- 成果：全表 40+ 行 U 列已无 scripted/reactive；执行域多 on-policy、纯对话/QA域多 off-policy；DialSim 等特例与 MileTalk on-policy（AMemGym 背书）落点已写入；skill 模板同步

### 2026-05-31 20:32 opencode thinking block 400
- 正文：`agent_log/discovery/2026-05-31-2032-opencode-thinking-block-400.md`
- 任务：排查 opencode 报错 `thinking or redacted thinking blocks in the latest assistant message cannot be modified`
- 目的：判断错误是否来自本仓库代码，并给出恢复与规避建议
- 成果：确认该错误高度符合 Claude/Anthropic extended thinking 多轮会话历史校验失败；本仓库未发现 opencode 配置或主动改写 signed thinking block 的业务链路；建议新开/清理 session、关闭 extended thinking 或升级 opencode/provider

### 2026-05-31 19:45 端侧记忆四领域深度调研（机器人/GUI/家居可穿戴/通用）
- 正文：`agent_log/discovery/2026-05-31-1945-on-device-memory-four-domain-deep-survey.md`
- 任务：以种子文献为起点，四领域各开 subagent 展开更大调研
- 目的：为"端侧统一记忆评测"提供完整竞品版图 + 各域 taxonomy + 坐实"统一"空白
- 成果：多方独立证实"跨端侧统一长期记忆评测"是真空白；各域单独已拥挤；提炼可借鉴评分范式（状态对齐拆分/memory-to-control gap/在线防泄漏/forgetting-aware/双轨评分）+ 统一框架差异化论证

### 2026-05-31 19:20 端侧/具身设备统一记忆评测 + VehicleMemBench 精读
- 正文：`agent_log/discovery/2026-05-31-1920-on-device-unified-memory-and-vehiclemembench-deepdive.md`
- 任务：精读 VehicleMemBench 全文并与 MileTalk 对比；调研端侧/具身设备记忆 benchmark 全景
- 目的：评估 MileTalk 是否扩展到"端侧设备统一记忆评测"
- 成果：确认"跨端侧统一记忆评测"高度空白；VehicleMemBench 与 MileTalk 互补非替代，MileTalk 在离线世界沙盒+主动服务+C1-C7 上独占优势；明确硬伤（多用户、LLM-judge 客观性）及反击点

### 2026-05-31 18:50 离线世界沙盒 + 车载记忆 Benchmark 外部调研
- 正文：`agent_log/discovery/2026-05-31-1850-offline-world-sandbox-and-vehicle-benchmark-survey.md`
- 任务：深挖 OSM+ 与 DeliveryBench 实现，调研车载/合成地图 benchmark
- 目的：为离线世界沙盒（world_sandbox.py）提供架构参照 + 摸清投稿竞品
- 成果：确认 VehicleMemBench / CAR-bench 两个直接竞品必须对标；确立"合成生成 + OSM-like schema + 本地路由 + 可审计 episode"沙盒方案
