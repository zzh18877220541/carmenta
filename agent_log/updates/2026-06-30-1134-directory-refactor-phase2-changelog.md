# Directory Refactor Phase 2

## 接收到的任务

用户在确认目标目录心智模型后要求“重构到所有都完成为止”。

## 最终实现的结果

完成目录心智模型的第二批落地：

- `miletalk/data_catalog/` 承载静态 YAML/JSON registry、profile answers、answer bank、auditor 和静态 world 生成/schema。
- `miletalk/environment/` 承载外部世界 fixture、地图 runtime、车辆/导航状态和所有可执行工具运行环境。
- `miletalk/evaluation/runtime/` 承载冻结 workload replay 的真实实现。
- `miletalk/evaluation/cases/` 承载 case models、answer specs、resolver、payloads 和 topic lifecycle 的真实实现。
- `miletalk/evaluation/review/` 承载 reviewer 与正式 scoring 的真实实现。
- 旧目录 `evaluation/benchmark`、`evaluation/pipeline`、`evaluation/testchain`、`evaluation/agents/reviewer.py`、`evaluation/scoring.py`、`world`、`registry`、`core/tools*`、`core/*_state` 保留兼容 facade，并通过 `sys.modules` alias 保证旧路径 monkeypatch 与新路径引用共享同一模块对象。

## 承接关系

- 前序实现记录：`agent_log/updates/2026-06-30-1100-directory-refactor-phase1-changelog.md`
- 前序调研：`agent_log/discovery/2026-06-30-1035-miletalk-target-directory-model.md`

本记录补充的是 phase 1 未做的实现所有权翻转：phase 1 先迁 payload resolver 和 validator；本次把 runtime / cases / review / environment tools / data catalog 的真实实现全部落到目标目录，并把旧目录降级为兼容层。

## 前续实现工作

前序 workload build 任务已经修好 schedule setup、procedural implicit、navigation recall、coverage gap、stage location/address、avoidance chain 和 build console 拆分。phase 1 已经把 `_resolve_*_payload` 从 build-time screenwriter 私有 helper 移出，并把 scenario validator 放入 `workload_build/validators.py`。

## 借鉴的调研成果

采用 `miletalk target directory model` 中确认的目录语义：

- 静态数据构建归 `data_catalog`
- 工具运行环境归 `environment`
- 冻结 workload replay 归 `evaluation/runtime`
- 可评分 case 归 `evaluation/cases`
- reviewer/scoring 归 `evaluation/review`

## 修改计划

1. 补齐 `cases.topic_lifecycle` 兼容 alias，修复前序测试失败点。
2. 把 runtime、cases、review 的真实实现从旧目录翻到新目录。
3. 把 tool catalog/context/navigation/vehicle/communication 与车辆/导航状态从 `core` 翻到 `environment`。
4. 清理生产代码旧路径导入，保留旧路径 facade。
5. 同步 canonical 文档、AGENTS 和 supplemental 指南中的目录与 CLI 入口事实。
6. 跑近邻、CLI、smoke build 和全量 pytest。

## 修改的具体内容

- `miletalk/evaluation/runtime/`
  - 真实承载 `orchestrator.py`、`session_runner.py`、`answer_capture.py`、`navigation_runtime.py`、`helpers.py`。
  - `miletalk/evaluation/pipeline/` 改为兼容 facade。
- `miletalk/evaluation/cases/`
  - 真实承载 `models.py`、`answer_specs.py`、`resolver.py`、`registry.py`、`payloads.py`、`topic_lifecycle.py`。
  - `miletalk/evaluation/testchain/` 改为兼容 facade。
- `miletalk/evaluation/review/`
  - 真实承载 `reviewer.py`、`scoring.py`。
  - `miletalk/evaluation/agents/reviewer.py`、`miletalk/evaluation/scoring.py` 改为兼容 facade。
- `miletalk/environment/`
  - 真实承载 `tools/catalog.py`、`tools/context.py`、`tools/navigation.py`、`tools/vehicle.py`、`tools/communication.py`。
  - 真实承载 `state/navigation_state.py`、`state/vehicle_state.py`。
  - `miletalk/core/tools*.py`、`miletalk/core/navigation_state.py`、`miletalk/core/vehicle_state.py` 改为兼容 facade。
