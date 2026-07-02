# Avoidance False Memory Catalog

## 接收到的任务

用户指出 false memory 池不应该放在 `miletalk/i18n.py`，应该像其它静态数据一样放到 `data/`，并且需要语义冲突检查。

## 最终实现的结果

avoidance false-memory 池已迁到 `data/avoidance_false_memories.yaml`，workload build 从 `miletalk/data_catalog/avoidance.py` 读取；build 分配前会检查静态池与 benchmark truth 无冲突，BenchmarkAuditor 会再检查已冻结 workload 内部无冲突。

## 前续实现工作

承接目录重构后的 canonical 边界：静态数据归 `data/` + `miletalk/data_catalog/`，workload build 只消费 catalog，不再让 `i18n` 承担静态数据职责。

## 承接关系

- 前序任务记录：`agent_log/updates/2026-06-30-1157-remove-compat-facades-changelog.md`
- 本记录补充前序目录清理后的静态数据所有权收口：前序删除旧 facade，本次把 avoidance false-memory 池从 `i18n` 迁入 canonical data catalog，并补齐冲突验证。

## 借鉴的调研成果

沿用 2026-06-30 的目录心智模型：`data_catalog` 管理静态 YAML/JSON、schema 和审计逻辑；`workload_build` 只负责编排和冻结 workload。

## 修改计划

1. 先补测试锁定 false-memory YAML schema、i18n 边界、allocator payload 和 auditor 冲突检查。
2. 新增 data catalog loader 和确定性语义冲突检查。
3. 迁移 allocator / scheduler 使用点，删除 `i18n` 中的 false-memory 池。
4. 把 false-memory ID 冻结进 `AvoidanceAnswerSpec`，便于产物追溯。
5. 更新 canonical 架构文档、测试索引和本任务记录。

## 修改的具体内容

- 新增 `data/avoidance_false_memories.yaml`，包含 schedule / preference / navigation 三类 false memory，每条都有 `id`、`description`、`conflict_terms` 和 `expected_behavior`。
- 新增 `miletalk/data_catalog/avoidance.py`：
  - 加载并校验 false-memory 池；
  - 收集 benchmark truth pack、reasoning evidence、benchmark profile 和 workload answer specs/navigation facts；
  - 用短语匹配 + 归一化 token overlap 做确定性冲突检查；
  - 提供 payload 到 catalog entry 的反查。
- `miletalk/i18n.py` 删除 `false_memories`。
- `TestCaseAllocator` 和旧 scheduler avoidance planner 改为从 `get_false_memories(validate_conflicts=True)` 读取，并写入 `false_memory_id`。
- `AvoidanceAnswerSpec` 新增可选 `false_memory_id`，`BenchmarkAnswerCompiler` 从 payload 传递该字段。
- `BenchmarkAuditor` 新增 `avoidance_false_memory_conflict` hard validation，检查 avoidance spec 与同 workload 的真实 spec / navigation fact 不冲突。
- `docs/ARCHITECTURE.md` 记录 `data/avoidance_false_memories.yaml` 是 C7 false-memory pool 的 source of truth。
- `tests/README.md` 同步新增/修改测试条目。

## 验证方式

- TDD 失败确认：
  - `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_testcase_allocator.py -q`
- 近邻测试：
  - `PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_testcase_allocator.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_compiled_workload.py -q`
- 端到端 build：
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`
- 全量测试：
  - `PYTHONPATH=. pytest -q`
- 静态检查：
  - `git diff --check`
  - `py_compile` touched Python files
  - `rg` 扫描旧 `i18n false_memories` 入口

## 验证或测试结果

- TDD 失败符合预期：缺 data 文件、缺 loader、`i18n` 仍持有池子、allocator payload 缺 ID。
- 近邻测试通过：`88 passed`。
- benchmark smoke build 通过，auditor `passed: ✅`。
- benchmark test build 通过，auditor `passed: ✅`，`total specs: 75`，包含 `avoidance: 3`。
- 最新 test workload：`output/workloads/2026-06-30-12-22-51/workload.json`。
  - 3 个 `AvoidanceAnswerSpec` 都带 `false_memory_id`。
  - 对该 workload 的 specs/navigation facts 二次冲突检查结果为 `workload_conflicts 0`。
- 静态 false-memory 池对 927 条 benchmark truth 文本冲突数为 `0`。
- 全量 pytest 通过：`399 passed`。
- `git diff --check` 和 `py_compile` 通过。

## review-diff 结论

- 未发现阻塞性 correctness 问题。
- `miletalk/data_catalog/auditor.py` 当前 619 行，略高于 600 行阈值；本次只增加了 avoidance hard validation，仍与 auditor 职责一致，暂不拆分。
- `miletalk/data_catalog/avoidance.py` 是新的 catalog 专属模块，未发现与现有 helper 的重复实现。
- 依赖方向保持 `data_catalog` 消费静态数据与 evaluation case specs，workload build 只调用 catalog API，没有引入反向依赖。

## 剩余风险或未完成项

- 语义冲突检查是确定性规则，不调用 LLM；它覆盖短语、显式 conflict terms 和归一化 token overlap。更宽泛的常识矛盾仍依赖人工维护 false-memory catalog 的 `conflict_terms`。
- `.env`、`草稿.md` 和前序目录重构的大量本地改动未触碰。

## 下一位接手人建议顺序

1. 先读本记录、`docs/ARCHITECTURE.md` 的 Source of Truth 表，以及 `miletalk/data_catalog/avoidance.py`。
2. 第一条验证命令建议运行：`PYTHONPATH=. pytest tests/evaluation/test_static_data_contracts.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_compiled_workload.py -q`。
3. 如果继续 runtime 开发，优先信任 `WorkloadBundle.answer_specs` 中的 `AvoidanceAnswerSpec.false_memory_id` 和 `false_memory_description`；不要从 `i18n` 或旧 schedule 字段找 false-memory 池。
4. 最新可参考产物是 `output/workloads/2026-06-30-12-22-51/workload.json`，但它是本地验证产物，不应当当成长期 golden fixture。
5. 工作区仍包含前序目录重构和真实生成的大量未提交改动；不要回滚无关文件。
