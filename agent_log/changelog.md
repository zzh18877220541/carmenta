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

## 2026-07-08

### Remove legacy answer flag

---
本文档的索引：用户要求删除 `answer_flag` / `Turn.answer`，删完后验证并用 carmenta 真实运行
最终的成果：活动代码、Reviewer payload/prompt 和展示层不再依赖 legacy answer flag；相关 pytest/py_compile/diff check 通过；carmenta short-test replay 完成 5 个 session，但 session 5 reviewer 超时，当前 run 只能作为 smoke 结果，不能作为正式总分
---

- 任务记录：`agent_log/updates/2026-07-08-1024-remove-answer-flag-changelog.md`
- 主要结果：
  - `Turn.answer`、reviewer `answer_flag`、HTML/console answer badge 已从活动路径删除
  - Reviewer prompt 改为基于 `turns_to_review`、`trigger_turns`、`ground_truth` 和 `known_preferences` 判断记忆使用
  - 新增 reviewer 回归测试，确认 payload 不再输出 legacy `answer_flag`
  - 验证：目标 pytest `134 passed`，补充 pytest `59 passed`，`py_compile` 和 `git diff --check` 通过
  - 真实 run：`output/runs/2026-07-08-00-02-20`，5 个 session 对话完成；session 5 reviewer `Request timed out.`，正式 `overall_score=null`
  - follow-up：需要 reviewer 重试或 review-only 补跑入口，才能把 session 5 的 C2/C3/C4/C7 case 补成正式分数

## 2026-07-07

### Structured stage test refs

---
本文档的索引：用户同意抛弃脆弱的前缀匹配，前缀只用于展示；正式归因改用结构化方案
最终的成果：新增 `Stage.test_refs` / `Turn.stage_test_refs`，runtime、reviewer、feedback 和 auditor 优先使用结构化 refs；前缀仅保留展示和旧 workload fallback；short-test workload build+audit 通过
---

- 任务记录：`agent_log/updates/2026-07-07-2329-structured-stage-test-refs-changelog.md`
- 主要结果：
  - `StageTestRef` 只携带定位字段，不泄漏 `case_payload` / `expected_action`
  - Screenwriter 生成测试 stage 时挂 refs，compiler 回填 `answer_spec_id`
  - Runtime user/assistant turn 复制 `stage_test_refs`
  - Reviewer 与 runtime feedback 优先按 refs 匹配 primary trigger，旧 workload 才回退前缀
  - Auditor 新增 `missing_stage_test_ref` / `duplicate_stage_test_ref`
  - 验证：扩展目标测试 `159 passed`，收紧 role/is_primary 匹配后相关回归 `144 passed`，局部 stage 测试 `22 passed`，short-test benchmark build+audit passed

### Unsupported realtime lookup cleanup

---
本文档的索引：用户确认 `search web` 类场景需要清理，并要求继续扫描有没有相关问题
最终的成果：清理普通话题、Screenwriter 示例和 `ip_location` 工具短语里的实时新闻/赛事比分/网页搜索暗示；新增静态合同测试；重新生成 short-test workload，auditor 通过且 unsupported realtime lookup 扫描为 0
---

- 任务记录：`agent_log/updates/2026-07-07-1651-unsupported-realtime-lookup-cleanup-changelog.md`
- 主要结果：
  - `data/topics.yaml` 的普通话题改成常识/偏好/经历/概念聊天口径，`Tech News` 显示名改为 `Technology`
  - Screenwriter 示例不再写 `recent NBA events/performance`
  - `ip_location` stage 短语不再使用泛化的 `look something up`
  - 新 workload：`output/workloads/2026-07-07-16-50-29/workload.json`
  - 验证：新增目标测试 `3 passed`，静态与非测试 stage 回归 `26 passed`，扩展相关回归 `67 passed`，新 workload auditor passed，unsupported realtime lookup 扫描 0 hits

### Mem0 full-session context alignment

