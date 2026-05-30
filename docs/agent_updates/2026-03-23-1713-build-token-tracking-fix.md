# 2026-03-23 build 路径 token_usage 追踪修复

## 任务摘要

用户要求继续跟踪 `benchmark-build` 产物里的 `token_usage.log`，定位为什么 workload 已成功生成、但 token 统计仍然始终为 0。

## 变更文件

- `scripts/run_eval.py`
- `tests/cli/test_run_eval_cli.py`

## 根因

问题不在 `TokenTracker` 本身，也不在 provider 返回的 token 字段解析。

真正断点在 build 路径：

- `build-workload` / `benchmark-build` 会调用 `_init_profiling()`，因此 `TokenTracker` 已经被启用
- 但 `_build_workload_three_stage()` 没有像 eval/replay 路径那样创建 `PromptLoggingCallbackFactory`
- 结果是 `screenwriter.generate_script()` / `time_scheduler.schedule_time()` 虽然支持 `callbacks=...`，实际却一直收到 `callback_factory=None`
- 因此 LangChain 回调没有挂上，`record_start()` / `record_end()` 从未触发
- 最终表现为：
  - `agents/` 目录已创建，但各 agent 子目录为空
  - `token_usage.log` 只有 header 和 summary，统计始终为 0

## 修复

在 `scripts/run_eval.py` 的共享 helper `_build_workload_three_stage()` 中补上默认行为：

- 当调用方没有显式传入 `callback_factory`
- 且存在 `output_manager`
- 自动创建 `PromptLoggingCallbackFactory(output_manager)`

这样 build 路径就会和 eval 路径一样，把 prompt logging / profiler / token tracking 的回调统一挂到 `screenwriter` 与 `time_scheduler` 的 LLM 调用上。

## 验证

### 已运行

- `ReadLints`
  - 目标文件无 lints
- `pytest -q tests/cli/test_run_eval_cli.py`
  - 结果：`12 passed`
- 新增 CLI 回归测试：
  - 验证 `_build_workload_three_stage()` 在未显式传入 `callback_factory` 时，会自动创建 `PromptLoggingCallbackFactory`
- 真实最小 LLM 调用验证：
  - 在临时目录启用 `TokenTracker`
  - 使用 `PromptLoggingCallbackFactory` 挂载 callback
  - 实际调用一次 `gpt-4o-mini`
  - 成功写出非 0 `token_usage.log`
  - 样例结果：`input=10`、`output=2`、`total=12`

## review-diff 结论

- 本次修复是单点补链路，不涉及调度、prompt contract、workload schema 或 scoring 逻辑
- 没有引入新的分层反转或重复实现
- 修复后 build 路径与 eval 路径在 callback 注入语义上保持一致

## 剩余风险 / 后续建议

- 这次没有再次完整重跑一整轮 `benchmark-build --profile smoke` 来验证最终 workload 目录中的 `token_usage.log`，因为完整 smoke 较重；不过根因、单测和真实最小调用都已闭环
- 如果需要，可以下一步补跑一次轻量 build/benchmark smoke，专门确认 workload 输出目录下的 `token_usage.log` 已不再为 0
