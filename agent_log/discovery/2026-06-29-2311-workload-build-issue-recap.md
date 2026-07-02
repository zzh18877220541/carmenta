# workload build 前序问题复盘

## 接收到的调研任务

用户说明已经完成 `data/` 静态数据清理，下一步准备处理 build workload 部分；要求阅读项目，回看之前调研和实现在 workload build 这块发现过哪些问题，哪些还没解决。

## 任务目的

把 2026-06-23 到 2026-06-29 之间围绕 workload build 的调研、实现记录和当前代码状态对齐，给出可接手的剩余问题清单，避免下一步重复调研或从已解决问题重新开始。

## 最终给到的结果

当前 build workload 主链路已经从 LLM-heavy 迁到快速规则化路径：`benchmark_build.py --profile smoke/test --audit` 均通过，近邻 116 个测试通过，固定 profile build 为 0 token。主要未解决项集中在运行时仍依赖 stage prefix、preference/procedural setup 尚未完全做到 stage 文本投影 canonical、auditor coverage target 与 case type 命名不一致、CLI 文档仍指向旧 `run_eval.py`、以及 Stage 3 并发中仍有全局 binding store 写入线程安全风险。

## 调研范围

- 调研记录：
  - `agent_log/discovery/2026-06-23-1236-build-workload-bottleneck-analysis.md`
  - `agent_log/discovery/2026-06-23-1245-benchmark-planner-and-concurrency-risk-assessment.md`
  - `agent_log/discovery/2026-06-23-1600-scenario-validator-rule-based-proposal.md`
  - `agent_log/discovery/2026-06-23-1808-screenwriter-stage-prefix-alternatives.md`
  - `agent_log/discovery/2026-06-24-1137-stage-slot-binding-plan-b.md`
  - `agent_log/discovery/2026-06-24-1530-build-workload-pure-rule-truth-and-release.md`
  - `agent_log/discovery/2026-06-24-1658-core-and-frozen-workload-redundancy.md`
  - `agent_log/discovery/2026-06-24-1721-eval-workload-runtime-organization.md`
  - `agent_log/discovery/2026-06-25-1530-build-pure-rule-screenwriter-design.md`
  - `agent_log/discovery/2026-06-26-1404-answer-generator-write-targets.md`
  - `agent_log/discovery/2026-06-26-1408-schedule-pool-vs-schedules-json.md`
- 实现记录：
  - `agent_log/updates/2026-06-24-1810-truth-chain-convergence-changelog.md`
  - `agent_log/updates/2026-06-24-1830-workload-replay-entry-dedup-changelog.md`
  - `agent_log/updates/2026-06-25-1430-refactor-C-wave2-workload-build.md`
  - `agent_log/updates/2026-06-26-1442-schedule-schema-pool-changelog.md`
  - `agent_log/updates/2026-06-26-1451-regenerate-schedule-overrides-changelog.md`
  - `agent_log/updates/2026-06-26-1501-remove-schedule-render-hints-changelog.md`
  - `agent_log/updates/2026-06-28-1610-regenerate-schedule-overrides-poi-audit-changelog.md`
  - `agent_log/updates/2026-06-29-2056-preference-topic-mvp-cleanup-changelog.md`
  - `agent_log/updates/2026-06-29-2127-static-data-mvp-field-lock-changelog.md`
  - `agent_log/updates/2026-06-29-2142-scenario-pre-memory-id-hydration-changelog.md`
  - `agent_log/updates/2026-06-29-2202-benchmark-static-data-audit-changelog.md`
  - `agent_log/updates/2026-06-29-2257-profile-truth-pack-unified-per-profile-answers-changelog.md`
  - `agent_log/updates/2026-06-29-2306-schedule-answer-terminology-migration-changelog.md`
- 当前代码：
  - `scripts/_shared.py`
  - `scripts/build_workload.py`
  - `scripts/benchmark_build.py`
  - `miletalk/evaluation/workload_build/builder.py`
  - `miletalk/evaluation/workload_build/scheduler.py`
  - `miletalk/evaluation/workload_build/screenwriter.py`
  - `miletalk/evaluation/workload_build/time_planner.py`
  - `miletalk/evaluation/workload_build/answer_compiler.py`
  - `miletalk/evaluation/agents/scenario_validator.py`
  - `miletalk/evaluation/benchmark/answer_bank.py`
  - `miletalk/evaluation/benchmark/auditor.py`
  - `miletalk/evaluation/pipeline/session_runner.py`
  - `miletalk/evaluation/testchain/resolver.py`
  - `miletalk/core/models.py`