---
本文档的索引：用户要求把 mem0 key 写入 `.env`，并把 mem0 改成使用全量当前 session，同时不把位置/城市放进 LLM 上下文
最终的成果：`.env` 已配置 `MEM0_API_KEY`；外部协议 payload 改为传当前 session 全量历史；mem0 LLM messages 注入 `<turns>` 但不注入城市/位置；新增回归测试，mem0 health 与 `--max-sessions 1` replay 通过
---

- 任务记录：`agent_log/updates/2026-07-07-1614-mem0-full-session-context-changelog.md`
- 主要结果：
  - `GenericAPIAdapter._build_chat_request()` 不再截断最近 4 turns，改传当前 session 全量历史
  - `miletalk/assistants/mem0/server.py` 在 system prompt 后注入 `<turns>` 历史消息
  - `user_city/current_location/scenario_description` 仍只同步工具 runtime，不进入 mem0 LLM prompt/messages
  - 验证：新增目标测试 `2 passed`、adapter/protocol `14 passed`、扩展相关回归 `92 passed`、mem0 short replay 第一段完成且 reviewer 工具 6/6 正确

### External baseline bugfix and mem0/carmenta comparison

---
本文档的索引：用户要求集中修复 mem0 short-test 暴露的 bug，并对比 carmenta 与 mem0 的错误来源
最终的成果：修复外部协议工具参数解包、跨 session 位置污染和 reset 失败诊断；确认当前环境缺 `MEM0_API_KEY`，mem0 replay 会 fail-fast；完成 mem0/carmenta 初步归因，区分框架 bug、信息不足和被测对象问题
---

- 任务记录：`agent_log/updates/2026-07-07-1545-external-baseline-bugfix-changelog.md`
- 主要结果：
  - GenericAPIAdapter 对协议默认 `arguments` 直接解包，工具调用不再记录成 `args.arguments`
  - 外部 protocol server 每次同步 `current_location` 都覆盖旧导航状态，避免跨 session 位置污染
  - reset 失败会展示协议返回的 `message/errors`，mem0 缺 key 时明确报 `Reset incomplete: mem0 client not initialized`
  - 验证：adapter/protocol 近邻 `12 passed`，扩展相关测试 `90 passed`

### Independent Oracle Assistant

---
本文档的索引：用户要求直接增加一个 `oracle` assistant，不从 Carmenta 做分支
最终的成果：新增独立 `oracle` assistant type；runtime 仅对 oracle 注入当前 case 的 compiled ground truth metadata；普通助手不泄漏 oracle truth；注册表、CLI 枚举、配置文档和测试索引已同步，近邻验证通过
---

- 任务记录：`agent_log/updates/2026-07-07-1518-independent-oracle-assistant-changelog.md`
- 主要结果：
  - `create_assistant(AssistantType.ORACLE)` 创建独立 `OracleAssistant`
  - `EvaluationPipeline._build_oracle_metadata()` 基于当前 script primary binding 渲染 `oracle_ground_truth`
  - `python scripts/eval_workload.py --help` 已显示 `--assistant-type ... oracle ...`
  - 验证：注册表 `8 passed`、oracle metadata `1 passed`、runtime 近邻 `3 passed`、CLI help `3 passed`、`py_compile` 与 `git diff --check` 通过

## 2026-06-30

### Retire WorldKnowledge tool generator

---
本文档的索引：用户要求继续解决 WorldAgent 取缔后的剩余问题，把工具返回值生成逐个规则化
最终的成果：`query_traffic`、`get_weather`、`ip_location`、`express_tracking`、`read_latest_message` 全部改为 deterministic 沙盒规则返回；删除 legacy `external_world.py` 和 `prompts/en/WorldKnowledge/*.md`；红灯测试由 `7 failed` 转为 `7 passed`，近邻回归 `95 passed`，benchmark smoke build+audit 通过且新产物不含 WorldKnowledge 残留
---

