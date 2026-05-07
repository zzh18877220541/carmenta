# Reasoning Truth Pack Review And Commit

## 承接关系

- 前序 handoff：
  - [`2026-03-27-2134-two-path-handoff-after-reasoning-fallback-fix.md`](./2026-03-27-2134-two-path-handoff-after-reasoning-fallback-fix.md)
  - [`2026-03-27-2129-reasoning-replay-fallback-cleanup.md`](./2026-03-27-2129-reasoning-replay-fallback-cleanup.md)
- 本记录补充的是：对当前 `master` 未提交 reasoning truth pack / replay fallback diff 的提交前 review、修复过的两个 blocker、验证结果，以及本次提交边界。

## 任务摘要

用户要求先审阅当前 `master` 上的大量未提交开发内容，再决定是否提交。审阅后确认主线变更方向成立，但发现并修复了两个 benchmark truth 覆盖问题，随后提交。

## 本次纳入提交的主要内容

- 新增并接入 `data/benchmark/profile_truth_pack.yaml`、`data/benchmark/reasoning_taxonomy.yaml`
- 新增 `miletalk/evaluation/benchmark/profile_truth_pack.py`
- 将 reasoning 从 leaf preference truth 切到 `domain + label + sampled evidence` 模型
- replay 缺少 live `AnswerStore` 时，resolver / reviewer / session runner 由 compiled specs 接管 truth
- workload CLI / HTML 展示 reasoning evidence preview
- benchmark allocator 在 profile 模式下只抽取当前 profile 有 canonical truth 的 preference / procedural topic
- BenchmarkAuditor 新增空 canonical value / steps / update 校验，防止无真值 spec 通过

## review-diff 结论

提交前 review 发现两个需要先修的 blocker：

1. p008 smoke 抽到了 `pref_setup_water_brand`，但 profile truth pack 没有该 topic，导致预存答案显示为“无候选值”。
   - 修复：profile 模式下 allocator 过滤无 answer-backed truth 的 preference / procedural topic。
   - 防线：auditor 拒绝空 `PreferenceAnswerSpec.canonical_value` 和空 `ProceduralAnswerSpec.canonical_steps`。
2. p008 smoke 把没有 `update_replacements` 的 `pref_setup_user_nickname` 安排进 update，导致 `MemoryUpdateAnswerSpec` 没有新值。
   - 修复：只有当前 profile 有 update replacement 的 chain 才进入 update。
   - 防线：auditor 拒绝空 preference/procedural memory update spec。

修复后没有发现新的 correctness / layering blocker。长文件仍存在，但本轮是在既有职责内补齐 truth/replay 防线，未继续扩大结构重构。

## 验证

已运行：

```bash
PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py tests/presentation/test_workload_report.py tests/core/test_testchain_v2_contracts.py tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_scoring.py tests/generateScript/test_conflict_builder.py
PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit
git diff --check
```

结果：

- `164 passed, 1 warning`
- warning 是既有 `TestAssignment` dataclass 被 pytest 扫描的 collection warning
- `benchmark-build --audit` 通过，输出目录：
  - `output/workloads/2026-05-07-10-54-59/`
- `BenchmarkAuditor.passed = True`
- `validation_error_count = 0`
- smoke 档位仍有预期内 coverage gaps：`memory / avoidance / navigation / schedule / procedural_recall / avoidance`

## 提交边界

- 未纳入根目录未跟踪截图：`截图2026-03-25 14.39.49.png`
- 本次没有清理其它 detached worktree 的旧实验残留
- 本次没有继续做 worldbox；worldbox 仍停留在 plan / handoff 阶段

## 剩余风险 / 后续

- 本次 smoke 只验证 build/audit，不等价于真实 assistant 端到端 replay 完整通过。
- 如果要继续提高发布级信心，下一步应补一条真实 `benchmark-replay`，重点看 reasoning trigger 附近 user/reviewer 产物是否只显示自然 label/evidence 文案、不泄露 raw IDs。
- `expected_super_category` / `selected_topic_ids` 等兼容字段仍保留，短期用于旧 workload/展示兼容；如果继续去 fallback 化，应另开任务收口。
- `miletalk/evaluation/testcase_allocator.py`、`miletalk/evaluation/testchain/answer_compiler.py`、`miletalk/presentation/workload_report.py` 仍偏长，后续 reasoning 再增维时优先拆 helper。

## 下一位接手人建议顺序

1. 先读本文件和前序 handoff：
   - `docs/agent_updates/2026-03-27-2134-two-path-handoff-after-reasoning-fallback-fix.md`
   - `docs/agent_updates/2026-03-27-2129-reasoning-replay-fallback-cleanup.md`
2. 先跑：
   - `PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py`
3. 如果要补 CLI 证据，优先跑：
   - `PYTHONPATH=. python scripts/run_eval.py benchmark-replay --workload <reasoning-smoke-workload.json> --assistant-type carmenta`
4. 不要盲信：
   - `output/runs/2026-03-27-21-25-26`，那是前序中途停止的 probe run
   - 本轮 smoke coverage gaps，它们是 smoke 范围不足，不是新 validation failure
