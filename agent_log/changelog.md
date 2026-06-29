# 更新记录

本文档是实现任务和里程碑级变更的总索引。

- 单次实现记录见 `agent_log/updates/`
- 调研任务索引见 `agent_log/discovery.md`
- 月度总结、审计和设计草案见 `docs/archive/`

索引条目格式：

```markdown
---
本文档的索引：接收到的任务
最终的成果
---
```

---

## 2026-06-29

### Schedule answer 术语迁移

---
本文档的索引：用户要求立刻做术语迁移，把前序 truth pack 统一后残留的 schedule override active 术语清理为 schedule answer
最终的成果：`BenchmarkAnswerCompiler`、answer bank 调用、测试 mock、测试名和测试索引统一切到 `schedule answer`；active 范围无 schedule override 术语残留；targeted 85 passed，近邻 122 passed，benchmark build smoke 通过
---

- 任务记录：`agent_log/updates/2026-06-29-2306-schedule-answer-terminology-migration-changelog.md`
- 主要结果：
  - `_resolve_profile_schedule_override()` 改为 `_resolve_profile_schedule_answer()`
  - 所有 active 调用使用 `lookup_schedule_answer()` / `list_schedule_topics()`
  - `tests/README.md` 和相关测试名同步为 schedule answer
  - `profile_truth_pack.yaml` 数据内容未重生成，本次只做术语/API 迁移

---

### Profile truth pack 统一 per-profile answers

---
本文档的索引：用户判断 `reasoning_answers` 与 per-profile answers 不同，要求 `profile_truth_pack` 只接受 per-profile answer，并删除 legacy loader
最终的成果：保留 `reasoning_answers.yaml` 作为全局 taxonomy；把 schedule per-profile truth 并入 `profile_truth_pack.yaml` 的 `schedules`；删除独立 `schedule_answers.yaml` 和分散 answer legacy loaders；生成脚本只输出 truth pack；近邻测试 122 passed，benchmark build smoke 通过
---

- 任务记录：`agent_log/updates/2026-06-29-2257-profile-truth-pack-unified-per-profile-answers-changelog.md`
- 主要结果：
  - `profile_truth_pack.yaml` 统一承载 `preferences` / `procedurals` / `reasoning` / `schedules`
  - `reasoning_answers.yaml` 保留为全局 label taxonomy，不进入 truth pack
  - `BenchmarkAnswerBank` 删除 preference/procedural/schedule 分散文件 loader
  - `benchmark_generate_answers.py` 删除 `--schedule`，生成结果只写 truth pack

---

### Benchmark 静态 truth 文件审计与命名收口

---
本文档的索引：用户要求审计 `data/benchmark/` 静态/生成文件，确认 truth pack 引用、preference 答案完整性、procedural 生成工具边界、重复文件，并把 reasoning/schedule 文件名改为 answers
最终的成果：`data/benchmark/` 只保留 5 个 canonical YAML；删除重复且不一致的 legacy per-type answer 文件；补齐 PHEV gas preference truth；procedural answer 生成注入工具边界；新增静态合同测试；近邻测试 122 passed，benchmark build smoke 通过
---

- 任务记录：`agent_log/updates/2026-06-29-2202-benchmark-static-data-audit-changelog.md`
- 主要结果：
  - `reasoning_taxonomy.yaml` 改为 `reasoning_answers.yaml`，`schedule_answer_overrides.yaml` 改为 `schedule_answers.yaml`
  - 删除 `preference_answers.yaml` / `procedural_answers.yaml` 真实 legacy 数据，避免与 `profile_truth_pack.yaml` 双源冲突
  - `profile_truth_pack.yaml` 补齐 `p004` / `p008` 的 `pref_setup_gas`
  - `AnswerGenerator` 对 PHEV 兼容 fuel 类 preference，并在 procedural answer prompt/context 中声明工具边界

---

### Scenario pre_memories 改为 id-only