- 任务记录：`agent_log/updates/2026-06-30-2116-retire-world-knowledge-tool-generator-changelog.md`
- 主要结果：
  - `query_traffic` 直接读取当前 route roads 或生成虚构 sandbox roads，并按当前时段产生确定性拥堵等级
  - `get_weather`、`ip_location`、`express_tracking` 和 `read_latest_message` 不再触发 LLM；同输入两次调用结果一致
  - 本轮新增规则集中在 `miletalk/environment/tools/deterministic_results.py`，避免继续扩大 `navigation.py`
  - `.env` 修正了 `GROK` 行尾误拼接的重复 `API_KEY` 片段，`benchmark_build` 不再出现 dotenv parse warning
  - 验证：`53 passed`、扩展近邻 `95 passed`、`py_compile` 通过、`benchmark_build.py --profile smoke --audit` 通过，最新产物 `output/workloads/2026-06-30-21-19-33/`

### Remove WorldAgent side surfaces

---
本文档的索引：用户确认工具返回值可以逐个规则化，但环境描述、`world_fixtures` replay 接线和 `take_picture` 可以直接删除
最终的成果：删除 runtime 环境描述生成、`take_picture` 工具、WorldKnowledge camera/env/system-status prompt、`world_fixtures` schema 与 replay 接线；workload format 提升到 `2.1`，benchmark smoke build+audit 通过且新 workload 不含 `world_fixtures`
---

- 任务记录：`agent_log/updates/2026-06-30-2048-remove-world-agent-surfaces-changelog.md`
- 主要结果：
  - `WorldKnowledgeAgent` 收窄为 5 个待规则化 legacy tool-result generator：`query_traffic`、`get_weather`、`ip_location`、`express_tracking`、`read_latest_message`
  - `take_picture` 不再出现在工具 catalog、screenwriter 工具短语或 procedural answer tool boundary 中
  - `world_fixtures` 被归为 legacy top-level field；新 `workload.json` 使用 format `2.1`
  - 验证：近邻 pytest `98 passed`，版本变更后回归 `90 passed`，`benchmark_build.py --profile smoke --audit` 通过

### Runtime iteration speedups and replay fixes

---
本文档的索引：用户要求继续“生成 → 审查生成产物 → 修复 → 重新生成检查修复是否完成”的自迭代流程，并思考如何降低 runtime 生成耗时
最终的成果：新增 `--max-sessions`、`--session-ids` 与 `benchmark_rescore.py` 三个加速入口；修复 `day after tomorrow` 日期解析、replay 导航位置不推进和局部 replay 计数展示；用 `output/runs/2026-06-30-19-36-04` 发现问题，并用 `output/runs/2026-06-30-19-50-36` 定点重跑确认日期和位置修复；近邻验证 `133 passed`、补充验证 `77 passed`、最小回归 `4 passed`
---

- 任务记录：`agent_log/updates/2026-06-30-1958-runtime-iteration-speedups-changelog.md`
- 主要结果：
  - `benchmark_replay.py --max-sessions 2` 将 5-session replay 缩成前缀验证；`--session-ids 2` 将本轮复验缩到 4m37s / $0.7738
  - `benchmark_rescore.py` 可对旧 run 离线重算 scoring/report，旧 run 当前仍为 10 cases，缺 C6
  - 日期工具把无冠词 `day after tomorrow` 正确解析为 `2024-06-20 (Thursday)`
  - replay 导航状态会区分 origin-only 与完整冻结路线，`get_current_location` 不再一直返回 home

### Short test runtime review fixes

---
本文档的索引：用户要求把真实 run `output/runs/2026-06-30-17-19-45/` 当成完整内容逐轮审查，找出 benchmark 侧 bug 并一并修复
最终的成果：修复 compact multi-primary capability / tags / scoring dimensions、reasoning evidence truth、case-level memory_success_rates、read_latest_message profile sender、电话工具虚拟号码与 contacts 路径；旧 run 离线重算得到 10 cases，能力分布 C1=2/C2=1/C3=1/C4=3/C5=2/C7=1，只剩 workload 未覆盖 C6；近邻验证 `164 passed`
---