- 近邻测试和文档：
  - `tests/README.md`
  - `tests/evaluation/test_static_data_contracts.py`
  - `tests/evaluation/test_benchmark_answer_bank.py`
  - `tests/evaluation/test_compiled_workload.py`
  - `tests/evaluation/test_scheduler_weekday_template.py`
  - `tests/generateScript/test_test_stage_render.py`
  - `tests/generateScript/test_schedule_three_times.py`
  - `docs/ARCHITECTURE.md`
  - `docs/CONFIGURATION_GUIDE.md`
  - `docs/TESTING_GUIDE.md`

## 关键信息与依据

### 1. 性能和 LLM 依赖主问题已基本解决

早期调研发现 `build_workload.py --profile test` 慢的主因是 Stage 3 串行、screenwriter LLM、嵌套 time_scheduler LLM、scenario_validator LLM，以及 `schedule_layout` 被硬编码到 `legacy-flat`。

当前状态：
- `scripts/_shared.py` 的 `build_workload_three_stage()` 会传 `schedule_layout=schedule_layout or cfg.SCHEDULE_LAYOUT`。
- `scripts/benchmark_build.py` 默认 `--schedule-layout weekday-template`。
- `miletalk/evaluation/workload_build/screenwriter.py` 的 `ScreenwriterAgent` 已标注为纯规则，不再连接 LLM。
- `miletalk/evaluation/workload_build/time_planner.py` 使用 `BenchmarkTimePlanner` 纯规则计算。
- `miletalk/evaluation/agents/scenario_validator.py` 委托 `benchmark/scenario_rules.py`，已是纯规则。
- `miletalk/evaluation/workload_build/builder.py` 已用 `ThreadPoolExecutor` 并发处理 Stage 3。

验证：
- `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_scheduler_weekday_template.py tests/generateScript/test_test_stage_render.py tests/generateScript/test_schedule_packages.py tests/generateScript/test_schedule_three_times.py -q`：116 passed。
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`：通过，5 scripts / 11 specs，耗时约 0.8s，0 token。
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`：通过，27 scripts / 72 specs，0 token。

### 2. truth source 收敛大部分已完成

早期调研发现 `profile_truth_pack`、per-type answers、schedule pool fallback、AnswerStore live truth 之间有多源问题。

当前状态：
- `data/benchmark/` canonical YAML 已收敛为 `coverage_targets.yaml`、`profiles.yaml`、`profile_truth_pack.yaml`、`reasoning_answers.yaml`。
- `profile_truth_pack.yaml` 统一承载 per-profile `preferences` / `procedurals` / `reasoning` / `schedules`。
- `reasoning_answers.yaml` 保留为全局 reasoning taxonomy。
- `BenchmarkAnswerBank` 只从 `profile_truth_pack.yaml` 读 per-profile truth。
- `answer_compiler.py` 在 benchmark profile 模式下缺 preference/procedural/reasoning/schedule truth 会 fail-fast。
- schedule pool 已降级为 catalog/schema，不提供 truth fallback。

剩余边界：
- `answer_compiler.py` 仍保留非 benchmark/live debug 的 topic fallback 分支和说明，这是兼容路径，不影响 benchmark build 主路径。
- `AnswerStore` 仍存在 live/debug 兼容路径，benchmark replay 主路径已优先 compiled specs。

### 3. schedule 三时间和具体 POI 问题已解决

调研曾发现 setup 与 recall 的时间是两次随机 jitter，且 screenwriter 在 compiler 选定医院名前运行，导致时间/地点对不上。

当前状态：
- `scheduler.py` 在 weekday-template pre/memory 配对时一次写入 `appointment_time` 和 `schedule_canonical_slots`。
- `time_planner.py` 明确 appointment time 语义为“告知=发生”，recall start time 提前到 appointment 之前。
- `screenwriter.py` 的 `render_schedule_setup_stage()` 会把 canonical slots 投影进 `schedule_setup:` stage。
- schedule answers 已并入 `profile_truth_pack.yaml`，地点类 slot 经过 POI 严格审计。