---
本文档的索引：用户认可将 `scenarios.yaml` 中的 `pre_memories` 改成只写 id 列表，并要求实现
最终的成果：`scenarios.yaml` 的 schedule pre_memories 已改为字符串 id；registry 通过 `schedule_pool.yaml` hydrate 成运行时 `ScheduleTopic`；新增 id 集合一致性和 hydrate 测试；近邻测试 72 passed，benchmark build smoke 通过
---

- 任务记录：`agent_log/updates/2026-06-29-2142-scenario-pre-memory-id-hydration-changelog.md`
- 主要结果：
  - `data/scenarios.yaml` 只保存 schedule topic id，不再重复 name/description
  - `miletalk/registry.py` 读取 `schedule_pool.yaml` 并补齐运行时 `ScheduleTopic`
  - `data/schedule_pool.yaml` 明确为 schedule topic catalog + AnswerGenerator schema
  - 字段锁测试要求 scenario pre_memory ids 与 schedule_pool keys 完全一致

---

### Static data MVP 字段锁定

---
本文档的索引：用户要求对 `procedural_topic.yaml`、`schedule_pool.yaml`、`topics.yaml`、`scenarios.yaml` 做和 preference 一样的静态数据字段收口
最终的成果：procedural recall 子项收敛为 `id/user_line`，general topics 与 scenario pre_memories 删除显式 `topic_type`，schedule_pool 用测试锁定 generator schema 字段；procedural stage 渲染改为 `user_line` 必填；近邻测试 123 passed，benchmark build smoke 通过
---

- 任务记录：`agent_log/updates/2026-06-29-2127-static-data-mvp-field-lock-changelog.md`
- 主要结果：
  - `data/procedural_topic.yaml` 删除顶层 `topic_type` / `update_mode` 与 recall 子项冗余字段
  - `data/topics.yaml` 删除 `topic_type: general`，`data/scenarios.yaml` 的 `pre_memories` 删除 `topic_type: schedule`
  - `data/schedule_pool.yaml` 保持生成 schema 角色，并新增字段锁测试
  - procedural setup / recall / update 缺 `user_line` 时 fail-fast，不再使用 name fallback 台词

---

### Preference topic MVP 字段收敛与 reasoning topic 拆分

---
本文档的索引：用户要求删除 preference fallback 和冗余字段，并把 `reasoning_group` 相关静态内容从 preference topic 拆到 reasoning 自己的静态文件
最终的成果：`preference_topic.yaml` 收敛为普通偏好蓝图；preference 渲染改为 `user_line` 必填；C4 reasoning label 留在 `reasoning_taxonomy.yaml`，setup evidence 拆到 `reasoning_topic.yaml`；旧未调用 reasoning group planner 删除；近邻测试 128 passed，benchmark build smoke 通过
---

- 任务记录：`agent_log/updates/2026-06-29-2056-preference-topic-mvp-cleanup-changelog.md`
- 主要结果：
  - 删除 `preference_topic.yaml` 中旧 reasoning block、`is_unlocked`、显式 `topic_type` / `update_mode` 以及 recall 子项冗余字段
  - `PreferenceTopic` 新增 `category` / `answer_kind`，移除 preference 层的 `reasoning_group` / `reasoning_super_category`
  - preference setup / recall / update 缺 `user_line` 时 fail-fast，不再使用 name fallback 台词
  - reasoning setup evidence 由 `reasoning_topic.yaml` 生成 `reasoning_*` topic，并统一冻结到 workload / answer specs

---

## 2026-06-28

### 重新生成 schedule overrides 并严格审计 POI

---
本文档的索引：用户要求重新生成一批 schedule overrides，并审计是否还有类似“真实 POI 名被 LLM 改写”的问题
最终的成果：三轮生成与审计后覆盖 `schedule_answer_overrides.yaml`；补齐 `office` / `car_dealer` POI 注入和匹配车品牌的 car dealer 白名单，最终严格审计 0 错误、0 near miss
---