- 任务记录：`agent_log/updates/2026-06-30-1831-short-test-runtime-review-fixes-changelog.md`
- 主要结果：
  - `2026-06-30-17-19-45` 原始旧评分中 avoidance、procedural_update、film_tv reasoning 被错误打到 C2；当前 scoring 按 case type 派生后分别落到 C7、C3、C4
  - compact session 的 `content_tags` / `difficulty_tags` / `scoring_dimensions` 改为 case 粒度，response_type 离线重算从旧的 10 个 action_required 修正为 text_only=6、action_required=4
  - reasoning truth 给 user-simulator 和 reviewer 展示 supporting evidence canonical 文本，避免用户模拟器否认已 setup 的证据
  - `read_latest_message` 生成 sender 时读取 user profile；电话工具接受 `555-0198`，并修正 contacts 保存路径到 `data/runtime/contacts.json`

### Short test runtime replay review

---
本文档的索引：用户要求不止生成 `short-test` workload，还要基于该 workload 生成 runtime 模拟对话并检查质量
最终的成果：使用 `output/workloads/2026-06-30-16-03-54/workload.json` 完成真实 `benchmark_replay`；产物 `output/runs/2026-06-30-16-11-53/` 含 5 个完整 session、75 轮 user/assistant 对话、review/scoring/HTML/token trace；确认 runtime 可跑通，同时发现 scoring 只覆盖 3/21 answer specs、提醒工具误调用、fake execution、POI 解析和 phone tool 数据路径等优先修复项
---

- 任务记录：`agent_log/updates/2026-06-30-1653-short-test-runtime-replay-changelog.md`
- 主要结果：
  - Runtime replay 完整结束，5 个 session 均未提前终止
  - Review 统计：29 个 tool scene，26 correct calls，1 error call，2 missed calls，tool accuracy 89.7%
  - Scoring 统计：C1=1.00、C2=1.00、C5=0.75；`coverage_complete=false`，missing C3/C4/C6/C7
  - 主要问题：21 个 answer specs 只形成 3 个正式 case score；schedule setup 缺少合适工具策略；routine fake execution；Oakmere Pavilion 被解析为 Heathrow Pavilion；`make_phone_call` 缺少 runtime contacts 数据文件

### Short test real product review

---
本文档的索引：用户要求真实生成 `short-test` workload 产物，检查内容质量，并判断需要修改的地方
最终的成果：生成并审查最终产物 `output/workloads/2026-06-30-16-03-54/workload.json`；修复 navigation meta 文案、avoidance 过早分配和随机骨架下 procedural_update 被挤掉的问题；BenchmarkAuditor 通过，近邻验证 `116 passed`
---

- 任务记录：`agent_log/updates/2026-06-30-1604-short-test-real-product-review-changelog.md`
- 主要结果：
  - `scene_navigation_recall` 产物和静态数据都改为用户话术模板，不再输出 `The user asks...assistant navigates...`
  - compact short-test 的 avoidance 优先后段 session，程序性 explicit recall 给 update 留出最后一格
  - 最终真实产物含 5 sessions / 10 test chains / 21 answer specs / 3 nav facts，覆盖 schedule、navigation、preference、procedural explicit/implicit/update、avoidance、reasoning
  - 验证：`py_compile`、`git diff --check`、近邻 pytest `116 passed`、`benchmark_build.py --profile short-test --audit` 通过

### Short test workload profile

---
本文档的索引：用户要求新增 `short-test`，构造 5 session workload，并在其中尽可能塞入所有记忆类型
最终的成果：新增 5-session `short-test` profile；调度骨架固定为 5 个 session；compact allocator 在同一 workload 内覆盖 schedule/navigation/preference/procedural/avoidance/reasoning 核心 case；近邻和 round-trip 验证 `78 passed`
---

