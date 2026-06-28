# Schedule schema pool 与冻结 schedule truth 分层

## 任务概述

- 接收到的任务：用户确认将 `schedule_answer_pool` 改为更轻的 `schedule_pool.yaml`，只保存可生成的 schedule 内容 schema；每个 profile 的具体 schedule 答案由 generator 按明确 slot 生成。
- 最终实现的结果：`schedule_pool.yaml` 只保留 `title`、`description`、`required_slots`；benchmark schedule 真值固定来自 `data/benchmark/schedule_answer_overrides.yaml`，编译和调度不再从 pool 随机兜底。

## 承接关系

- 前序实现记录：[benchmark/frozen workload truth 链收敛](agent_log/updates/2026-06-24-1810-truth-chain-convergence-changelog.md)
- 本次在前序 truth 链基础上补齐 schedule：preference / procedural / reasoning 已经依赖冻结 truth，本次把 schedule 也从候选池 fallback 改为冻结 override，并把 pool 降级为 AnswerGenerator schema 输入。
- 本轮前置调研参考：
  - [answer_generator 写入目标调研](agent_log/discovery/2026-06-26-1404-answer-generator-write-targets.md)
  - [schedule_answer_pool 与 schedules.json 关系](agent_log/discovery/2026-06-26-1408-schedule-pool-vs-schedules-json.md)

## 修改计划

1. 用 `data/schedule_pool.yaml` 替代 `data/schedule_answer_pool.yaml`，只定义每个 schedule topic 的生成 schema。
2. 让 `AnswerGenerator` 把 schema 传给 LLM，并校验 `canonical_slots` 使用 exact required slots。
3. 让 benchmark build-time schedule truth 只来自 `schedule_answer_overrides.yaml`，缺失时 fail-fast。
4. 让 weekday-template pre/memory 配对和 screenwriter 使用显式 slot 字段。
5. 同步最近测试、prompt、Canonical 文档和测试清单。

## 修改内容

- 数据：
  - 删除 `data/schedule_answer_pool.yaml`
  - 新增 `data/schedule_pool.yaml`
  - 迁移 `data/benchmark/schedule_answer_overrides.yaml`，把 `identifier` / `location` / `person` / `note` 改为 schema 对应的显式槽位，如 `flight_number`、`medical_facility`、`appointment_number`、`service_center`
- 生成：
  - `miletalk/evaluation/workload_build/answer_generator.py` 改读 `schedule_pool.yaml`
  - prompt 输入从候选池摘要改为 `Schedule Topic Schemas`
  - `_validate_schedule_answers()` 校验并投影到 schema 的 exact required slot keys
  - `prompts/en/AnswerGenerator/schedule_answer.md` 明确禁止泛化 slot 名，除非 schema 明确要求
- 编译与调度：
  - `miletalk/evaluation/workload_build/answer_compiler.py` 删除 schedule pool loader / picker fallback
  - benchmark profile 的 schedule spec 通过 `schedule_answer_overrides.yaml` 解析，缺失时抛 `BenchmarkTruthMissingError`
  - 新增 `resolve_schedule_canonical_slots()` 供 scheduler 在 pre/memory 配对阶段读取冻结 override
  - `miletalk/evaluation/workload_build/scheduler.py` 对 benchmark profile 写入冻结 canonical slots；非 benchmark 不临时编造 schedule truth
- 渲染：
  - `miletalk/evaluation/workload_build/screenwriter.py` 的 schedule setup 渲染改为投影显式业务 slot，不再依赖 `identifier` / `location` / `note`
- 测试与文档：
  - 更新 `tests/evaluation/test_compiled_workload.py`、`tests/evaluation/test_scheduler_weekday_template.py`、`tests/evaluation/test_benchmark_answer_bank.py`
  - 更新 `tests/generateScript/test_schedule_setup_render.py`、`tests/generateScript/test_schedule_three_times.py`
  - 更新 `tests/README.md`
  - 更新 `docs/ARCHITECTURE.md`、`docs/EVALUATION_SYSTEM.md`

## 验证

- `python -m py_compile miletalk/evaluation/workload_build/answer_generator.py miletalk/evaluation/workload_build/answer_compiler.py miletalk/evaluation/workload_build/scheduler.py miletalk/evaluation/workload_build/screenwriter.py miletalk/evaluation/testchain/answer_specs.py`：通过
- schedule schema integrity 脚本：`pool_topics=10 override_topics=10 slot_error_count=0`
- `PYTHONPATH=. pytest -q tests/generateScript/test_schedule_three_times.py tests/generateScript/test_schedule_setup_render.py tests/evaluation/test_scheduler_weekday_template.py tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py`：`78 passed`
- `PYTHONPATH=. pytest -q tests/generateScript/test_schedule_packages.py tests/generateScript/test_nontest_stage_render.py tests/generateScript/test_test_stage_render.py tests/generateScript/test_stage_highlight.py`：`39 passed`
- `python scripts/run_eval.py benchmark-build --benchmark-profile p001 --profile smoke --audit`：未执行实际 build；脚本提示入口已拆分，应改用 `scripts/benchmark_build.py`
- `python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`：通过，auditor passed
- `python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`：通过，auditor passed，并生成包含显式 schedule slots 的 schedule specs

## review-diff 结论

- 正确性：未发现需要阻断的 schedule schema / override 分层问题；新增校验覆盖了 benchmark override 优先级、缺失 fail-fast、weekday-template 配对和 setup 渲染。
- 文件长度：`answer_compiler.py`、`scheduler.py`、`screenwriter.py`、`test_compiled_workload.py` 超过 600 行，多数为既有职责累积；本次改动只在 schedule truth 解析和渲染局部落点，不建议在本次任务里拆文件。
- 耦合：新增 helper 仍在 `evaluation/workload_build` 内部，scheduler 使用局部 import 读取 compiler helper，没有引入跨层反向依赖。
- 模型：未新增 Pydantic / dataclass / TypedDict 模型；`ScheduleAnswerSpec` 只更新字段说明。
- 冗余与重复：旧 schedule pool loader / picker fallback 已删除；未发现新重复实现。

## 剩余风险

- `docs/TESTING_GUIDE.md` 仍写着 `scripts/run_eval.py benchmark-build` 是入口，但当前脚本实际提示使用 `scripts/benchmark_build.py` 或 `scripts/run_all.py benchmark`。这是既有 CLI 文档不一致，本次未扩展处理。
- 工作区存在多项本任务外的未提交改动，例如 `.env`、topic YAML、builder/time_planner/testcase_allocator、部分 stage render 测试和 `草稿.md`；接手者不要把这些改动误认为本次 schedule schema pool 的全部范围。
- 新的 `schedule_pool.yaml` 只定义 schema；如果后续要重新生成所有 profile 的 schedule overrides，需要走 AnswerGenerator/benchmark-generate-answers 路径并再次跑 schema integrity。

## 下一位接手人建议顺序

1. 先读 `data/schedule_pool.yaml` 和 `data/benchmark/schedule_answer_overrides.yaml`，确认 schema 与 frozen truth 是否仍一一对应。
2. 再读 `miletalk/evaluation/workload_build/answer_generator.py` 的 `_validate_schedule_answers()` 和 `miletalk/evaluation/workload_build/answer_compiler.py` 的 `resolve_schedule_canonical_slots()`。
3. 第一条验证命令建议跑 schema integrity 脚本或 `PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py tests/evaluation/test_scheduler_weekday_template.py`。
4. 不要盲信 `docs/TESTING_GUIDE.md` 里的 `run_eval.py benchmark-build` 命令；当前可用命令是 `python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`。
