# 2026-03-23 token 追踪双重输出修复 + smoke 测试数量提升

## 任务摘要

用户提出三个问题：

1. 导航记忆回溯（navigation recall）是否需要前缀 — 调查并汇报
2. token 追踪输出了两次 — 定位并修复
3. 增加 smoke profile 中各种测试的数量 — 调整配置

## 变更文件

- `miletalk/evaluation/workload_builder.py`
- `miletalk/configs/pipeline.py`

## 关键修改

### 1. navigation recall 前缀调查（仅调查，无代码改动）

调查结论：navigation recall 当前**没有**专用前缀。

- `is_trigger_stage()` 对 `payload_kind == "navigation"` 直接 `return True`，不依赖前缀
- `determine_trigger_type()` 对 navigation 无处理分支，会 fall through 到 `"unknown"`
- `_expected_prefixed_stage_counts()` 对 navigation 无任何 case
- screenwriter 用 `standard` prompt chain 生成 navigation stages

功能上可正常工作（因为靠 `payload_kind` 判断），但与其他记忆类型的统一前缀体系不一致。

### 2. 修复 token 追踪双重输出

根因：build 路径中 `workload_builder.py` 内部和 `run_eval.py` 的 `_print_profiling()` 各调用了一次 `get_token_tracker().print_report()`。

修复：移除 `workload_builder.py` 中的 `print_report()` 调用，统一由 `run_eval.py` 的 `_print_profiling()` 负责。同时移除的还有同样重复的 `get_profiler().print_report()`。

### 3. 提升 smoke profile 测试分配数量

DAY_COUNT 保持 10 不变，只增加 Stage 2 测试分配：

| 字段 | 旧值 | 新值 |
|---|---|---|
| PREFERENCE_COUNT | 5 | 8 |
| PROCEDURAL_COUNT | 3 | 5 |
| AVOIDANCE_COUNT | 1 | 3 |
| SECOND_ROUND_PREFERENCE | 1 | 2 |
| SECOND_ROUND_PROCEDURAL | 0 | 1 |

## 验证

### 已运行

- `pytest -q tests/cli/test_run_eval_cli.py` — 12 passed
- `PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py` — 18 passed
- `pytest -q tests/evaluation/test_scheduler_weekday_template.py` — 3 passed
- `pytest -q tests/core/test_prompt_contracts.py tests/generateScript/test_schedule_packages.py` — 18 passed

### 未运行

- `benchmark-build --profile smoke`：需要 LLM 调用，未在本次执行
- 真实 token_usage.log 验证：需要实际 LLM 调用产出 workload 后确认不再双重输出

## review-diff 结论

- 变更范围小，无分层反转或新耦合
- `workload_builder.py` 移除重复调用后，profiling 输出职责统一在 `run_eval.py` 侧
- smoke profile 数量调整仅影响配置值，不影响代码逻辑

## 剩余风险 / 后续建议

- navigation recall 前缀不一致问题可考虑后续统一，当前功能不受影响
- 建议下次完整 `benchmark-build --profile smoke` 时确认 token_usage.log 只输出一次
