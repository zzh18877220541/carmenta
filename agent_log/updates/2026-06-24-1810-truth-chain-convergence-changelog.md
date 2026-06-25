# Truth Chain Convergence

## 承接关系

- 前序 handoff：
  - [`2026-05-07-1057-reasoning-truth-pack-review-commit.md`](./2026-05-07-1057-reasoning-truth-pack-review-commit.md)
  - [`2026-03-27-2129-reasoning-replay-fallback-cleanup.md`](./2026-03-27-2129-reasoning-replay-fallback-cleanup.md)
  - [`2026-03-25-1803-benchmark-answer-truth-handoff.md`](./2026-03-25-1803-benchmark-answer-truth-handoff.md)
- 本记录补充的是：在现有 truth pack / replay fallback 基础上，把 benchmark profile build 与 frozen workload replay 的 truth 读取优先级继续收紧到 `profile_truth_pack.yaml -> workload.answer_specs -> replay consumers`。

## 任务摘要

用户要求作为 worker 完成中等风险 truth 链收敛任务：

- benchmark profile build 下，Preference / Procedural / Reasoning truth 必须来自 `profile_truth_pack.yaml` / `reasoning_taxonomy.yaml`，再由 `AnswerCompiler` 写入 `workload.answer_specs`
- 缺 truth 时 fail-fast 或 audit failure，不能静默 fallback 到 topic `candidate_values` / `benchmark_steps`
- replay/runtime 下 user-sim 和 reviewer 优先读取 `workload.answer_specs`
- `AnswerStore` 保留 live/debug 兼容，不作为 benchmark replay 主 truth

## 修改文件

- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/testchain/answer_specs.py`
- `miletalk/evaluation/benchmark/answer_bank.py`
- `miletalk/evaluation/pipeline/session_runner.py`
- `miletalk/evaluation/agents/reviewer.py`
- `tests/evaluation/test_compiled_workload.py`
- `tests/generateScript/test_memory_update_pipeline.py`
- `tests/generateScript/test_memory_update_reviewer.py`
- `docs/ARCHITECTURE.md`
- `docs/EVALUATION_SYSTEM.md`

## 关键变更

- 新增 `BenchmarkTruthMissingError`，benchmark profile 模式下缺 Preference / Procedural / update truth 时直接 fail-fast。
- Reasoning 编译在 profile 模式下反查 `profile_truth_pack` 中的 domain label，并校验 taxonomy label / evidence；payload label 漂移或 taxonomy evidence 缺失都会失败。
- Reasoning evidence setup 在 profile 模式下从 taxonomy evidence 取 canonical value，不再信任 payload 的临时值作为最终来源。
- `SessionRunnerMixin` 在 procedural context、trigger confirmed memory、setup hint 注入中优先使用 compiled specs；setup hint 现在能从 supporting setup binding 的 `answer_spec_id` 找到对应 spec。
- `ReviewerAgent` 的 ground truth 解析改为 compiled specs 优先，`known_preferences` 在 compiled specs 存在时不再从 `AnswerStore` 注入旧运行态偏好。
- Canonical 文档同步说明：benchmark / frozen workload replay 的主 truth 是 `WorkloadBundle.answer_specs`，`AnswerStore` 是 live/debug 兼容路径。

## 验证

已运行：

```bash
PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py -k 'BenchmarkAnswerCompiler or LiveModeAnswerStoreCompat or WorkloadExportContents or WorkloadReplayUsageOfFrozenData or PlannerDrivenAvoidanceReasoning'
PYTHONPATH=. pytest -q tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_workload_bundle.py
python -m py_compile miletalk/evaluation/testchain/answer_compiler.py miletalk/evaluation/testchain/answer_specs.py miletalk/evaluation/benchmark/answer_bank.py miletalk/evaluation/pipeline/session_runner.py miletalk/evaluation/agents/reviewer.py
git diff --check -- miletalk/evaluation/testchain/answer_compiler.py miletalk/evaluation/testchain/answer_specs.py miletalk/evaluation/benchmark/answer_bank.py miletalk/evaluation/pipeline/session_runner.py miletalk/evaluation/agents/reviewer.py tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py docs/ARCHITECTURE.md docs/EVALUATION_SYSTEM.md
```

结果：

- `30 passed, 1 deselected`
- `65 passed`
- `py_compile` 通过
- `git diff --check` 通过

额外说明：

- 曾运行更宽的 `tests/evaluation/test_compiled_workload.py`，其中 `TestBenchmarkAuditPersistence.test_benchmark_audit_writes_summary_back_into_workload` 因当前工作区已有的 `scripts/run_eval.py` 拆分改动在 import 时触发 `SystemExit(1)`。该脚本入口属于本任务要求避开的 worker A/B 范围，本轮未修改。

## review-diff 结论

- 已检查当前 diff 的 correctness、layering、重复逻辑和文档同步。
- 发现并修复两个收尾问题：
  - replay setup hint 原先只找 primary spec，supporting setup spec 可能无法注入；已按 setup binding `answer_spec_id` 补齐。
  - reviewer replay 下 `known_preferences` 仍可能从 `AnswerStore` 注入旧偏好；已在有 compiled specs 时禁用该辅助注入。
- 未发现需要本轮继续修的 correctness blocker。

## 剩余风险

- `answer_compiler.py`、`session_runner.py`、`reviewer.py` 均超过 600 行；本轮只做局部 truth 链收敛，未扩大拆分。后续可以把 profile truth resolution、runtime compiled-spec lookup、reviewer truth rendering 拆成小模块。
- 本轮未跑真实 `benchmark-build` / `benchmark-replay` CLI smoke，原因是当前工作区正在进行脚本入口拆分且用户明确要求不碰 worker A/B 的脚本入口。已用近邻单测覆盖核心行为。
- 当前 worktree 还有大量无关 dirty/untracked 文件，包括 `scripts/run_eval.py`、benchmark 数据、world 数据、`output_patches` 相关文件与若干新脚本，本轮没有回滚或整理。

## 下一位接手人建议顺序

1. 先读本文件、`docs/ARCHITECTURE.md` 的 Source of Truth 章节、`docs/EVALUATION_SYSTEM.md` 的 Ground Truth 章节。
2. 先跑本轮最近验证：
   ```bash
   PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py -k 'BenchmarkAnswerCompiler or LiveModeAnswerStoreCompat or WorkloadExportContents or WorkloadReplayUsageOfFrozenData or PlannerDrivenAvoidanceReasoning'
   PYTHONPATH=. pytest -q tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_workload_bundle.py
   ```
3. 如果脚本入口 worker 已收口，再补 `benchmark-build --audit` 和一条小 workload 的 `benchmark-replay` smoke。
4. 不要盲信当前完整 `tests/evaluation/test_compiled_workload.py` 失败；失败点来自 `scripts/run_eval.py` 当前拆分状态，不是本轮 truth 链逻辑。