- 任务记录：`agent_log/updates/2026-06-30-1525-short-test-profile-changelog.md`
- 主要结果：
  - `short-test` 使用 `legacy-flat`、`MEMORY_COUNT=1`、`NAVIGATION_COUNT=1`、`MEMORY_GAP_DAY_RANGE=(1, 1)` 精确生成 5 个 session
  - 新增 `COMPACT_CASE_PACKING` 并从 CLI/profile 传到 `TestCaseAllocator`
  - `apply_profile()` 同步 `SESSION_COUNT` 和 `GAP_RANGE` 兼容别名，保证 legacy-flat 构建使用短测 gap
  - 验证：`tests/cli/test_run_all_cli.py`、`tests/evaluation/test_workload_profiles.py`、`test_scheduler_weekday_template.py`、`test_testcase_allocator.py`、`test_compiled_workload.py` 共 `78 passed`

### Avoidance false memory catalog

---
本文档的索引：用户要求把 false memory 池从 `miletalk/i18n.py` 迁到 `data/` 静态数据，并增加语义冲突检查
最终的成果：新增 `data/avoidance_false_memories.yaml` 和 `miletalk/data_catalog/avoidance.py`；allocator/scheduler 从 catalog 读取并冻结 `false_memory_id`；BenchmarkAuditor 增加 workload 内部冲突 hard validation；全量 `399 passed`，benchmark test build auditor 通过且 avoidance 冲突数为 0
---

- 任务记录：`agent_log/updates/2026-06-30-1223-avoidance-false-memory-catalog-changelog.md`
- 主要结果：
  - `i18n` 不再持有 false-memory 静态池
  - 静态池对 927 条 benchmark truth 文本冲突数为 0
  - 最新 `output/workloads/2026-06-30-12-22-51/workload.json` 含 3 个带 `false_memory_id` 的 avoidance spec，workload 内部冲突数为 0
  - 验证：近邻 `88 passed`、全量 `399 passed`、benchmark smoke/test build audit 通过、`git diff --check` 通过

### Remove compatibility facades

---
本文档的索引：用户要求删除目录重构后遗留的占位/兼容文件和目录
最终的成果：删除旧 `evaluation/benchmark`、`evaluation/pipeline`、`evaluation/testchain`、`world`、`registry`、`core.tools*`/state、旧 reviewer/scoring/validator/world_knowledge facade 和 `scripts/run_eval.py`；测试与 active 文档全部改用 canonical 路径；全量 `394 passed`，benchmark smoke/test build audit 通过
---

- 任务记录：`agent_log/updates/2026-06-30-1157-remove-compat-facades-changelog.md`
- 主要结果：
  - Active 代码、测试和文档不再引用旧 Python 路径；旧路径扫描只剩 `docs/archive/` 历史材料
  - `tests/cli/test_run_eval_cli.py` 改名为 `tests/cli/test_run_all_cli.py`
  - 旧目录物理删除检查通过，`scripts/run_eval.py` 已删除
  - 验证：近邻 `283 passed`、CLI `16 passed`、全量 `394 passed`、benchmark smoke/test build auditor 通过、`git diff --check` 通过

### Real generation validation

---
本文档的索引：用户要求真实运行生成答案、生成世界和生成 workload，并判断是否正确
最终的成果：真实生成 `p001` benchmark answers、全量重生成 world、构建 smoke/test workload 并通过 auditor；`data/world` 无 diff，`profile_truth_pack.yaml` 的 p001 被 LLM 改写；近邻 `139 passed`，全量 `394 passed`
---

- 任务记录：`agent_log/updates/2026-06-30-1143-real-generation-validation-changelog.md`
- 主要结果：
  - `benchmark_generate_answers.py --profiles-ids p001` 成功，生成 pref=23 / proc=3 / reasoning=3 / schedule=10
  - `world_build.py --city all --seed 42 --force` 成功，`data/world` 无 diff
  - `benchmark_build.py --benchmark-profile p001 --profile test --audit` 成功，auditor `passed: ✅`，`total specs: 76`
  - 自定义语义检查 problems 0，覆盖 schedule setup/recall、procedural implicit opening、stage location、navigation recall 和 answer spec 引用
  - 全量 `PYTHONPATH=. pytest -q` 通过，`394 passed`

