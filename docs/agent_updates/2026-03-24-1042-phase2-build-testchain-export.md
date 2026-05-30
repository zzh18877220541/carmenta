# Phase2 Build TestChain Export

## 任务摘要

- 请求：继续执行 TestChain V2 大重构，完成 phase2。
- 目标：让 build 侧以 `test_chains` 为冻结导出结果，并恢复 `build-workload` 的实际可运行性；runtime / reviewer / scoring 迁移留到 phase3。

## 本次改动文件

- `miletalk/evaluation/testcase_allocator.py`
- `miletalk/evaluation/workload_builder.py`
- `miletalk/evaluation/agents/screenwriter.py`
- `miletalk/presentation/workload_report.py`
- `miletalk/evaluation/benchmark/auditor.py`
- `tests/evaluation/test_testcase_allocator.py`
- `tests/presentation/test_workload_report.py`
- `tests/evaluation/test_benchmark_auditor.py`
- `docs/ARCHITECTURE.md`
- `docs/TESTING_GUIDE.md`

## 关键变更

- `TestCaseAllocator` 新增 `test_chains` 结果集，并在 `allocate()` 结束后基于 assignment 物化 `TestChain` / `TestNode`。
- `navigation` / `avoidance` / `reasoning` 在 allocator 中改为显式 topic 化，不再让这几类 case 只靠 `schedule` 或 `case_payload` 挂住。
- `build_test_bindings_for_session()` 仍保留，但语义降级为 phase2 的兼容投影；真正的导出主事实是 `test_chains`。
- `sync_answer_spec_ids_for_session()` 将 compiler 回填的 `answer_spec_id` 同步到链节点上，保证 `answer_specs` 与 `test_chains` 至少存在稳定映射。
- `workload_builder` 改为把 `test_chains` 写入 `WorkloadBundle.from_pipeline(...)`，不再把旧 `test_cases` 当导出真相。
- `screenwriter` 在不污染 prompt 的前提下，把 `navigation / avoidance / reasoning` 的 canonical topic 保留进 `Script.topics`，使链节点 `topic_id` 在脚本序列化后有落点。
- `workload_report` 与 `benchmark_auditor` 从 `test_cases` 切换到 `test_chains`。

## 已做验证

- `ReadLints` 检查改动代码与文档：无诊断问题
- `PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py tests/presentation/test_workload_report.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_workload_bundle.py tests/evaluation/test_compiled_workload.py`
- `PYTHONPATH=. pytest -q tests/evaluation/test_scheduler_weekday_template.py tests/cli/test_run_eval_cli.py`
- `PYTHONPATH=. pytest -q tests/generateScript/test_schedule_packages.py`
- `PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py tests/presentation/test_workload_report.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_workload_bundle.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_scheduler_weekday_template.py tests/cli/test_run_eval_cli.py tests/generateScript/test_schedule_packages.py`
- 小规模真实 smoke：
  - 直接调用 `build_workload(...)`，`day_count=1, counts=0`，验证可以成功导出 `workload.json` / `workload.html`
  - 再次调用 `build_workload(...)`，`day_count=3, preference_count=1`，验证导出的 bundle 含有非空 `test_chains`
  - 产物路径：`output/workloads/2026-03-24-10-39-20/`

## Review-diff 结论

- 本轮 diff 已把 build 侧冻结真相从旧 `test_cases` 推到 `test_chains`，并且没有把 phase3 的 runtime/reviewer 迁移提前掺进来，范围控制合理。
- 未发现需要立刻返工的高风险问题。
- 现有 `SessionTestBinding` / `TestCaseDefinition` 仍作为过渡桥接存在，但已经不再决定导出物内容，符合 phase2 目标。

## 剩余风险 / 后续

- update / verify 相关 `TestChain` 目前仍偏“局部节点化”，足够支撑 build/export 与 spec 对齐，但 phase3 若要让 runtime/reviewer 直接消费链，可能还要补更多上下文节点。
- `answer_compiler` 仍主要通过 compat bindings 读取 `case_payload`；这属于 phase3 继续去 binding 化的工作，不是本轮缺陷。
- `build-workload` CLI 默认仍走现有入口与布局参数，不属于本轮清理 `legacy-flat` 的范围。
