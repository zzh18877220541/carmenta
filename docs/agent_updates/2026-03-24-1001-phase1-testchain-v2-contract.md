# Phase1 TestChain V2 Contract

## 任务摘要

- 请求：按 phase1 计划启动大重构，先收口 V2 契约层，不要求本阶段完成 build/runtime 全链路迁移。
- 目标：冻结 `TestNode` / `TestChain`、topic 化非 topic case、将 `WorkloadBundle` 升级为 V2-only，并补齐可验证的契约测试。

## 本次改动文件

- `miletalk/core/testchain_types.py`
- `miletalk/core/models.py`
- `miletalk/evaluation/testchain/models.py`
- `miletalk/evaluation/testchain/answer_specs.py`
- `miletalk/evaluation/workload.py`
- `tests/evaluation/test_workload_bundle.py`
- `tests/evaluation/test_compiled_workload.py`
- `tests/core/test_testchain_v2_contracts.py`
- `docs/ARCHITECTURE.md`
- `docs/TESTING_GUIDE.md`

## 关键变更

- 将 `TestNode.stage` 扩展到包含 `verify`，并把 `TestNode` / `TestChain` 标记为 V2 canonical contract。
- 保留 `SessionTestBinding` / `TestCaseDefinition` 作为阶段性兼容壳，但明确不再扩展新行为。
- 收口 topic 契约：
  - `NavigationTopic` 增补 `actual_time_expression` / `actual_date`
  - `AvoidanceTopic` 增补 `expected_behavior`
  - `ReasoningTopic` 改为链级事实载体，包含 `selected_topic_ids` / `reasoning_group` / `expected_super_category`
- 将 `WorkloadBundle` 升级为 V2-only：
  - `WORKLOAD_FORMAT_VERSION` 升级到 `2.0`
  - 删除 bundle 顶层 `answers` / `test_cases`
  - 新增 `test_chains`
  - `load()` 明确拒绝旧版本 bundle
  - `WorkloadScriptEntry.to_script()` 明确拒绝旧 `schedule_type` 与嵌入式 legacy 字段
- `from_pipeline()` 暂时保留 `answers` / `test_cases` 入参，仅作为 phase1 过渡 shim，不再写入 bundle。
- 重写 workload round-trip 测试，并新增 V2 契约测试文件。

## 已做验证

- `ReadLints` 检查所有改动代码与文档文件：无诊断问题
- `PYTHONPATH=. pytest -q tests/core/test_testchain_v2_contracts.py tests/evaluation/test_workload_bundle.py`
- `PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py`
- `PYTHONPATH=. pytest -q tests/core/test_testchain_v2_contracts.py tests/evaluation/test_workload_bundle.py tests/evaluation/test_compiled_workload.py`
- 尝试 `python scripts/run_eval.py build-workload --profile smoke` 作为 CLI smoke，但进程在无 stdout 情况下卡住，已安全终止；未将其计为通过

## Review-diff 结论

- 本轮 diff 范围控制良好，主要停留在契约层、序列化层和测试层，没有提前把 phase2/3 的 runtime 迁移混进来。
- 未发现需要立刻返工的高风险问题。
- 保留的 `from_pipeline(..., answers=..., test_cases=...)` 属于明确的阶段性兼容 shim，建议在 phase4 随旧调用方一起删除。

## 剩余风险 / 后续

- build/runtime/reviewer/scoring 仍未切到 `test_chains` 主路径，这属于 phase2/3 工作，不是本轮缺陷修复范围。
- `NavigationTopic` / `ReasoningTopic` 的新字段当前主要由契约测试覆盖，真实生产者仍需在后续阶段接入。
- CLI `build-workload` 的真实入口尚未完成 phase1 之后的适配验证，后续需要在 phase2 接 build 链路时重新做 smoke。