- `miletalk/data_catalog/`
  - 承载静态 registry、answer bank、auditor、profile answers 和 world 生成/schema。
  - `miletalk/evaluation/benchmark/` 与 `miletalk/world/` 保留兼容 facade。
- 文档同步：
  - `AGENTS.md`
  - `docs/ARCHITECTURE.md`
  - `docs/AGENT_WORKFLOW.md`
  - `docs/CONFIGURATION_GUIDE.md`
  - `docs/TESTING_GUIDE.md`
  - `docs/guides/MileTalk.md`
  - `docs/guides/BENCHMARK_WEEKDAY_TEMPLATE.md`
  - `tests/README.md`

## 验证方式

- 编译检查：
  - `python -m py_compile ...` 覆盖 runtime/cases/review/environment/core facade 关键模块。
- 同模块对象 smoke：
  - 新旧 runtime / cases / review / environment tools / state 路径均验证为同一模块对象。
- 近邻 pytest：
  - `PYTHONPATH=. pytest tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_static_data_contracts.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_scoring.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_scheduler_weekday_template.py tests/core/test_sandbox_map.py -q`
  - `PYTHONPATH=. pytest tests/core/test_vehicle_state.py tests/core/test_shared_tools_validation.py tests/core/test_sandbox_map.py -q`
  - `PYTHONPATH=. pytest tests/cli/test_run_eval_cli.py -q`
- CLI / build smoke：
  - `PYTHONPATH=. python scripts/benchmark_audit.py --workload output/workloads/2026-06-30-10-15-14/workload.json`
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
- 全量测试：
  - `PYTHONPATH=. pytest -q`
- Diff 格式：
  - `git diff --check`

## 验证或测试结果

- 近邻主集合通过：`186 passed`
- 工具/状态近邻集合通过：`52 passed`
- CLI 契约测试通过：`16 passed`
- benchmark audit smoke 通过：`passed: ✅`, `total specs: 79`
- benchmark build smoke 通过并生成 `output/workloads/2026-06-30-11-33-47/workload.json`；`smoke` profile 的 coverage gaps 为已记录的快速反馈档预期现象，命令退出码为 0。
- 全量 pytest 通过：`394 passed`
- `git diff --check` 通过。

## review-diff 结论

- 未发现阻塞性 correctness 问题。
- 旧目录和旧 `core.tools*`/state 模块现在都是 pass-through facade。这是兼容需求，不删除；文档已明确新代码应从 canonical 目录导入。
- 真实实现中仍有若干长文件超过 600 行：`runtime/session_runner.py`、`runtime/orchestrator.py`、`cases/resolver.py`、`review/reviewer.py`、`review/scoring.py`、`environment/tools/navigation.py`、`environment/map/sandbox_client.py`、`data_catalog/world/generator.py`。本次只改变所有权边界，没有继续做函数级拆分；拆长文件应作为后续独立重构。

## 剩余风险或未完成项

- 大量旧测试仍从兼容路径导入，用来保护旧 API。生产代码已切到 canonical 路径；测试迁移可后续分批做。
- `.env`、`草稿.md`、前序 workload build 改动和前序 agent_log 未跟本次目录翻转绑定，不应被后续 agent 盲目回滚。
- 本次 smoke build 新生成了 `output/workloads/2026-06-30-11-33-47/`，仅用于验证，不是需要手动整理的 source 文件。

## 下一位接手人建议顺序

1. 先读本记录和 `agent_log/updates/2026-06-30-1100-directory-refactor-phase1-changelog.md`。
2. 先跑 `PYTHONPATH=. pytest -q`，再根据任务跑具体 CLI smoke。
3. 新代码从 `data_catalog`、`environment`、`evaluation/runtime`、`evaluation/cases`、`evaluation/review` 导入；旧路径只用于兼容。
4. 如果继续重构，优先处理长文件拆分，而不是再移动目录。
