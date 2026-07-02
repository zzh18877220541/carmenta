# Coverage Target Procedural Case Type Fix

## 接收到的任务

用户要求解释本次 workload test build 中 s16、navigation recall 和 stage location/address 的异常，并把 auditor coverage gap 修掉。

## 最终实现的结果

- `data/benchmark/coverage_targets.yaml` 不再引用旧 `procedural_recall` case type。
- 默认 coverage target 改为当前 auditor 实际统计的 `procedural_recall_explicit: 1`。
- 新增回归测试，防止默认 target 再回退到旧 bucket。
- 用旧产物和新生成 test workload 都确认 `target_gaps: {}`。

## 承接关系

- 前序实现：[Workload Stage Binding Fix](2026-06-29-2335-workload-stage-binding-changelog.md)
- 前序调研：[Workload Test Build Chain Audit](../discovery/2026-06-29-2344-workload-test-build-chain-audit.md)
- 本记录补充：前序已确认 coverage gap 来自 `procedural_recall` 命名漂移；本次只修这个 target 口径，不修 temporal schedule recall、navigation fill 或 location planner。

## 修改的具体内容

- `data/benchmark/coverage_targets.yaml`
  - `case_type_targets.procedural_recall` 改为 `procedural_recall_explicit`。
  - 注明 implicit trigger coverage 当前由 `test_chains` / stage 检查承担；answer specs 尚未携带 trigger-mode metadata，auditor 不能可靠分出 implicit bucket。
- `tests/evaluation/test_benchmark_auditor.py`
  - 新增 `test_default_targets_use_current_procedural_case_types`，锁定默认 target 不再引用旧 `procedural_recall`。
- `tests/README.md`
  - 同步新增测试索引条目。

## 验证方式

- TDD 初跑：
  - `PYTHONPATH=. pytest tests/evaluation/test_benchmark_auditor.py -q`
  - 结果：1 failed, 19 passed，命中默认 target 仍含 `procedural_recall`。
- 修复后运行：
  - `PYTHONPATH=. pytest tests/evaluation/test_benchmark_auditor.py -q`
  - `PYTHONPATH=. python scripts/benchmark_audit.py --workload output/workloads/2026-06-29-23-40-02/workload.json`
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`
  - `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_auditor.py -q`
  - `python -m py_compile miletalk/evaluation/benchmark/auditor.py`
  - `git diff --check`

## 验证或测试结果

- `tests/evaluation/test_benchmark_auditor.py`：20 passed。
- `tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_auditor.py`：29 passed。
- 旧产物 `output/workloads/2026-06-29-23-40-02/auditor_report.json`：`target_gaps: {}`。
- 新产物 `output/workloads/2026-06-29-23-53-29/auditor_report.json`：`target_gaps: {}`。
- 新 build auditor：`passed: ✅`，total specs 77。
- `git diff --check`：通过。

## Review-Diff 结论

- 文件长度：本次触达的 YAML 和单元测试增量很小；未引入需要拆分的新结构。
- 模块耦合：只改 benchmark data target 和 auditor 单测，没有新增跨层依赖。
- 模型简化：未新增模型字段。当前 `ProceduralAnswerSpec` 仍无法区分 explicit/implicit recall，这是后续若要拆 implicit coverage target 时需要补的元数据。
- 冗余逻辑：删除了 active target 中的旧 `procedural_recall` bucket 引用；历史文档中的旧术语保留为背景。
- 重复实现：没有新增重复实现。

## 剩余风险或未完成项

- temporal schedule recall stage 缺失、navigation recall placeholder、avoidance 未进入 `test_chains` 仍未修。
- auditor 现在仍把所有 procedural recall answer specs 统计到 `procedural_recall_explicit`，因为 spec 层没有 trigger-mode metadata；这能修掉当前假 gap，但不能提供 implicit 独立 coverage。
- 新生成产物位于 `output/workloads/2026-06-29-23-53-29/`，只用于验证，不应当作正式 benchmark 数据。

## 下一位接手人建议顺序

1. 先读 `agent_log/discovery/2026-06-29-2344-workload-test-build-chain-audit.md` 的 3 个高优先级问题。
2. 首先运行 `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`，确认当前 target gap 仍为空。
3. 若继续修 build 语义，优先处理 `scene_temporal_*` 的 `schedule_recall:` 缺失，再处理 navigation recall history fill。
4. 不要把 `output/workloads/2026-06-29-23-53-29/` 当作正式数据；它只是本次验证样本。