- 任务记录：`agent_log/updates/2026-06-28-1610-regenerate-schedule-overrides-poi-audit-changelog.md`
- 主要结果：
  - 第一批审计发现会议地点追加会议室后缀、车商字段未用真实 POI
  - 第二批审计剩余车商品牌/城市不匹配
  - 第三批在新增匹配车品牌 car dealer POI 白名单后通过严格审计
  - 覆盖 `data/benchmark/schedule_answer_overrides.yaml`
  - 近邻测试 78 passed，benchmark build test audit 通过

---

## 2026-06-26

### 移除 schedule render_hints 并强化 POI prompt

---
本文档的索引：用户要求删除 schedule overrides 里的 `render_hints`，并在 schedule answer prompt 里强调只能填写真实 POI 名
最终的成果：schedule override 数据、AnswerGenerator 输出、benchmark schema、compiler/scheduler 链路都不再携带 schedule `render_hints`；prompt 明确要求地点类 slot 使用 World POI Database 的 exact POI name
---

- 任务记录：`agent_log/updates/2026-06-26-1501-remove-schedule-render-hints-changelog.md`
- 主要结果：
  - `data/benchmark/schedule_answer_overrides.yaml` 删除 100 个 `render_hints`
  - `ScheduleOverrideAnswer` 移除 `render_hints` 字段
  - schedule prompt 禁止 invent / translate / abbreviate / decorate / append POI name
  - schedule override 结构校验、78 个近邻测试、benchmark build test audit 均通过

---

### 重新生成 schedule_answer_overrides

---
本文档的索引：用户要求重新生成 `data/benchmark/schedule_answer_overrides.yaml`
最终的成果：调用 `AnswerGenerator.generate_schedule_answers()` 为 10 个 benchmark profiles 重新生成全部 10 个 schedule topics，只覆盖 schedule overrides；schema、world POI 与 benchmark build 验证通过
---

- 任务记录：`agent_log/updates/2026-06-26-1451-regenerate-schedule-overrides-changelog.md`
- 主要结果：
  - 新 `schedule_answer_overrides.yaml` 来自实际 AnswerGenerator 生成，不再只是结构迁移
  - 未重生成 `profile_truth_pack.yaml`
  - 生成后清理了少量 `dental_clinic` 的 `Dental` 后缀，使其回到对应城市真实 world POI 医院名
  - schema integrity、78 个近邻测试、benchmark build smoke/test audit 均通过

---

### Schedule schema pool 与冻结 schedule truth 分层

---
本文档的索引：用户确认把 `schedule_answer_pool` 改成只保存 schedule 生成 schema 的 `schedule_pool.yaml`，每个 profile 的具体 schedule 答案由 generator 按明确 slot 生成
最终的成果：删除候选答案池 fallback，新增 `schedule_pool.yaml` schema，benchmark schedule truth 固定来自 `schedule_answer_overrides.yaml`；AnswerGenerator、scheduler、compiler、screenwriter、prompt、测试和 Canonical 文档已同步
---

- 任务记录：`agent_log/updates/2026-06-26-1442-schedule-schema-pool-changelog.md`
- 主要结果：
  - `data/schedule_pool.yaml` 只定义 `title`、`description`、`required_slots`
  - `schedule_answer_overrides.yaml` 改为显式 slot keys，例如 `flight_number`、`medical_facility`、`appointment_number`、`service_center`
  - benchmark profile build 缺 schedule override 时 fail-fast，不回落到 `schedule_pool.yaml` 或 `template_context`
  - `AnswerGenerator` prompt 和输出校验要求 exact required slots
  - targeted pytest、schema integrity、`scripts/benchmark_build.py` smoke/test audit 均通过

---

## 2026-06-25

### 大重构 C 波 2：workload_build 包提取