验证：
- `tests/generateScript/test_schedule_three_times.py` 覆盖 setup/recall event_time 一致、canonical_slots 一致、recall 上车提前、recall end 不晚于 appointment。
- `tests/generateScript/test_schedule_setup_render.py` 覆盖 schedule setup 中的 canonical location/slots 渲染。

### 4. screenwriter 前缀 contract mismatch 的 build 侧已解决，runtime metadata 迁移未做

早期问题是 LLM 漏前缀，导致 answer capture、trigger、reviewer 都错。当前 screenwriter 不再让 LLM 生成测试 stage，`render_test_stage_description()` 规则写入前缀，漏前缀的 build 侧风险已消失。

未完成：
- `Stage` 模型没有 `stage_id` / `stage_kind` / `capture_bucket` / `is_trigger_stage` / `answer_spec_id` 等结构化字段。
- `session_runner.py`、`resolver.py`、`reviewer.py` 仍以 `startswith(prefix)` 作为运行时控制信号。
- `_capture_user_answer()` 的 live/debug 捕获分支仍有旧错配：preference setup 看 `PREFERENCE_RECALL_PREFIX`，procedural setup 看 `PROCEDURAL_RECALL_EXPLICIT_PREFIX` / legacy procedural prefix，而新 build 写出 `preference_setup:` / `procedural_setup:`。workload replay 路径已绕开 AnswerStore 捕获，但 live/debug 路径仍不稳。
- `_inject_setup_spec_hint()` 的 docstring 写了 `procedural_setup:`，实际判断中没有 `PROCEDURAL_SETUP_PREFIX`，这会影响 procedural setup 的 canonical hint 注入。

这说明“前缀由规则生成”已解决 build 失败，但“运行时控制平面从 prefix 迁到 metadata”还没完成。

### 5. preference/procedural setup 尚未完全做到“stage 文本投影 canonical”

纯规则化设计稿要求 setup/update 事实焊在话里，stage description 应从 canonical 逐字渲染。当前实现分两类：

- schedule setup：已从 `schedule_canonical_slots` 规则渲染进 stage 文本。
- preference/procedural setup/update：`screenwriter.py` 目前使用 topic blueprint 的通用 `user_line`，具体 canonical 仍由 replay runtime 的 `_inject_setup_spec_hint()` 注入到 `confirmed_memories`，再让 user-sim 说出真值。

这个实现可以保证 replay 用户有机会获得 compiled spec，但它没有让 `workload.json` 的 stage 文本本身成为 canonical 投影。若下一步目标是“build workload 产物自解释、剧本=canonical 投影”，这里仍需补。

### 6. Stage 3 并发已落地，但全局 binding store 写入仍建议收口

2026-06-23 并发评估建议把结果回主线程聚合，或者给全局 binding store 加锁。当前 `builder.py` 的 `_process_session()` 在线程内执行：

- `allocator.build_test_bindings_for_session(session_id)`
- `set_schedule_test_bindings(script.schedule.id, bindings)`
- `compiler.compile_for_script(...)`
- `get_schedule_test_bindings_for_schedule(script.schedule)`

主线程再按 session 顺序 `sync_answer_spec_ids_for_session()` 和聚合结果。不同 session 的 key 通常隔离，实测 smoke/test 通过；但全局 dict 写入与读取仍发生在 worker 内。若后续继续强化 determinism，建议把 binding 注册/compile/sync 收回主线程，或在 resolver 的 binding store 上加锁。

### 7. coverage targets 与当前 case type 命名有一处不一致

`data/benchmark/coverage_targets.yaml` 仍要求 `case_type_targets.procedural_recall: 1`。当前 bundle 的 test chain case types 为：

- `procedural_recall_explicit`
- `procedural_recall_implicit`

`BenchmarkAuditor._spec_to_case_type()` 也返回 `procedural_recall_explicit`。因此 `--profile test --audit` 生成的 auditor coverage 里有：

```text
case_type:procedural_recall required=1 actual=0
```

但 auditor 的 `passed` 只看 hard validation errors，coverage gaps 不会使 audit failure。当前这不是 build 阻塞，但 coverage target 口径需要更新，否则正式审计报告会持续出现误导性 gap。

### 8. CLI 文档仍指向旧 `run_eval.py`

代码事实：
- `scripts/run_eval.py` 当前是 stub，启动后提示改用 `run_all.py` 或独立脚本并 `sys.exit(1)`。
- 当前可用 build 入口是 `scripts/benchmark_build.py`，或 `scripts/run_all.py benchmark ...`。

