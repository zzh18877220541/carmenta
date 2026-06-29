# Profile Truth Pack Unified Per-Profile Answers

## 接收到的任务

用户先提出将 `reasoning_answers` 和 `schedule_answers` 都融入 `profile_truth_pack` 并删除 legacy loader；随后纠正边界：`reasoning_answers` 和其他 answer 不同，它是全局 reasoning taxonomy，`profile_truth_pack` 只应该接受 per-profile answer。

## 最终实现的结果

- 保留 `data/benchmark/reasoning_answers.yaml` 作为全局 reasoning label taxonomy。
- `data/benchmark/profile_truth_pack.yaml` 现在统一承载所有 per-profile answer truth：`preferences`、`procedurals`、`reasoning`、`schedules`。
- 删除独立 `data/benchmark/schedule_answers.yaml`。`schedule_pool.yaml` 继续只做 schedule topic catalog / generator schema，不提供 truth fallback。
- `BenchmarkAnswerBank` 删除 preference/procedural/schedule 分散文件 legacy loader，只从 `profile_truth_pack.yaml` 加载 per-profile truth。
- `scripts/benchmark_generate_answers.py` 只输出 `profile_truth_pack.yaml`，不再接受 `--schedule`。

## 承接关系

- 前序记录：[2026-06-29-2202 benchmark static data audit](2026-06-29-2202-benchmark-static-data-audit-changelog.md)
- 本记录补充：前序把 `schedule_answer_overrides.yaml` 收口为 `schedule_answers.yaml` 并删除 preference/procedural legacy 数据；本次进一步把 schedule per-profile truth 并入 truth pack，并撤掉全部分散 answer loader。

## 修改的具体内容

- `data/benchmark/profile_truth_pack.yaml`
  - 每个 profile 增加 `schedules` 字段，内容来自原 `schedule_answers.yaml`。
- `data/benchmark/schedule_answers.yaml`
  - 删除。
- `miletalk/evaluation/benchmark/schema.py`
  - `ProfileTruthPackEntry` 增加 `schedules`。
- `miletalk/evaluation/benchmark/answer_bank.py`
  - 删除 `_load_preference()`、`_load_procedural()`、`_load_schedule()` 和 custom path 分支。
  - `get_answer_bank_version()` 不再 hash 独立 schedule answer 文件。
- `miletalk/evaluation/benchmark/profile_truth_pack.py`
  - 增加 `lookup_schedule()`。
- `scripts/benchmark_generate_answers.py`
  - 生成结果写入每个 profile 的 `schedules` 字段。
  - 删除 `--schedule` 参数和独立 schedule 输出。
- `tests/evaluation/test_benchmark_answer_bank.py`
  - 单元测试改用临时 `profile_truth_pack.yaml` fixture。
  - schedule 覆盖测试改为检查 truth pack 中的 per-profile schedules。
- `tests/evaluation/test_static_data_contracts.py`
  - `data/benchmark` canonical 文件集合改为 4 个 YAML：`coverage_targets.yaml`、`profiles.yaml`、`profile_truth_pack.yaml`、`reasoning_answers.yaml`。
- `docs/ARCHITECTURE.md`、`docs/EVALUATION_SYSTEM.md`、`tests/README.md`
  - 同步当前 source-of-truth 边界。

## 验证方式

- `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_answer_bank.py -q`
- `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_testcase_allocator.py tests/generateScript/test_test_stage_render.py tests/generateScript/test_schedule_packages.py -q`
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
- `python scripts/benchmark_generate_answers.py --help`
- `git diff --check`

## 验证或测试结果

- 静态合同 + answer bank：`44 passed in 0.67s`
- 近邻回归：`122 passed in 1.22s`
- benchmark build smoke：通过，生成 `output/workloads/2026-06-29-22-56-14/workload.json`，BenchmarkAuditor `passed: true`。smoke 档仍有 coverage gaps，但没有 validation failure。
- 生成脚本 help：通过，参数中已无 `--schedule`。
- `git diff --check`：通过。

## Review-Diff 结论

- 文件长度：`answer_bank.py` 123 行，`profile_truth_pack.py` 277 行，`schema.py` 194 行，`benchmark_generate_answers.py` 213 行，`test_benchmark_answer_bank.py` 438 行，`test_static_data_contracts.py` 179 行；均低于 600 行阈值。
- 冗余逻辑：preference/procedural/schedule 分散文件 loader 已删除；目前只剩 `lookup_schedule_override` / `ScheduleOverrideAnswer` 这些内部命名兼容层。
- 设计边界：`reasoning_answers.yaml` 保留为 global taxonomy；`profile_truth_pack.yaml` 只放 per-profile answers，符合本轮修正后的边界。

## 剩余风险或未完成项

- 内部 API 名称仍保留 `ScheduleOverrideAnswer` / `lookup_schedule_override`，虽然数据来源已经是 truth pack。若要彻底清理术语，建议后续单独迁移为 `ScheduleAnswer` / `lookup_schedule_answer`。
- `profile_truth_pack.yaml` 是生成文件，本次 schedule 字段是从现有 canonical schedule 数据机械迁移，没有重生成内容。
- 工作区仍有本任务之外的本地改动，例如 `.env`、`data/schedules.json` 删除和草稿文件；本记录不描述这些改动。

## 下一位接手人建议顺序

1. 先读 `data/benchmark/profile_truth_pack.yaml` 的 `schedules` 字段和 `data/benchmark/reasoning_answers.yaml` 的 taxonomy。
2. 再读 `miletalk/evaluation/benchmark/answer_bank.py`，确认 loader 只读 truth pack。
3. 首先运行 `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_answer_bank.py -q`。
4. 如果继续清理术语，优先迁移 schedule override 命名，但不要重新引入独立 schedule answer 文件。
5. 不要把本轮 smoke workload 当作正式 benchmark 数据；它只是验证产物。
