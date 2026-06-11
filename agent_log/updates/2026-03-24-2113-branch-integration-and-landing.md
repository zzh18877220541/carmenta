# Branch Integration And Landing

## 承接关系

本文承接两条并行 handoff：

- [TestChain V2 Spec Consistency Handoff](./2026-03-24-1905-testchain-v2-spec-consistency-handoff.md)
- [CLI Rich Phase 2 — workload_builder.py build-time 输出](./2026-03-24-1930-cli-rich-phase2-build-output.md)

这份记录新增的信息不是继续解释 benchmark/spec 修复细节，也不是继续解释 CLI Rich 设计，而是补充：

- 如何把误落在 `feat/cli-presentation-polish` 上的工作区安全归位到主线 `refactor/separate-pipeline-assistant`
- 两条改动线整合后是否还能同时通过验证
- 当前结果是否已经具备收进 `master` 的条件

## 任务摘要

- 请求：把当前混在 `feat/cli-presentation-polish` 工作区里的改动归位到 `refactor/separate-pipeline-assistant`，保留 benchmark/TestChain correctness 与 CLI Rich polish 两条主线，并准备收进 `master`。
- 用户要求：
  - 最终不保留独立的 CLI 分支
  - 提交前先给出 commit 方案
  - 如果存在不确定项，先问，不要擅作主张

## 关键事实

- `feat/cli-presentation-polish` 与 `refactor/separate-pipeline-assistant` 在开始操作前都指向同一个提交：`177b3bf`
- 因此本次不是历史分叉后的复杂 merge，而是把一份脏工作区从错误分支名下重新挂回主线
- `master` 是当前 `refactor` 的祖先，可以在提交完成后做 fast-forward landing

## 变更文件

本次整合后的 diff 主要分成三簇：

### 1. benchmark / TestChain correctness

- `data/benchmark/preference_answers.yaml`
- `data/benchmark/procedural_answers.yaml`
- `data/benchmark/profiles.yaml`
- `docs/CONFIGURATION_GUIDE.md`
- `docs/TESTING_GUIDE.md`
- `miletalk/configs/pipeline.py`
- `miletalk/evaluation/benchmark/auditor.py`
- `miletalk/evaluation/benchmark/profiles.py`
- `miletalk/evaluation/testcase_allocator.py`
- `miletalk/evaluation/testchain/answer_compiler.py`
- `tests/evaluation/test_benchmark_answer_bank.py`
- `tests/evaluation/test_benchmark_auditor.py`
- `tests/evaluation/test_compiled_workload.py`

### 2. CLI Rich polish

- `requirements.txt`
- `miletalk/presentation/_console.py`
- `miletalk/presentation/workload_report.py`
- `miletalk/evaluation/workload_builder.py`
- `scripts/run_eval.py`
- `miletalk/evaluation/agents/director.py`
- `tests/presentation/test_workload_report.py`

### 3. handoff / skill / task notes

- `.cursor/skills/explore-codebase/SKILL.md`
- `.cursor/skills/review-diff/SKILL.md`
- `.cursor/skills/review-test-data/SKILL.md`
- `.cursor/skills/review-test-data/reference.md`
- `.cursor/skills/rich-terminal-output/SKILL.md`
- `TODO/TODO.md`
- 相关 `docs/agent_updates/*.md`

## 关键修改

### 1. 工作区归位

- 将当前工作区从 `feat/cli-presentation-polish` 无损切回 `refactor/separate-pipeline-assistant`
- 确认所有脏改动完整保留，无 git 冲突、无 conflict markers、无文件丢失

### 2. 整合后的小修

- `tests/presentation/test_workload_report.py`
  - 将旧的固定文本断言调整为适配 Rich 输出后的稳定片段断言
  - 具体是把 `Days:` / `Workdays:` 等旧 plain-text 预期改为当前 Rich summary 中真实出现的 `Days` / `Workdays`
  - 将整串 `D01 / Workday / 白天可选` 的断言改成 `D01` 与 `白天可选` 两个稳定片段，避免被 Rich 自动换行击穿

### 3. review-diff 结论

- 没有发现阻止 landing 的正确性问题
- 当前整合已经证明 benchmark correctness 与 CLI Rich polish 可以共存
- 剩余问题主要是低风险结构债，不是本次 landing blocker

## 验证

### 已运行

```bash
PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py
PYTHONPATH=. pytest -q tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_benchmark_auditor.py
PYTHONPATH=. pytest -q tests/presentation/test_workload_report.py tests/cli/test_run_eval_cli.py
PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit
```

### 结果

- `tests/evaluation/test_compiled_workload.py` -> `23 passed`
- `tests/evaluation/test_benchmark_answer_bank.py` + `tests/evaluation/test_benchmark_auditor.py` -> `48 passed`
- `tests/presentation/test_workload_report.py` + `tests/cli/test_run_eval_cli.py` -> `19 passed`
- `benchmark-build --audit`：
  - 输出目录：`output/workloads/2026-03-24-21-07-48/`
  - `BenchmarkAuditor.passed = True`
  - `validation_error_count = 0`
  - `coverage gaps` 仅剩预期内的 smoke 覆盖缺口

## 剩余风险 / 后续

- `miletalk/presentation/workload_report.py`、`scripts/run_eval.py`、`miletalk/evaluation/testchain/answer_compiler.py` 仍然偏长；这属于后续拆分优化，不影响当前 landing
- CLI 输出仍是“主路径已 Rich 化，但全仓未完全统一”的状态；例如 `director.py` 仍保留部分 `print()` 路径
- `coverage_targets.yaml` 的 `case_type:procedural_recall` bucket 口径仍未完全统一，这不是 hard validation failure

## 下一位接手人建议顺序

1. 先读：
   - `docs/agent_updates/2026-03-24-1905-testchain-v2-spec-consistency-handoff.md`
   - `docs/agent_updates/2026-03-24-1930-cli-rich-phase2-build-output.md`
   - `docs/agent_updates/2026-03-24-2113-branch-integration-and-landing.md`

2. 如果你怀疑本次整合破坏了主线，先跑：

```bash
PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_benchmark_auditor.py tests/presentation/test_workload_report.py tests/cli/test_run_eval_cli.py
PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit
```

3. 重点先看：

- `validation errors` 是否仍为 `0`
- `BenchmarkAuditor` 是否仍 `passed`
- Rich CLI summary 是否仍能正常展示 `Test Chains` / `Answer Specs` / 模板调度分布

4. 可以优先信任的产物：

- `output/workloads/2026-03-24-21-07-48/workload.json`

5. 不要把下面这些问题当作本次 landing blocker：

- `coverage gaps`
- 长文件尚未拆分
- 仍残留的少量旧式 `print()` 输出路径