文档残留：
- `docs/ARCHITECTURE.md`
- `docs/CONFIGURATION_GUIDE.md`
- `docs/TESTING_GUIDE.md`

这些文档仍多处写 `python scripts/run_eval.py build-workload` / `benchmark-build` / `benchmark-replay`。多次实现记录已标注这个问题，但尚未收口。

### 9. `build_workload.py --benchmark-profile` 仍是重叠入口

调研已指出 `scripts/build_workload.py` 和 `scripts/benchmark_build.py` 对 benchmark build 有重叠。当前 `build_workload.py` 仍支持 `--benchmark-profile`，但缺少 `--schedule-layout` 和 `--audit`，实际 frozen benchmark 应优先使用 `benchmark_build.py`。

这不是当前 build 主路径 blocker，但容易让人用错入口。

## 结论

### 已解决或基本解决

1. `schedule_layout` 硬编码 legacy-flat，导致 weekday-template 和 benchmark_time_planner 被旁路。
2. build workload 的 LLM-heavy 性能瓶颈，包括 screenwriter LLM、time_scheduler LLM、scenario_validator LLM。
3. Stage 3 完全串行导致 test profile 30+ sessions 构建很慢。
4. schedule setup/recall 时间与 canonical slots 双随机、地点名缺失。
5. schedule answer 从 pool fallback 到随机候选，已改为 truth pack per-profile schedules。
6. preference/procedural/schedule 分散 answer 文件与 truth pack 双源。
7. reasoning taxonomy 与 evidence topic 混在 preference topic 的旧结构。
8. workload build 代码位置已迁到 `miletalk/evaluation/workload_build/`。

### 仍没解决或建议下一步处理

1. **Stage metadata 迁移**：运行时仍依赖 prefix 字符串，没有结构化 `stage_kind/capture_bucket/test_id/answer_spec_id`。
2. **live/debug 捕获 prefix 错配**：`_capture_user_answer()` 和 `_inject_setup_spec_hint()` 对 setup 前缀的判断仍有旧错配，尤其 procedural setup。
3. **preference/procedural stage 文本未投影 canonical**：当前用通用 `user_line` + replay hint 注入，未达到“workload script 自身就是 canonical 投影”。
4. **coverage target 命名漂移**：`procedural_recall` target 与当前 `procedural_recall_explicit/implicit` case type 不一致。
5. **Stage 3 binding store 线程安全**：worker 内读写全局 binding registry，建议收口或加锁。
6. **CLI 文档漂移**：active docs 仍大量引用已拆分的 `scripts/run_eval.py`。
7. **重叠入口**：`build_workload.py --benchmark-profile` 仍存在，和 `benchmark_build.py` 的职责边界不清。

## 可借鉴点

- 下一步若要继续 build workload，建议先处理“运行时 prefix 依赖”和“setup canonical 投影”这两个正确性问题，再处理入口和文档。
- 如果只想先拿稳定 benchmark build，优先修 coverage target 口径和 Stage 3 binding store；这两项范围小、验证快。
- 若要推进大重构 C 的后续波次，runtime metadata 迁移最好和波 3 runtime 包拆分一起做。

## review-diff 结论

- 收尾审查范围：`agent_log/discovery.md` 的新增索引项，以及本调研正文。
- 结果：文档层级和索引位置符合 `docs/README.md` / `docs/AGENT_WORKFLOW.md` 对调研记录的要求；未发现需要修复的格式、重复记录、代码耦合或运行行为问题。
- `git diff --check` 已通过；当前两个任务相关文档分别为 224 行和 219 行，均未触发文件过长风险。
- 本地 `.env` 修改和未跟踪 `草稿.md` 不属于本任务，未处理。

## 风险或不确定项

- 本次没有改代码，只做读取、对照和验证。
- `benchmark_build.py --profile smoke/test --audit` 都通过，但正式 production profile 未跑。
- auditor 当前把 coverage gaps 作为报告项，不作为 failure；如果论文/发布流程要强 gate，需要单独调整 auditor 语义。
- 当前工作区 `git status` 只剩 `.env` 修改和 `草稿.md` 未跟踪；本次生成的 `output/workloads/2026-06-29-23-10-48/` 与 `output/workloads/2026-06-29-23-10-57/` 只是验证产物，不应当作正式 benchmark 数据。
