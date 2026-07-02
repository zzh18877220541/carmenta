# Remove Compatibility Facades

## 接收到的任务

用户要求“该删的文件和目录就删了吧，别搞占位了”。

## 最终实现的结果

删除目录重构后遗留的旧兼容 facade 和退役占位脚本；测试、代码和 active 文档已迁到 canonical 路径。

## 承接关系

- 前序实现记录：`agent_log/updates/2026-06-30-1134-directory-refactor-phase2-changelog.md`
- 前序验证记录：`agent_log/updates/2026-06-30-1143-real-generation-validation-changelog.md`

本记录补充 phase 2 留下的兼容层清理：前序任务把真实实现迁到新目录，本次删除旧目录与旧模块入口。

## 前续实现工作

Phase 2 已完成真实实现目录迁移：

- `miletalk/data_catalog/`
- `miletalk/environment/`
- `miletalk/evaluation/runtime/`
- `miletalk/evaluation/cases/`
- `miletalk/evaluation/review/`

真实生成验证已经证明 answers、world 和 workload build 链路可运行。

## 借鉴的调研成果

沿用 `agent_log/discovery/2026-06-30-1035-miletalk-target-directory-model.md` 的目录心智模型：静态数据归 `data_catalog`，工具运行环境归 `environment`，runtime replay 归 `evaluation/runtime`，case topology 归 `evaluation/cases`，review/scoring 归 `evaluation/review`。

## 修改计划

1. 把旧路径 import 与 monkeypatch target 全部迁到 canonical 路径。
2. 删除旧 facade 文件和目录。
3. 删除 `scripts/run_eval.py` 占位提示脚本，并把 CLI 测试文件改名为 `test_run_all_cli.py`。
4. 同步 active 文档和测试索引。
5. 跑全量 pytest、benchmark build smoke/test 和旧路径扫描。

## 修改的具体内容

- 删除旧 facade 目录：
  - `miletalk/evaluation/benchmark/`
  - `miletalk/evaluation/pipeline/`
  - `miletalk/evaluation/testchain/`
  - `miletalk/world/`
- 删除旧单文件 facade：
  - `miletalk/registry.py`
  - `miletalk/evaluation/scoring.py`
  - `miletalk/evaluation/agents/reviewer.py`
  - `miletalk/evaluation/agents/scenario_validator.py`
  - `miletalk/evaluation/agents/world_knowledge.py`
  - `miletalk/core/tools*.py`
  - `miletalk/core/navigation_state.py`
  - `miletalk/core/vehicle_state.py`
- 删除退役占位脚本：
  - `scripts/run_eval.py`
- 迁移测试和代码引用：
  - `evaluation.testchain` → `evaluation.cases`
  - `evaluation.pipeline` → `evaluation.runtime`
  - `evaluation.benchmark` → `data_catalog`
  - `evaluation.scoring` → `evaluation.review.scoring`
  - `evaluation.agents.reviewer` → `evaluation.review.reviewer`
  - `miletalk.registry` → `miletalk.data_catalog.registry`
  - `miletalk.world` → `miletalk.data_catalog.world` / `miletalk.environment.map`
  - `miletalk.core.tools*` 与 core state → `miletalk.environment.tools` / `miletalk.environment.state`
- `miletalk/evaluation/agents/__init__.py` 只保留真实的 `director` / `user` 导出。
- `tests/cli/test_run_eval_cli.py` 改名为 `tests/cli/test_run_all_cli.py`。
- Active 文档更新到“旧 facade 已删除”的状态。

## 验证方式

- 近邻套件：
  - `PYTHONPATH=. pytest tests/core/test_shared_tools_validation.py tests/core/test_vehicle_state.py tests/core/test_sandbox_map.py tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_scoring.py tests/evaluation/test_static_data_contracts.py tests/evaluation/test_scheduler_weekday_template.py tests/evaluation/test_testcase_allocator.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/generateScript/test_schedule_packages.py tests/cli/test_run_all_cli.py tests/presentation/test_reporting.py tests/world/test_generator.py -q`
- CLI rename 后专项：
  - `PYTHONPATH=. pytest tests/cli/test_run_all_cli.py -q`
- 全量：
  - `PYTHONPATH=. pytest -q`
- Workload build:
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`
- 静态检查：
  - `git diff --check`
  - 旧路径 `rg` 扫描
  - 旧目录存在性检查

## 验证或测试结果

- 近邻套件通过：`283 passed`
- CLI 专项通过：`16 passed`
- 全量 pytest 通过：`394 passed`
- benchmark smoke build 通过，输出 `output/workloads/2026-06-30-11-55-37/workload.json`，auditor `passed: ✅`
- benchmark test build 通过，输出 `output/workloads/2026-06-30-11-55-44/workload.json`，auditor `passed: ✅`，`total specs: 75`
- `git diff --check` 通过
- 旧路径扫描只剩 `docs/archive/` 历史材料
- 旧目录和占位脚本物理删除检查通过

## review-diff 结论

- 未发现阻塞性 correctness 问题。
- 旧兼容 facade 已删除，active 代码和测试均从 canonical 路径导入。
- `miletalk/evaluation/agents/` 目录保留是因为其中仍有真实 `director` / `user`，不属于占位目录。
- `docs/archive/` 中仍保留旧路径文字，这是历史快照，不作为当前 source of truth。

## 剩余风险或未完成项

- 本次删除的是 Python 兼容入口，外部未迁移脚本如果仍引用旧路径会直接失败；这是用户要求的预期行为。
- 工作区仍包含前序任务的 `.env`、`草稿.md`、真实生成的 `profile_truth_pack.yaml` 和大量 phase 1/2 改动，本次没有回滚或整理它们。

## 下一位接手人建议顺序

1. 先读本记录、`agent_log/updates/2026-06-30-1134-directory-refactor-phase2-changelog.md` 和 `docs/ARCHITECTURE.md`。
2. 首先运行 `PYTHONPATH=. pytest -q`，确认全量仍绿。
3. 如果继续进 runtime，直接从 `miletalk/evaluation/runtime/`、`miletalk/evaluation/cases/`、`miletalk/evaluation/review/` 读代码，不要查旧目录。
4. 旧路径扫描只应命中 `docs/archive/`；如果 active 代码或测试又出现旧路径，应直接迁走，不要重建 facade。
