# Review Test Data Skill V2

## 任务摘要

- 请求：把 `.cursor/skills/review-test-data/` 补全成符合当前仓库实现的版本。
- 背景：旧版 skill 仍带有若干过时假设，例如把 `tool_call` 当成静态 YAML、把 avoidance/reasoning 当成专属 scenario、以及忽略 `WorkloadBundle V2` / `BenchmarkAuditor` 的正式契约。

## 修改文件

- `.cursor/skills/review-test-data/SKILL.md`
- `.cursor/skills/review-test-data/reference.md`

## 关键修改

- 重写 skill 主体，改为以当前 `WorkloadBundle V2 + BenchmarkAuditor + stage prefix + answer_specs` 为核心审阅口径。
- 补入 `conditions.yaml`、`topic.requires` 与 profile 一致性、bundle 顶层契约、`test_chains` / `answer_specs` 对齐、auditor 对照等缺失项。
- 明确写入当前仓库事实：
  - `tool_call` 由 `miletalk/registry.py` 动态生成
  - avoidance / reasoning 为 planner-driven
  - post-update 检查点的 verify 语义由 `test_chains` / `answer_specs` / `verify_mode` 决定
- 更新 `reference.md`，把 TopicType、coverage bucket、authoring-vs-runtime 边界说明改成当前口径。

## 已做验证

- 对照当前实现复核：
  - `miletalk/registry.py`
  - `miletalk/evaluation/workload.py`
  - `miletalk/evaluation/stage_prefixes.py`
  - `miletalk/core/testchain_types.py`
  - `miletalk/evaluation/testchain/answer_specs.py`
  - `miletalk/evaluation/benchmark/auditor.py`
- 对照最近相关测试复核：
  - `tests/evaluation/test_benchmark_answer_bank.py`
  - `tests/evaluation/test_benchmark_auditor.py`
  - `tests/evaluation/test_workload_bundle.py`
  - `tests/evaluation/test_compiled_workload.py`
  - `tests/core/test_prompt_contracts.py`
- `ReadLints` 检查已修改文件，无新增诊断。

## review-diff 结论

- 本次改动是一次有必要的整篇重写，而不是局部补丁：
  - 原 skill 的核心问题是审阅模型已和当前实现错位
  - 新版 skill 已把“静态 authoring 数据”“runtime / bundle canonical contract”“人工泄露审阅”分层清楚
- 当前 diff 范围内未发现需要继续拆分或抽离的结构问题。

## 剩余风险 / 后续

- `coverage_targets.yaml` 与 `BenchmarkAuditor` 当前 bucket 仍可能存在历史漂移；新版 skill 已要求显式检查，但尚未自动修复实际数据文件。
- benchmark answer bank 与 topic catalog 的若干真实错配仍存在于仓库数据中，需要单独的数据修正任务处理。