---
本文档的索引：执行大重构 C 波 2，把 build 阶段逻辑集中到新包 evaluation/workload_build/，并按阶段拆开 agents/
最终的成果：9 个 build 模块迁入 workload_build，20 个调用方切到新路径，shim 删除，agents/__init__ 移出 build agent，全量 336 测试通过
---

- 任务记录：`agent_log/updates/2026-06-25-1430-refactor-C-wave2-workload-build.md`
- 主要结果：
  - builder（原 workload_builder）/ scheduler / testcase_allocator / screenwriter / location_planner / profile_generator / answer_generator / time_planner / answer_compiler 迁入 `evaluation/workload_build/`
  - 4 子批次（建包+叶子 / 核心模块 / 切调用方 / 删 shim），每批 re-export shim 渐进迁移
  - `agents/__init__` 移出 screenwriter/profile_generator，`testchain/__init__` 移出 answer_compiler，`evaluation/__init__` scheduler loader 改新路径
  - 教训：`import *` 不导出下划线名，访问私有函数的测试须直接 repoint canonical 路径

### 大重构 C 波 1：world 整合 + allocator 红灯修复

---
本文档的索引：进入大重构 C，先修 allocator pre-existing failure，再把 map 后端从 core/ 迁到 world/
最终的成果：red 修复（数据驱动断言）+ sandbox_map/map_types/map_provider 迁入 world/，调用方全切换，shim 删除，全量 336 测试通过
---

- 任务记录：`agent_log/updates/2026-06-25-1330-refactor-C-wave1-world.md`
- 主要结果：
  - `test_benchmark_profile_allocates_only_answer_backed_preferences` 改为对 truth pack 再生成稳健的数据驱动断言
  - `sandbox_map` / `map_types` / `map_provider` 迁入 `miletalk/world/`，8 个调用方切到 `miletalk.world.*`
  - 用 re-export shim 渐进迁移，验证后删除，`pytest tests/` 336 passed

### core.models 旧别名清理

---
本文档的索引：用户确认在进入大重构前先单独清掉 `core.models` 的旧兼容别名（Topic/Schedule 系列），避免重构时再绕
最终的成果：把 3 个真实使用别名的文件迁移到 canonical 类型，删除 9 个别名定义；screenwriter 的 Union 注解简化为普通 list
---

- 任务记录：`agent_log/updates/2026-06-25-1230-core-models-alias-cleanup.md`
- 主要结果：
  - `scheduler.py` / `test_testcase_allocator.py`：`MemoryTopic` → `ScheduleTopic`
  - `screenwriter.py`：`Preference/Procedural Recall/Update/Verify` 别名 → `PreferenceTopic` / `ProceduralTopic`，`Union[...]` 注解简化为 `List[...]`，移除未用 `Union` import
  - 删除 `MemoryTopic` 等 7 个 Topic 别名与 `AvoidanceSchedule` / `PreferenceReasoningSchedule` 两个 Schedule 别名定义
  - 更新 `answer_store.py` 两处引用已删类型名的字段注释
  - `tests/evaluation/` 145 passed（仅遗留的 allocator pre-existing failure）

### 大重构前置：固化工作区 + 低风险 core 冗余清理

---
本文档的索引：用户准备开始 build-workload / runtime 分层大重构，要求先固化未提交改动拿到干净回滚点，再原地删除已自证冗余的低风险项
最终的成果：把 49 改动 + 31 新文件固化为 6 个逻辑 commit（不含 `.env`），随后删除 map_types 路况类型与 address_provider 单实现 ABC/未用方法；修正 codex 把 map_provider 误判为低风险的结论
---

