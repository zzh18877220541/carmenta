# Directory Refactor Phase 1

## 接收到的任务

用户确认目标目录心智模型后要求“开始重构”。

## 最终实现的结果

完成第一批低风险目录边界迁移：

- 把 avoidance/reasoning payload resolver 从 `workload_build.screenwriter` 私有 helper 迁到 `miletalk/evaluation/testchain/payloads.py`。
- runtime / reviewer / resolver 改为从 `testchain.payloads` 导入，消除这几处对 build-time screenwriter 内部函数的依赖。
- 新增 `miletalk/evaluation/workload_build/validators.py` 承载 scenario validator，`agents/scenario_validator.py` 只保留兼容 facade。
- scheduler 和耗时 probe 改到 workload build validator 新入口。
- active docs 中的 screenwriter/time/map 旧路径同步到当前 `workload_build/` 与 `world/` 路径。

## 承接关系

- 承接调研：`agent_log/discovery/2026-06-30-1028-miletalk-directory-mental-model-audit.md`
- 承接目标树：`agent_log/discovery/2026-06-30-1035-miletalk-target-directory-model.md`
- 相关前序实现：`agent_log/updates/2026-06-30-1013-workload-build-nonblocking-cleanup-changelog.md`

本记录补充的是目录重构的第一批实际代码迁移，前序记录主要聚焦 workload build 语义和 builder 拆分。

## 前续实现工作

前序已把 `screenwriter.py`、`location_planner.py`、`time_planner.py`、`navigation_fill.py` 等 build-time 模块收敛到 `miletalk/evaluation/workload_build/`。本次继续清掉 runtime/testchain/reviewer 对 build-time screenwriter 私有 helper 的回引，并把 scenario validator 从 agents 心智移回 workload build。

## 借鉴的调研成果

采用 `miletalk target directory model` 中的阶段性迁移顺序：

1. 先修 active docs 旧路径。
2. 迁移 `_resolve_*_payload` 到 testchain/cases 所属边界。
3. 把 scenario validator 归入 workload build。

`world_knowledge`、`registry -> data_catalog`、`pipeline -> runtime` 大迁移本次未做。

## 修改计划

1. 调整近邻测试导入，锁定新 payload resolver 入口。
2. 新增 `testchain/payloads.py` 并更新 runtime/reviewer/resolver 调用方。
3. 新增 `workload_build/validators.py` 并更新 scheduler / probe 调用方。
4. 修 active docs 旧路径。
5. 跑编译和近邻 pytest。

## 修改的具体内容

- `miletalk/evaluation/testchain/payloads.py`
  - 新增 `_resolve_avoidance_payload()` 和 `_resolve_reasoning_payload()`。
- `miletalk/evaluation/workload_build/screenwriter.py`
  - 从 `testchain.payloads` 导入 resolver，保留旧 import 兼容能力。
- `miletalk/evaluation/pipeline/session_runner.py`
  - live/debug answer store 兼容路径改用 `testchain.payloads`。
- `miletalk/evaluation/testchain/resolver.py`
  - avoidance ground truth fallback 改用 `testchain.payloads`。
- `miletalk/evaluation/agents/reviewer.py`
  - avoidance reviewer fallback 改用 `testchain.payloads`。
- `miletalk/evaluation/workload_build/validators.py`
  - 新增 workload build 专属 scenario validator。
- `miletalk/evaluation/agents/scenario_validator.py`
  - 改为兼容 facade。
- `miletalk/evaluation/agents/__init__.py`
  - 不再把 scenario validator 作为 evaluation agents 主出口。
- `scripts/_probe_workload_timing.py`
  - probe 新 workload build validator 入口。
- `docs/AGENT_WORKFLOW.md`、`docs/ARCHITECTURE.md`、`docs/CONFIGURATION_GUIDE.md`、`docs/PATCHES.md`
  - 清理 active docs 旧路径。
- `tests/evaluation/test_compiled_workload.py`、`tests/README.md`
  - payload resolver 测试改到新 testchain 入口。

## 验证方式

- Python 编译：
  - `python -m py_compile miletalk/evaluation/testchain/payloads.py miletalk/evaluation/testchain/__init__.py miletalk/evaluation/workload_build/validators.py miletalk/evaluation/workload_build/screenwriter.py miletalk/evaluation/workload_build/scheduler.py miletalk/evaluation/pipeline/session_runner.py miletalk/evaluation/testchain/resolver.py miletalk/evaluation/agents/reviewer.py miletalk/evaluation/agents/scenario_validator.py`
- 近邻 pytest：
  - `PYTHONPATH=. pytest tests/evaluation/test_compiled_workload.py tests/evaluation/test_scoring.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_scheduler_weekday_template.py -q`
- 路径搜索：
  - `rg -n "evaluation/agents/screenwriter|core/map_provider|core/sandbox_map|core/map_types|time_scheduler.py|workload_build\\.screenwriter import _resolve|evaluation\\.agents\\.scenario_validator" docs miletalk tests scripts -S`
- Diff 格式：
  - `git diff --check -- <本次触达文件>`

## 验证或测试结果

- `py_compile` 通过。
- 近邻 pytest 通过：`102 passed in 0.72s`。
- active docs / runtime import 搜索无旧路径残留；只剩 `docs/archive/` 的历史审计提及。
- `git diff --check` 通过。

## review-diff 结论

本次新增文件都很短：`payloads.py` 39 行、`validators.py` 20 行、compat facade 5 行。

审查中发现 `testchain/__init__.py` 不应 re-export 下划线 helper，已移除，调用方统一走 `miletalk.evaluation.testchain.payloads`。

长文件 `session_runner.py`、`scheduler.py`、`reviewer.py`、`resolver.py`、`screenwriter.py` 已超过 600 行，但本次只改 import/边界，不扩大其职责。拆分这些长文件属于后续独立重构。

## 剩余风险或未完成项

- `world_knowledge` 仍在 `evaluation/agents/`，且 `core.tools_runtime` 仍懒加载它；下一批应抽到 `environment/`。
- 根级 `miletalk/registry.py` 仍依赖 `evaluation.benchmark.compilation_spec`；下一批应先迁 `TopicCompilationSpec` / `TopicChainBlueprint` 到数据资产层。
- `evaluation/pipeline/` 尚未改名为 `evaluation/runtime/`；建议先做 import alias/facade，再迁调用方。
- 本次未跑 CLI smoke build；近邻 pytest 已覆盖 payload resolver、scheduler validator、pipeline/reviewer/scoring 关键路径。

## 下一位接手人建议顺序

1. 先读 `agent_log/discovery/2026-06-30-1035-miletalk-target-directory-model.md` 和本记录。
2. 先跑 `PYTHONPATH=. pytest tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py -q`，确认当前边界迁移仍绿。
3. 下一步优先处理 `world_knowledge -> environment`，因为它能消除 `core -> evaluation` 反向依赖。
4. 不要盲信工作区整体 diff；`.env`、大量 workload build 前序改动、未跟踪 `草稿.md` 都不是本次目录重构的产物。
