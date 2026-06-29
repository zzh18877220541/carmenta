# Static Data MVP Field Lock

## 接收到的任务

用户要求对 `procedural_topic.yaml`、`schedule_pool.yaml`、`topics.yaml`、`scenarios.yaml` 做和刚刚对 preference 一样的静态数据收口：理解字段使用方式，删除冗余字段，锁定 MVP 字段边界，并让使用逻辑与内容一致。

## 最终实现的结果

- `data/procedural_topic.yaml` 删除显式 `topic_type` / `update_mode`，recall 子项只保留 `id` 和 `user_line`。
- `data/topics.yaml` 删除每条 general topic 的显式 `topic_type: general`，类型由 `GeneralTopic` 默认值提供。
- `data/scenarios.yaml` 删除 `pre_memories` 中的显式 `topic_type: schedule`，类型由 `ScheduleTopic` 默认值提供。
- `data/schedule_pool.yaml` 保持现有内容，只用测试锁定 `title` / `description` / `required_slots` 三个 generator schema 字段。
- procedural stage 渲染和 preference 对齐：setup / recall / update 缺 `topic.user_line` 时 fail-fast，不再使用 name fallback 台词。

## 承接关系

- 前序记录：[2026-06-29-2056 preference topic MVP cleanup](2026-06-29-2056-preference-topic-mvp-cleanup-changelog.md)
- 本记录补充：前序已收敛 preference/reasoning；本次继续把 procedural、general topics、scenario pre-memory 和 schedule pool 的静态字段边界锁住。

## 修改计划

1. 为四类静态文件补字段锁测试。
2. 收紧 procedural/topic/scenario YAML 内容。
3. 删除 procedural stage 的 name fallback，改为 `user_line` 必填。
4. 更新 `tests/README.md` 与 canonical 文档。
5. 跑近邻测试、benchmark smoke、diff 检查并做 review-diff。

## 修改的具体内容

- `data/procedural_topic.yaml`
  - 顶层保留 `id` / `name` / `description` / `user_line` / `update_user_line` / `linked_scenario_ids` / `linked_recall_topic`。
  - `linked_recall_topic` 子项只保留 `id` / `user_line`，顺序固定为 explicit → implicit。
- `data/topics.yaml`
  - 每条 general topic 只保留 `id` / `name` / `description`。
- `data/scenarios.yaml`
  - `pre_memories` 只保留 schedule topic 的 `id` / `name` / `description`。
- `miletalk/evaluation/workload_build/screenwriter.py`
  - procedural setup/update/explicit recall/implicit recall 统一调用 `_required_user_line()`。
- `miletalk/evaluation/testchain/topic_lifecycle.py`
  - procedural explicit/implicit recall 从 `PROCEDURAL_CHAIN_BLUEPRINTS` 派生；旧内存对象的 `linked_recall_topic` 分支保留并标注为兼容路径。
- `miletalk/core/models.py`
  - 更新 `user_line` / `update_user_line` 注释，去掉旧 name fallback 描述。
- `tests/evaluation/test_benchmark_answer_bank.py`
  - 新增 procedural/general topics/scenario pre-memory/schedule pool 字段锁测试。
- `tests/generateScript/test_test_stage_render.py`
  - procedural fallback 测试改为缺 `user_line` fail-fast。
- `docs/ARCHITECTURE.md`、`docs/EVALUATION_SYSTEM.md`
  - 同步静态蓝图和 frozen truth 的边界说明。
- `tests/README.md`
  - 同步新增和改名后的测试条目。

## 验证方式

- `PYTHONPATH=. pytest tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_testcase_allocator.py tests/generateScript/test_test_stage_render.py tests/generateScript/test_test_stages_assembly.py tests/generateScript/test_memory_update_models.py tests/generateScript/test_schedule_packages.py -q`
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
- `PYTHONPATH=. pytest tests/evaluation/test_testcase_allocator.py tests/generateScript/test_test_stage_render.py -q`
- `git diff --check`
- registry probe：确认 `TOPICS=37`、`SCENARIOS=30`、`PROCEDURAL_TOPICS=4`、`PROCEDURAL_CHAIN_BLUEPRINTS=4`，每个 procedural explicit/implicit recall 都有 `user_line`。

## 验证或测试结果

- 近邻测试：`123 passed in 0.86s`
- 补充回归：`30 passed in 0.27s`
- benchmark build smoke：通过，生成 `output/workloads/2026-06-29-21-26-26/workload.json`，BenchmarkAuditor `passed: true`。smoke 档仍有覆盖率 gaps，但没有 validation failure。
- `git diff --check`：通过。

## Review-Diff 结论

- 已修复 `screenwriter.py` 中与当前 fail-fast 逻辑不一致的旧 docstring。
- `screenwriter.py` 仍为 845 行，超过 600 行阈值；本次只改其中 stage render 分支，没有新增跨层依赖。后续若继续扩展 stage 规则，建议把测试 stage render helper 抽到独立模块。
- `topic_lifecycle.py` 中旧 `linked_recall_topic` 读取分支属于兼容路径；已添加注释说明新 YAML 走 chain blueprint。当前不删除，避免影响旧内存对象或历史 workload 夹具。

## 剩余风险或未完成项

- `answer_compiler.py` 仍保留非 benchmark/live debug 的 topic fallback 说明与兼容逻辑；本轮只清理静态蓝图和 stage 台词 fallback。
- 工作区已有多项前序未提交改动，包含 preference/reasoning、schedule override/POI、`.env`、`conditions.yaml` 与草稿文件；本记录只描述本次 static data field lock 相关增量。
- `docs/TESTING_GUIDE.md` 仍把 `run_eval.py benchmark-build` 写作统一入口，实际本轮按当前可用入口使用 `scripts/benchmark_build.py`。

## 下一位接手人建议顺序

1. 先读 `data/procedural_topic.yaml`、`data/topics.yaml`、`data/scenarios.yaml`、`data/schedule_pool.yaml` 和 `tests/evaluation/test_benchmark_answer_bank.py` 的字段锁测试。
2. 再读 `miletalk/registry.py` 的 `_split_topic_yaml()`，确认 YAML 字段如何拆成 domain topic 与 chain blueprint。
3. 首先运行 `PYTHONPATH=. pytest tests/evaluation/test_benchmark_answer_bank.py tests/generateScript/test_test_stage_render.py -q`。
4. 如果继续删兼容逻辑，优先审旧 workload replay、`topic_lifecycle.py` 的 legacy `linked_recall_topic` 分支和 `answer_compiler.py` 的 live/debug fallback。
5. 不要把本轮输出的 smoke workload 当作正式 benchmark 数据；它只是验证产物。