- 任务记录：`agent_log/updates/2026-06-25-1200-low-risk-core-redundancy-cleanup.md`
- 主要结果：
  - 工作区固化为 6 个 commit：output_patches 清理、run_eval 拆分、truth 链收敛、AnswerGenerator+PersonaHub、benchmark/world 再生成、文档与日志同步
  - 删除 `TrafficRoadInfo` / `TrafficResult`（零引用）
  - 删除 `AddressProviderInterface` ABC、`Address.to_full_address` / `to_dict`、`search_poi_candidates`（零调用）
  - 核实 `map_provider` 被 11 处调用，判定为中风险，留待大重构处理
  - 标记两个独立待办：`.env` 仍被 git 跟踪含真实 key；allocator 测试因 truth pack 再生成而预期过时（pre-existing failure）

---

## 2026-06-24

### benchmark/frozen workload truth 链收敛

---
本文档的索引：用户要求把 benchmark/frozen workload truth 链收敛为 AnswerGenerator -> `profile_truth_pack.yaml`，AnswerCompiler -> `workload.answer_specs`，Runtime/Reviewer/UserSim -> 只读 `workload.answer_specs` 为主，并保留 AnswerStore live/debug 兼容
最终的成果：benchmark profile 模式下 Preference/Procedural/Reasoning 缺 truth 改为 fail-fast，runtime setup/trigger/reviewer 优先消费 compiled specs，文档与近邻测试同步
---

- 任务记录：`agent_log/updates/2026-06-24-1810-truth-chain-convergence-changelog.md`
- 主要结果：
  - `BenchmarkAnswerCompiler` 在 benchmark profile 模式下拒绝 topic fallback 生成 preference/procedural/update truth
  - reasoning 编译校验 `profile_truth_pack.yaml` 的 label 与 `reasoning_taxonomy.yaml` 的 evidence
  - user-sim setup hint、trigger confirmed memory、procedural context 与 reviewer ground truth 改为 compiled spec 优先
  - `AnswerStore` 保留无 compiled specs 时的 live/debug 兼容路径

### workload replay 入口去重

---
本文档的索引：用户要求去重 `scripts/benchmark_replay.py` 和 `scripts/eval_workload.py`，保留一个 canonical eval/replay 入口，另一个改成薄兼容 wrapper，并保持 benchmark manifest 行为
最终的成果：将 workload eval/replay 的公共 CLI glue 收敛到 `scripts/_shared.py`，`benchmark_replay.py` 保留兼容命令并传 `run_mode="benchmark-replay"`、`benchmark_profile_id`、`answer_bank_version`，CLI 契约测试通过
---

- 任务记录：`agent_log/updates/2026-06-24-1830-workload-replay-entry-dedup-changelog.md`
- 主要结果：
  - `scripts/eval_workload.py` 与 `scripts/benchmark_replay.py` 共享同一套 workload replay 解析和 pipeline 调用逻辑
  - benchmark replay 继续从 workload metadata 读取 `benchmark_profile_id` / `answer_bank_version`
  - 新增 CLI 测试覆盖 thin wrapper 和 manifest metadata 传递

### output_patches 旧兼容 API 清理

---
本文档的索引：用户要求清理 `miletalk/core/output_patches.py` 中未被引用的旧兼容 API，保留活跃 `fix_json_output` JSON 修复链
最终的成果：删除 `validate_and_fix_json` 与旧 alias/no-op lambda，收窄 `__all__`，新增 `tests/core/test_output_patches.py` 覆盖主链行为和旧 API 移除，最近测试与 import/compile smoke 通过
---

- 任务记录：`agent_log/updates/2026-06-24-1800-output-patches-api-cleanup-changelog.md`
- 主要结果：
  - `fix_json_output` 现有修复顺序保持不变：markdown wrapper → 混合文本 JSON 提取 → 字符串值引号规范化 → 缺逗号修复
  - 移除仓库内无外部引用的 `validate_and_fix_json`、`fix_quotes_in_json_values`、`fix_chinese_quotes_in_json`、`fix_invalid_escape_sequences`、`fix_unescaped_quotes_in_json`
  - 新增测试确认旧 API 不再导出，同时锁定 LLM 输出常见 JSON 修复路径

