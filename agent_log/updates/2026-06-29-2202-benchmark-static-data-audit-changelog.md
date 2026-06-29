# Benchmark Static Data Audit

## 接收到的任务

用户要求按照前面静态数据字段锁定的方式审计 `data/benchmark/`：确认生成文件和消费链路，检查 preference answer 完整性，确认 procedural 生成是否声明工具边界，确认 `profile_truth_pack.yaml` 是否仍有引用，识别重复，并把 reasoning / schedule 文件名改为 `reasoning_answers.yaml` / `schedule_answers.yaml`。

## 最终实现的结果

- `data/benchmark/` 当前只保留 5 个 canonical YAML：`coverage_targets.yaml`、`profiles.yaml`、`profile_truth_pack.yaml`、`reasoning_answers.yaml`、`schedule_answers.yaml`。
- 删除真实 `preference_answers.yaml` / `procedural_answers.yaml` legacy 文件。审计发现它们与 `profile_truth_pack.yaml` 重复且大面积不一致：preference legacy 51 条中 49 条与 truth pack 不一致，procedural legacy 27 条全不一致。
- `profile_truth_pack.yaml` 仍是 preference / procedural / reasoning per-profile truth 主源；`schedule_answers.yaml` 是 schedule truth 主源；`reasoning_answers.yaml` 定义 reasoning label space。
- 补齐 PHEV profile `p004` / `p008` 缺失的 `pref_setup_gas` truth，并修复 AnswerGenerator 让 `requires.car_type: fuel` 同时适用于 `fuel` 与 `phev`。
- procedural answer 生成提示词和生成上下文现在都声明工具/动作边界，禁止生成支付、购买、预约、实际加油/充电等不可执行动作。
- 新增 `tests/evaluation/test_static_data_contracts.py`，把静态 YAML 合同测试从 answer bank 测试中拆出，避免单文件超过 600 行。

## 承接关系

- 前序记录：[2026-06-29-2142 scenario pre-memory id hydration](2026-06-29-2142-scenario-pre-memory-id-hydration-changelog.md)
- 本记录补充：前序完成 `scenarios.yaml` 与 `schedule_pool.yaml` 的 id-only / hydrate 收口；本次继续把 `data/benchmark/` 的 truth 文件名、主源边界、legacy 重复和生成器约束锁住。

## 修改的具体内容

- `data/benchmark/reasoning_taxonomy.yaml` → `data/benchmark/reasoning_answers.yaml`
- `data/benchmark/schedule_answer_overrides.yaml` → `data/benchmark/schedule_answers.yaml`
- 删除 `data/benchmark/preference_answers.yaml` 与 `data/benchmark/procedural_answers.yaml`
- `miletalk/evaluation/benchmark/answer_bank.py`
  - 默认读取 `profile_truth_pack.yaml` + `schedule_answers.yaml`
  - 保留 custom-path legacy loader，仅用于单元测试或临时夹具
  - answer bank 版本 hash 纳入 `reasoning_answers.yaml` 和 `reasoning_topic.yaml`
- `miletalk/evaluation/workload_build/answer_generator.py`
  - reasoning 输入改读 `reasoning_answers.yaml`
  - procedural 生成上下文注入工具边界
  - PHEV 兼容 fuel 类 preference topic
- `scripts/benchmark_generate_answers.py`
  - 输出路径和说明改为 `schedule_answers.yaml`
- `tests/evaluation/test_static_data_contracts.py`
  - 锁定 `data/benchmark` 文件集合
  - 锁定 static topic 字段、scenario pre_memory id-only、schedule_pool 字段和 procedural prompt 工具边界
- `tests/evaluation/test_benchmark_answer_bank.py`
  - 锁定 truth pack 对所有适用 preference/procedural profile-topic 组合的覆盖
  - 锁定 `schedule_answers.yaml` 对所有 profiles × schedule_pool topic 的覆盖
- `tests/README.md`
  - 同步新增测试文件和职责说明

## 验证方式

- `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_answer_bank.py -q`
- `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_testcase_allocator.py tests/generateScript/test_test_stage_render.py tests/generateScript/test_schedule_packages.py -q`
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
- `git diff --check`
- `rg` 检查旧文件名引用：`reasoning_taxonomy.yaml` / `schedule_answer_overrides.yaml` 只剩缺失断言

## 验证或测试结果

- 静态合同 + answer bank：`44 passed in 0.60s`
- 近邻回归：`122 passed in 1.11s`
- benchmark build smoke：通过，生成 `output/workloads/2026-06-29-22-00-09/workload.json`，BenchmarkAuditor `passed: true`。smoke 档仍有 coverage gaps，但没有 validation failure。
- `git diff --check`：通过。

## Review-Diff 结论

- 已修复 review 中发现的单文件长度问题：`test_benchmark_answer_bank.py` 从 618 行降到 441 行，新增 `test_static_data_contracts.py` 为 180 行。
- 当前仍保留内部 `ScheduleOverrideAnswer` / `lookup_schedule_override` 命名，作为兼容 API；文件名已改为 `schedule_answers.yaml`。后续如果要彻底消除 “override” 术语，需要单独迁移 schema / compiler / scheduler / tests。
- `answer_generator.py` 当前 541 行，低于 600 行阈值；新增逻辑仍集中在 answer generation context，不需要拆分。

## 剩余风险或未完成项

- `profile_truth_pack.yaml` 标注为生成文件，本次只手工补了已验证缺口 `p004/p008 pref_setup_gas`。后续大规模内容质量修正应通过生成器重跑并重新审计。
- 剩余重复属于当前 canonical truth 内容本身：preference exact duplicate 11 个，procedural exact duplicate 0 个，schedule slot value duplicate 29 个，reasoning label duplicate 6 个。reasoning label 重复是 label space 分布，schedule 中的亲属/品牌/原因重复多为合理值；不建议手工逐条改。
- 工作区仍有本任务之外的本地改动，例如 `.env`、`data/schedules.json` 删除和草稿文件；本记录不描述这些改动。

## 下一位接手人建议顺序

1. 先读 `data/benchmark/` 当前 5 个 YAML，再读 `tests/evaluation/test_static_data_contracts.py`。
2. 首先运行 `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_answer_bank.py -q`。
3. 如果继续清理术语，优先评估 `ScheduleOverrideAnswer` / `lookup_schedule_override` 是否要迁移为 schedule answer 命名。
4. 如果继续优化内容质量，优先通过 `scripts/benchmark_generate_answers.py` 重生成 `profile_truth_pack.yaml` / `schedule_answers.yaml`，不要手工批量编辑生成内容。
5. 不要把本轮 smoke workload 当作正式 benchmark 数据；它只是验证产物。
