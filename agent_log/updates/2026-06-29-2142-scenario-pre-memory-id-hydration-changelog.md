# Scenario Pre-Memory ID Hydration

## 接收到的任务

用户认可将 `scenarios.yaml` 中的 `pre_memories` 改成只写 id 列表，并询问是否可以按该方案实现。

## 最终实现的结果

- `data/scenarios.yaml` 的 `pre_memories` 从 schedule topic 对象列表改成字符串 id 列表。
- `miletalk/registry.py` 新增 hydrate 层：读取 `scenarios.yaml` 后，用 `data/schedule_pool.yaml` 的 `title` / `description` 将 pre_memory id 转成运行时 `ScheduleTopic`。
- `data/schedule_pool.yaml` 的文件头说明更新为 schedule topic catalog + AnswerGenerator schema。
- 新增测试锁定两条约束：
  - scenario pre_memory 只能写 schedule topic id，且 id 集合必须与 `schedule_pool.yaml` key 完全一致。
  - registry hydrate 后，运行时 `SCENARIOS` 中的 pre_memory 仍是 `ScheduleTopic`，并从 `schedule_pool.yaml` 继承 name/description。

## 承接关系

- 前序记录：[2026-06-29-2127 static data MVP field lock](2026-06-29-2127-static-data-mvp-field-lock-changelog.md)
- 本记录补充：前序已把 scenario pre_memory 收敛到最小对象字段；本次进一步把它降为 id-only，由 registry 统一补齐运行时对象。

## 修改的具体内容

- `data/scenarios.yaml`
  - 10 个 schedule memory scenario 的 `pre_memories` 改为 `- <topic_id>`。
- `miletalk/registry.py`
  - 新增 `SCHEDULE_POOL_PATH` / `SCHEDULE_POOL_RAW`。
  - 新增 `_hydrate_pre_memory_ids()` 和 `_build_schedule_topic_dict()`。
  - `SCENARIOS` 加载前先 hydrate，保证 scheduler / allocator / compiler 继续读取 `.id` / `.name` / `.description`。
- `tests/evaluation/test_benchmark_answer_bank.py`
  - 更新 `test_scenarios_yaml_pre_memories_use_schedule_topic_ids`。
  - 新增 `test_registry_hydrates_scenario_pre_memory_ids_from_schedule_pool`。
- `docs/ARCHITECTURE.md`、`docs/EVALUATION_SYSTEM.md`、`tests/README.md`
  - 同步当前 source-of-truth 边界。

## 验证方式

- `PYTHONPATH=. pytest tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_testcase_allocator.py tests/evaluation/test_scheduler_weekday_template.py tests/generateScript/test_schedule_packages.py -q`
- registry probe：确认 `SCENARIOS` 中 hydrated schedule topic ids 与 `SCHEDULE_POOL_RAW` key 完全一致。
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
- `git diff --check`

## 验证或测试结果

- 近邻测试：`72 passed in 0.91s`
- registry probe：10 个 scenario pre_memory ids 与 10 个 schedule_pool ids 完全一致。
- benchmark build smoke：通过，生成 `output/workloads/2026-06-29-21-40-37/workload.json`，BenchmarkAuditor `passed: true`。smoke 档仍有覆盖率 gaps，但没有 validation failure。
- `git diff --check`：通过。

## Review-Diff 结论

- 当前改动没有引入新的跨层依赖；`registry.py` 仍是静态 YAML → runtime model 的边界，hydrate 放在这里合适。
- `schedule_pool.yaml` 的角色从纯 AnswerGenerator schema 扩展为 schedule topic catalog + generator schema；已同步文档和文件头注释。
- `tests/evaluation/test_benchmark_answer_bank.py` 为 531 行，未超过 600 行阈值；本次新增测试仍集中在 benchmark/static data 字段锁。

## 剩余风险或未完成项

- `SCENARIOS_RAW` 保留 YAML 原始形态，因此现在其中的 `pre_memories` 是字符串 id；当前未发现调用方读取 `SCENARIOS_RAW`，正式运行路径使用 hydrated `SCENARIOS`。
- 如果后续希望彻底把 schedule topic catalog 从 generator schema 中拆出，可新增独立 `schedule_topic.yaml`；MVP 阶段没有必要。
- 工作区仍包含前序 preference/reasoning/schedule 相关未提交改动，本记录只描述本次 `pre_memories` id-only 增量。

## 下一位接手人建议顺序

1. 先读 `data/scenarios.yaml` 和 `data/schedule_pool.yaml`，确认 id-only 与 catalog/schema 的关系。
2. 再读 `miletalk/registry.py` 的 `_hydrate_pre_memory_ids()`。
3. 首先运行 `PYTHONPATH=. pytest tests/evaluation/test_benchmark_answer_bank.py -q`。
4. 如果继续收敛 schedule 静态数据，优先评估是否需要把 `schedule_pool.yaml` 拆成 topic catalog 与 generator schema 两层。
5. 不要把本轮 smoke workload 当作正式 benchmark 数据；它只是验证产物。