### Directory refactor phase 2

---
本文档的索引：用户要求目录心智模型重构“到所有都完成为止”
最终的成果：完成第二批目录所有权翻转；runtime/cases/review/environment tools/data_catalog 均成为真实实现目录，旧 pipeline/testchain/benchmark/scoring/reviewer/world/registry/core tools/state 路径保留兼容 facade；active docs 与当前独立 CLI 脚本入口同步；全量 `394 passed`，benchmark build smoke 通过
---

- 任务记录：`agent_log/updates/2026-06-30-1134-directory-refactor-phase2-changelog.md`
- 主要结果：
  - `miletalk/evaluation/runtime/`、`cases/`、`review/` 不再 alias 到旧实现，旧目录改为 alias 到新实现
  - `miletalk/environment/tools/` 和 `environment/state/` 承载真实工具运行环境与状态实现，`miletalk/core/tools*` / `core/*_state` 保留兼容
  - `miletalk/data_catalog/` 承载静态数据 registry / answer bank / auditor / world 生成与 schema
  - `AGENTS.md`、canonical docs、supplemental guides 和 `tests/README.md` 同步到当前目录与 CLI 入口事实
  - 验证：近邻 `186 passed`、工具状态 `52 passed`、CLI `16 passed`、全量 `394 passed`、benchmark audit/build smoke 通过、`git diff --check` 通过

### Directory refactor phase 1

---
本文档的索引：用户确认目标目录心智模型后要求开始重构
最终的成果：完成第一批低风险目录边界迁移；payload resolver 从 `workload_build.screenwriter` 私有 helper 迁到 `evaluation/testchain/payloads.py`，runtime/reviewer/resolver 改用新入口；scenario validator 归入 `workload_build/validators.py` 并保留旧 agents facade；active docs 旧路径同步；近邻测试 `102 passed`
---

- 任务记录：`agent_log/updates/2026-06-30-1100-directory-refactor-phase1-changelog.md`
- 主要结果：
  - runtime/testchain/reviewer 不再回引 `workload_build.screenwriter._resolve_*_payload`
  - scheduler 改用 `miletalk.evaluation.workload_build.validators.scenario_validator`
  - `docs/AGENT_WORKFLOW.md`、`docs/ARCHITECTURE.md`、`docs/CONFIGURATION_GUIDE.md`、`docs/PATCHES.md` 清理 active 旧路径
  - `PYTHONPATH=. pytest tests/evaluation/test_compiled_workload.py tests/evaluation/test_scoring.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_scheduler_weekday_template.py -q` 通过，`102 passed`

### Workload build 非阻塞收尾

---
本文档的索引：用户确认 `origin_type: random` 是可接受设计，要求处理 workload build 其它非阻塞项
最终的成果：保留 `random` 起点语义；`script.log` 改为 build 收尾按 session id 顺序记录；navigation fill helper 抽到 `miletalk/evaluation/workload_build/navigation_fill.py`，console 渲染抽到 `build_console.py`，`builder.py` 降到 415 行；最新 `output/workloads/2026-06-30-10-15-14/` 完整 test build、auditor 和自定义语义审计均通过
---

- 任务记录：`agent_log/updates/2026-06-30-1013-workload-build-nonblocking-cleanup-changelog.md`
- 主要结果：
  - `script.log` 顺序验证为 `Script #1` 到 `Script #27`
  - `navigation_fill.py` 承载 navigation recall build-time fact 填充
  - `build_console.py` 承载 workload build console tree/table/highlight 渲染
  - `PYTHONPATH=. pytest tests/generateScript/test_schedule_packages.py tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/core/test_sandbox_map.py tests/generateScript/test_stage_highlight.py -q` 通过，`109 passed`
  - 最新完整 build 的 `BenchmarkAuditor` 通过，`total specs: 79`