## 2026-06-12

### 英文化迁移：纯虚构英文世界全栈切换

---
本文档的索引：用户决定 ICLR 投稿采用英文单语 + 纯虚构命名防预训练污染，要求按 6 步顺序多 subagent 并行执行全栈迁移
最终的成果：14 个虚构英文城市上线（generator v2.0.0，跨城区名重复 0），prompts/zh 与语言路由删除，time_utils 重写为英文解析，静态数据池与 benchmark 数据全部英文再生，benchmark-build smoke 端到端 Auditor 通过且 workload 中文字符清零，pytest 319 passed
---

- 任务记录：`agent_log/updates/2026-06-12-1900-english-migration-changelog.md`
- 主要结果：
  - 新建 `data/world/lexicons/en_lexicon.yaml`（虚构词库），14 城世界数据按 slug 重新生成，`CityInfo.name_zh` → `name`、`CITY_REGISTRY` 以 slug 为 key
  - `miletalk/core/time_utils.py` 英文相对时间解析重写（周边界语义与中文版逐一对齐）
  - `data/*.yaml` 静态池与 `data/benchmark/` 全套英文重写，profiles p001–p010 LLM 重生成并冻结
  - 删除 `prompts/zh/`、`configs/language.py`、RAG CJK 分词；LLM-facing 字符串全仓英文化
  - 遗留：GeoNames/GNIS 虚构名碰撞校验、电话/坐标化石、`rich` 缺 pyproject 声明（详见任务记录）

## 2026-05-09

### 车辆状态单独集成

---
本文档的索引：用户要求把 WorldBox 中的车辆状态改动单独拆到主分支测试
最终的成果：新增 session 级 `VehicleState`，车控、座椅、音乐和媒体工具成功校验后写入状态，`get_system_status` 改为读取车辆状态，并补齐虚拟外卖 options API 兼容
---

- 任务记录：`agent_log/updates/2026-05-09-1528-vehicle-state-changelog.md`
- 主要结果：
  - 新增 `miletalk/core/vehicle_state.py`，由 `tools_runtime` 维护 session 级车辆状态
  - `car_control`、`control_seat`、`music_play`、`control_media` 写入状态，校验失败不改状态
  - `get_system_status` 不再由 LLM 生成车辆状态，而是读取 `VehicleState`
  - 每个 session 初始化时根据 schedule conditions 重置车辆状态

## 2026-05-08

### LLM Center 优先通道与配额熔断

---
本文档的索引：用户要求优先调用个人 LLM Center API，若该 API 限额则禁用到北京时间第二天
最终的成果：`miletalk/llm.py` 保持薄 factory，`miletalk/llm_center.py` 支持 `LLM_CENTER_API_KEY` 优先通道，配额错误后持久化禁用状态到次日 00:00，并自动回退到既有 `API_KEY` / `BASE_URL` 配置
---

- 任务记录：`agent_log/updates/2026-05-08-2100-llm-center-quota-fallback-changelog.md`
- 主要结果：
  - 新增 `miletalk/llm_center.py` 与 `QuotaAwareChatOpenAI`，保持 `ChatOpenAI` / `bind_tools` 调用方式兼容
  - 新增 LLM Center base URL、模型覆盖和手动禁用环境变量
  - 配额状态默认写入 `data/runtime/llm_center_quota_state.json`
  - 新增无网络单元测试覆盖配额识别、禁用时间和 fallback 行为

---

## 2026-05-07

### Reasoning truth replay 稳定化

---
本文档的索引：用户要求先审阅 `master` 上的大量未提交开发内容，再决定是否提交
最终的成果：审阅后修复 benchmark truth replay 的两个 blocker，并提交 `6386d56 Stabilize reasoning truth replay`
---

