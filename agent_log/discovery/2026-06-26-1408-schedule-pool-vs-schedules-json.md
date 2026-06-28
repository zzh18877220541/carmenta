# schedule_answer_pool 与 schedules.json 关系调研

- 接收到的调研任务：确认 `data/schedule_answer_pool.yaml` 和 `data/schedules.json` 是否会冲突。
- 任务目的：区分两个同名近似数据文件在当前 build/eval 链路中的职责与读取方。
- 最终给到的结果：当前不会冲突；`schedule_answer_pool.yaml` 是当前 benchmark schedule canonical slot 的候选池，`data/schedules.json` 在当前代码中没有读取方，属于旧中文 pipeline 样本/产物。

## 调研范围

- `data/schedule_answer_pool.yaml`
- `data/schedules.json`
- `miletalk/evaluation/workload_build/answer_compiler.py`
- `miletalk/evaluation/workload_build/scheduler.py`
- `miletalk/core/answer_store.py`
- `rg` 搜索 `schedules.json`、`schedule_answer_pool`、`canonical_slots`

## 关键信息与依据

- `schedule_answer_pool.yaml` 文件头明确写明供 `BenchmarkAnswerCompiler` 使用，按 `MemoryTopic.id` 提供候选槽位组合。
- `answer_compiler.py` 的 `_load_schedule_pool()` 只加载 `data/schedule_answer_pool.yaml`；schedule spec 编译时优先读 scheduler 的共享 canonical，其次读 `schedule_answer_overrides.yaml`，最后 fallback 到 `schedule_answer_pool.yaml`。
- `scheduler.py` 在 pre/memory 配对时调用 `pick_schedule_canonical()`，把统一的 `schedule_canonical_slots` 写入两个 schedule 的 `template_context`，确保 setup/recall 使用同一份日程真值。
- 当前 `rg` 结果中，`data/schedules.json` 只出现在文件本身、历史审计文档和 2026-06-12 英文化迁移记录；没有当前运行代码读取它。
- `AnswerStore` 中的 `schedules/` 是运行时答案目录 `base_dir/schedules/{pre_schedule_id}.json`，不是 `data/schedules.json`。
- 2026-06-12 英文化迁移记录已明确提示：`data/schedules.json` 与旧 `output/`、`data/runtime*` 属于中文 pipeline 产物，与英文版结果不可比，只能归档。

## 结论

当前不会冲突：

- `data/schedule_answer_pool.yaml`：当前有效数据源，影响 benchmark workload 的 schedule answer canonical slots。
- `data/schedules.json`：当前无读取方，不参与 answer_generator、scheduler、answer_compiler、runtime 或 reviewer。

## 可借鉴点

- 如果要改当前 benchmark 的日程真值候选，改 `schedule_answer_pool.yaml` 或更优先的 `data/benchmark/schedule_answer_overrides.yaml`。
- 如果要清理旧数据，`data/schedules.json` 可以作为归档/删除候选，但删除前应单独跑一次引用搜索并确认没有外部脚本依赖。

## 风险或不确定项

- `data/schedules.json` 仍在仓库顶层，容易让人误以为它是当前 schedule 数据源。
- 外部未入库脚本如果硬编码读取 `data/schedules.json`，代码搜索无法覆盖；仓库内当前没有此依赖。