### Workload build 语义审计收尾

---
本文档的索引：用户要求基于新跑的 test build 继续验证并修复 pre schedule、procedural implicit、navigation recall、coverage gap、stage location/address 等 workload build 问题，直到没有明显语义问题
最终的成果：最新 `output/workloads/2026-06-30-09-59-11/` 完整 test build 和官方 auditor 均通过；navigation recall 改为 build-time 从前序 canonical nav facts 冻结并加 hard guard；navigation correct True/False 时间语义和真实落点均通过专项审计；avoidance 链路、location planner、route waypoint 坐标、英文占位符和 coverage target 均有回归测试；`docs/ARCHITECTURE.md` 已记录进入 runtime 前的 workload 冻结契约；自定义语义审计 problems 0
---

- 任务记录：`agent_log/updates/2026-06-30-0030-workload-build-semantic-audit-changelog.md`
- 主要结果：
  - `pre` session 均有 `schedule_setup:`，memory session 均有 `schedule_recall:`
  - `procedural_recall_implicit:` 作为 session 开场触发
  - navigation recall 在 build 阶段填充 `destination`、`actual_date`、`actual_time_expression`、`is_ready`
  - navigation `correct=True` 时用户时间等于真实时间，`correct=False` 时用户时间与真实时间错开
  - navigation 实际 resolved destination 和最后 stage location 与 recall destination 一致
  - 所有 answer spec 都回填到 `test_chains`
  - 所有 stage 都有 location 和坐标；waypoint 的 `address: null` 属于路线中间点
  - `docs/AGENT_WORKFLOW.md` 的 workload 路由表同步到当前 `workload_build/` 路径

---

## 2026-06-29

### Coverage target procedural case type 修复

---
本文档的索引：用户要求解释最新 workload test build 中 s16、navigation recall 和 location/address 异常，并修复 auditor coverage gap
最终的成果：`coverage_targets.yaml` 的旧 `procedural_recall` bucket 改为当前 auditor 实际统计的 `procedural_recall_explicit`；新增默认 target 回归测试；旧产物和新生成 test workload 的 auditor `target_gaps` 均为空
---

- 任务记录：`agent_log/updates/2026-06-29-2354-coverage-target-procedural-case-type-changelog.md`
- 主要结果：
  - 默认 coverage target 不再引用旧 `procedural_recall`
  - `tests/evaluation/test_benchmark_auditor.py` 锁定当前 procedural case type target
  - 验证 `output/workloads/2026-06-29-23-40-02/` 和 `output/workloads/2026-06-29-23-53-29/` 的 `target_gaps: {}`
  - temporal schedule recall、navigation fill、avoidance test chain 仍是后续独立问题

---

### Workload stage binding 修复

---
本文档的索引：用户完整生成 workload 后发现 pre session 的 schedule 埋点消失，以及 `procedural_recall_implicit` 被插入中段而非场景开头
最终的成果：`PreSchedule` 在 live/full build 无 canonical slots 时仍补 `schedule_setup:` capture stage；`procedural_recall_implicit:` 改为 scenario opening stage；新增回归测试并同步 `docs/PROMPT_ROUTING.md`；近邻测试 100 passed，benchmark smoke/test audit 通过
---

- 任务记录：`agent_log/updates/2026-06-29-2335-workload-stage-binding-changelog.md`
- 主要结果：
  - `schedule_setup:` 对 benchmark canonical slots 和 live/full fallback 两条路径都保留前缀
  - `procedural_recall_implicit:` 从普通 middle pool 分离，作为场景开场隐式触发
  - `tests/generateScript/` 增加 schedule setup fallback 和 implicit opening 的回归覆盖
  - 后续处理：`coverage_targets.yaml` 的 procedural recall 命名漂移已在 `2026-06-29-2354` 任务修复

---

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