- 任务记录：`agent_log/updates/2026-05-07-1057-reasoning-truth-pack-review-commit.md`
- 主要结果：
  - 新增并接入 `data/benchmark/profile_truth_pack.yaml` 与 `data/benchmark/reasoning_taxonomy.yaml`
  - benchmark profile 模式下，allocator 只抽当前 profile 有 canonical truth 的 topic
  - memory update 只分配给有 `update_replacements` 的 topic
  - `BenchmarkAuditor` 开始拒绝空 canonical value / steps / update spec
  - `benchmark-build --benchmark-profile p008 --profile smoke --audit` 通过

### Agent 任务记录索引规则收束

---
本文档的索引：用户要求把 agent changelog / discovery 维护规则收到当前文档结构里，并把刚刚的更改也记录一层；随后补充本地提交规则
最终的成果：沿用 `docs/agent_updates/`、`docs/CHANGELOG.md` 与新增 `docs/DISCOVERYLOG.md`，明确每次任务先判定 `调研` 或 `实现`，完成独立功能并验证后可创建本地提交
---

- 任务记录：`agent_log/updates/2026-05-07-1118-agent-task-log-indexing-changelog.md`
- 主要结果：
  - `AGENTS.md` 只保留门禁级要求，不承载长模板
  - `docs/AGENT_WORKFLOW.md` 承载任务分类、记录模板与验证记录规则
  - `docs/README.md` 更新文档索引和 `Task Updates` 边界
  - `.cursor/skills/review-diff/SKILL.md` 收尾规则同步要求维护实现/调研索引
  - 本地提交规则调整为：独立功能完成并验证后可以 commit，push 仍需用户明确要求

---

## 2026-03-23

### 模型重设计 V2：Topic 纯域化 + TestChain 指针式测试链

---
本文档的索引：重构核心数据模型，分离域模型与测试/评估关注点
最终的成果：Topic 收敛为纯域模型，TestChain 成为评分维度指针链，workload 从 `test_cases` 切换到 `test_chains`
---

核心变化：

- Topic 从混合编译字段的多子类结构收敛为纯域模型
- 新增 `TestNode` / `TestChain`，每条链只对应一个评分维度
- `TopicType` 精简为纯内容枚举，移除 `_SETUP` / `_RECALL` / `_UPDATE` / `_VERIFY` 这类阶段后缀
- `ScheduleType` 只保留 `STANDARD` / `PRE` / `MEMORY` / `NAVIGATION`
- `Script` 移除 `test_bindings`、`case_metadata` 等编译期字段
- `WorkloadBundle` 从 `test_cases` 切换到 `test_chains`

配套清理：

- 移除 `live-eval` / `resume` / `replay` 子命令
- 删除 `checkpoint.py`、`pipeline_controller.py`、`rewind.py`、`memory_tracker.py`
- `miletalk.config` 迁移到 `miletalk.configs`
- `resgistry.py` 更正为 `registry.py`

新增文件：

- `miletalk/core/testchain_types.py`
- `miletalk/evaluation/benchmark/compilation_spec.py`

### 配置 shim 迁移与 registry 拼写修复

---
本文档的索引：清理模型重设计后的配置兼容层和 registry 拼写残留
最终的成果：清除 `miletalk.config` shim 残余引用，统一 `registry.py` 拼写，并同步相关文档和仓库级 skill
---

---

## 2026-02

详细月度总结见：

- `docs/archive/changelog/CHANGELOG_2026_02.md`

本月关键里程碑：

- 引入答案预存评估系统
- 增加程序性记忆、回避、偏好推理等新能力
- 新增 RAG、Letta 等 assistant 适配
- 完善测试指南与协议接入文档

---

## 2026-01

本月关键里程碑：

- 完成评估框架与被评测助手的分层拆分
- 接入 SuperMate / Generic API 等协议适配层
- 引入真实地址生成、导航记录、时间注入等能力
- 建立初版 reviewer、Skill 系统与统一配置入口
