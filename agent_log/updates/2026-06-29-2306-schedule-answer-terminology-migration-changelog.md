# Schedule Answer Terminology Migration

## 接收到的任务

用户要求立刻做术语迁移。承接前序 `profile_truth_pack` 统一 per-profile answers 后，active 代码和测试里仍残留 `schedule override` / `lookup_schedule_override` / `ScheduleOverride` 术语，需要迁移到 `schedule answer`。

## 最终实现的结果

- active benchmark / workload 编译路径统一使用 `schedule answer` 术语。
- `BenchmarkAnswerCompiler` 的 schedule truth 解析入口改为 `_resolve_profile_schedule_answer()`，并调用 `BenchmarkAnswerBank.lookup_schedule_answer()`。
- 相关测试、mock、测试名和 `tests/README.md` 已同步为 schedule answer。
- `schedule_answer_overrides` 旧文件名残留引用已从 active 静态合同测试中移除；canonical 文件集合测试仍能阻止旧 YAML 回流。

## 承接关系

- 前序记录：[2026-06-29-2257 profile truth pack unified per-profile answers](2026-06-29-2257-profile-truth-pack-unified-per-profile-answers-changelog.md)
- 本记录补充：前序已经完成数据源统一和 legacy loader 删除；本次只清理 active API / 测试 / 注释术语，不改变 truth 数据内容。

## 修改的具体内容

- `miletalk/evaluation/workload_build/answer_compiler.py`
  - `_resolve_profile_schedule_override()` 改名为 `_resolve_profile_schedule_answer()`。
  - 调用方改为 `lookup_schedule_answer()`。
  - fail-fast detail 和注释改为 `profile_truth_pack` / `schedule answer`。
- `miletalk/evaluation/testchain/answer_specs.py`
  - `ScheduleAnswerSpec` 注释改为 frozen schedule answer。
- `tests/evaluation/test_benchmark_answer_bank.py`
  - schedule answer 命中 / miss 测试改名。
  - 集成测试改用 `list_schedule_topics()` / `lookup_schedule_answer()`。
- `tests/evaluation/test_compiled_workload.py`
  - compiler schedule answer 优先级和缺失 fail-fast 测试改名。
  - mock bank 方法改为 `lookup_schedule_answer()`。
- `tests/evaluation/test_scheduler_weekday_template.py`
  - weekday-template 测试改为 schedule answer 命名和 lookup。
- `tests/generateScript/test_schedule_three_times.py`
  - 注释中的 frozen override 改为 frozen schedule answer。
- `tests/evaluation/test_static_data_contracts.py`
  - 删除旧 `schedule_answer_overrides.yaml` 显式断言；canonical 文件列表已经覆盖同一约束。
- `tests/README.md`
  - 同步测试索引中的相关测试名和说明。

## 验证方式

- `rg -n "ScheduleOverride|schedule_override|schedule override|schedule_overrides|lookup_schedule_override|list_schedule_overrides|schedule_answer_overrides" miletalk scripts tests docs data prompts -g '!output/**'`
- `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_scheduler_weekday_template.py tests/generateScript/test_schedule_three_times.py -q`
- `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_testcase_allocator.py tests/generateScript/test_test_stage_render.py tests/generateScript/test_schedule_packages.py -q`
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
- `git diff --check`

## 验证或测试结果

- 术语残留搜索：active 范围无 `schedule override` / `ScheduleOverride` / `lookup_schedule_override` / `schedule_answer_overrides` 命中。
- targeted pytest：`85 passed in 1.29s`
- 近邻回归：`122 passed in 1.17s`
- benchmark build smoke：通过，生成 `output/workloads/2026-06-29-23-06-02/workload.json`，BenchmarkAuditor `passed: true`。smoke 档仍有 coverage gaps，但无 validation error。
- `git diff --check`：通过。

## Review-Diff 结论

- 文件长度：本次触达的 `answer_compiler.py` 与 `test_compiled_workload.py` 超过 600 行，但本轮只做术语/API 点改，没有新增职责或复杂分支；不建议在本次任务中拆分。
- 模块耦合：调用方向仍是 workload build 读取 benchmark answer bank，没有引入反向依赖。
- 模型简化：本轮没有新增 Pydantic 字段或新模型；`ScheduleAnswer` 名称与 truth pack 语义一致。
- 冗余逻辑：旧 `lookup_schedule_override` 调用和 active 术语残留已删除。未发现需要继续删除的兼容 shim。
- 重复实现：未新增重复 loader 或 fallback；schedule truth 仍只从 `profile_truth_pack.yaml` 读取。

## 剩余风险或未完成项

- 本次没有重生成 `profile_truth_pack.yaml`，只迁移术语。
- 工作区仍有本任务之前的大量静态数据改动和 `.env` 改动；这些不属于本记录的审查范围。

## 下一位接手人建议顺序

1. 先读 `miletalk/evaluation/benchmark/answer_bank.py` 和 `miletalk/evaluation/workload_build/answer_compiler.py`，确认 schedule truth 读取路径。
2. 首先运行 `PYTHONPATH=. pytest tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py -q`。
3. 如继续清理术语，只检查 active code/docs；历史 `agent_log` 里的旧文件名可以作为历史记录保留。
4. 不要把本次 smoke workload 当正式 benchmark 数据，它只是验证产物。
