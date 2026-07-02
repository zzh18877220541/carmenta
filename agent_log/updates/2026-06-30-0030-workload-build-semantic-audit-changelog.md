# Workload Build Semantic Audit Fix

## 接收到的任务

用户要求基于新跑的 `benchmark_build --profile test` 继续验证：确认 pre schedule 埋点、procedural implicit stage 绑定、navigation recall 填充、coverage gap、stage location/address 等问题是否仍存在，并持续修改直到 build 产物语义上挑不出明显问题。

## 最终实现的结果

- 最新完整 test build：`output/workloads/2026-06-30-09-59-11/workload.json`。
- 官方 `BenchmarkAuditor` 通过，`total specs: 76`，`target_gaps: {}`。
- 自定义语义审计通过：
  - 所有 `pre` session 都有 `schedule_setup:`。
  - 所有 memory session 都有 `schedule_recall:`。
  - `procedural_recall_implicit:` 都在 session 开场位置。
  - navigation recall 在 build 阶段填好 `destination`、`actual_date`、`actual_time_expression`、`is_ready=True`。
  - navigation `correct=True` 时用户时间等于真实访问时间；`correct=False` 时用户时间和真实访问时间不同，answer spec 记录真实时间。
  - navigation 实际落点 `resolved_destination` 和最后 stage location 必须等于 recall destination。
  - answer spec 数量随随机分配变化；最新 76 条 answer spec 全部挂入 `test_chains`。
  - 用户可见 stage、answer spec、navigation fact 中没有 `random`、占位符、`a previous destination` 或 `the The ...`。
  - 所有 stage 都有 `location` 和坐标；`address: null` 只出现在 waypoint，属于路线中间采样点的合理表现。
- navigation recall 增加 hard guard：如果没有前序 canonical navigation fact 可用，build 直接失败，避免继续生成占位目的地。

## 承接关系

- 前序实现：[Workload Stage Binding Fix](2026-06-29-2335-workload-stage-binding-changelog.md)
- 前序实现：[Coverage Target Procedural Case Type Fix](2026-06-29-2354-coverage-target-procedural-case-type-changelog.md)
- 前序调研：[Workload Test Build Chain Audit](../discovery/2026-06-29-2344-workload-test-build-chain-audit.md)
- 本记录补充：前序分别修了 schedule/procedural stage 绑定和 coverage target 口径；本次把 navigation build-time fill、avoidance 链路、location planner 和最终 workload 语义审计一起收尾。

## 修改的具体内容

- `miletalk/evaluation/workload_build/builder.py`
  - Stage 3 改成先生成非 navigation session，提取 canonical navigation facts，再填充并生成 navigation session。
  - 新增 navigation fact 筛选、时间表达和填充 helper。
  - navigation recall 无法从前序 facts 填充时抛出 `ValueError`。
- `miletalk/evaluation/workload_build/screenwriter.py`
  - temporal conflict memory 场景缺 `schedule_recall:` 时补插带冲突时间的触发句。
  - procedural implicit recall 作为 scenario opening stage 渲染。
  - navigation 英文占位符和双冠词问题已修。
  - `random` / `historical_poi` 不再渲染到用户台词。
- `miletalk/evaluation/workload_build/location_planner.py`
  - `destination: random` 直接落到 sandbox POI，不依赖 LLM。
  - 增加通用目的地 alias，例如 `parcel pickup point`、`car wash`、`stadium`。
  - 命名目的地先做全城 exact-name 搜索，再走周边模糊搜索，避免 `Eastlake Glen` 被更近的 `Eastlake Kindergarten` 抢走。
- `miletalk/evaluation/pipeline/helpers.py`
  - 固定目的地过滤支持英文 Home/Work 等，避免进入 navigation recall 池。
  - route prefill 保留 origin address。
- `miletalk/core/navigation_state.py`
  - route polyline 采样不足时，中间 waypoint 使用兜底坐标。
- `miletalk/evaluation/workload_build/testcase_allocator.py`
  - avoidance assignment 标记为 recall lifecycle，确保进入 `test_chains` 并回填 `answer_spec_id`。
- `miletalk/evaluation/workload_build/scheduler.py`
  - 抽出 `navigation_time_expression_for_link()`，builder 复用同一时间表达逻辑。
- 测试与索引
  - 新增/更新 schedule、navigation、avoidance、location planner、route fallback、coverage target 等回归测试。
  - `tests/README.md` 已同步新增测试条目。
- 文档同步
  - `docs/ARCHITECTURE.md` 记录 workload build 的冻结契约、navigation build-time fill、进入 runtime 前应该信任的 bundle 字段。
  - `docs/AGENT_WORKFLOW.md` 的 workload / benchmark 路由表更新为当前 `workload_build/` 路径。

## 验证方式

- 最新完整 build：
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`
- 官方 auditor：
  - `PYTHONPATH=. python scripts/benchmark_audit.py --workload output/workloads/2026-06-30-09-59-11/workload.json`
- 目标测试：
  - `PYTHONPATH=. pytest tests/generateScript/test_schedule_packages.py tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py tests/core/test_sandbox_map.py -q`
- 单文件回归：
  - `PYTHONPATH=. pytest tests/evaluation/test_compiled_workload.py -q`
  - `PYTHONPATH=. pytest tests/evaluation/test_compiled_workload.py tests/generateScript/test_memory_update_pipeline.py -q`
- 编译检查：
  - `python -m py_compile miletalk/evaluation/workload_build/builder.py`
- diff 检查：
  - `git diff --check`
- 文档路径检查：
  - `rg -n "workload_builder.py|miletalk/evaluation/scheduler.py|miletalk/evaluation/testcase_allocator.py" docs/ARCHITECTURE.md docs/AGENT_WORKFLOW.md docs/CONFIGURATION_GUIDE.md docs/TESTING_GUIDE.md -S`
- 自定义语义审计：
  - 对 `output/workloads/2026-06-30-09-59-11/workload.json` 检查占位符、test chain/spec 连接、navigation readiness、stage location/coordinates、pre/memory 埋点、implicit opening 和 waypoint address。
  - 专门检查 navigation 的 correct True/False 时间语义、answer spec 一致性、真实落点和最后 stage location。

## 验证或测试结果

- 最新 test build：通过，输出 `output/workloads/2026-06-30-09-59-11/`。
- `BenchmarkAuditor`：通过，`total specs: 76`，navigation 2，memory 4，procedural 9。
- 自定义语义审计：`problems 0`。
- navigation 专项审计：`problems 0`，覆盖 `correct=True` 1 条、`correct=False` 1 条。
- 目标测试：`105 passed`。
- 近邻测试：`52 passed`。
- `tests/evaluation/test_compiled_workload.py`：`37 passed`。
- 文档路径检查：无旧 workload build 路径命中。
- `git diff --check`：通过。

## Review-Diff 结论

- 文件长度：`builder.py` 760 行、`screenwriter.py` 957 行、`scheduler.py` 2090 行、`testcase_allocator.py` 1229 行、`answer_compiler.py` 1106 行，均超过 600 行阈值。它们是既有长文件；本次改动仍集中在 workload build 的既有职责内。后续可以单独拆 `navigation_fill.py`、`stage_rendering.py` 或 scheduler 子模块，本次不做大拆分。
- 模块耦合：新增依赖仍在 `evaluation/workload_build`、`evaluation/pipeline`、`core/navigation_state` 的既有方向内，没有引入 presentation 到 evaluation 或 evaluation 到 presentation 的反向依赖。
- 模型简化：没有新增 Pydantic/dataclass 字段；navigation fill 复用现有 `NavigationSchedule` 和 `NavigationFact`。
- 冗余逻辑：navigation 时间表达已抽到 scheduler helper，避免 builder 与 scheduler 维护两套表达映射。未发现可直接删除的兼容分支。
- 重复实现：screenwriter 和 answer compiler 仍各有一个英文 fallback 字符串，但 benchmark build 现在有 hard guard，正常路径不会落到 fallback；不需要为一个保底文案引入新公共常量。

## 剩余风险或未完成项

- 非 temporal 的 schedule recall stage 仍显示为 `schedule_recall: You wake up Mibi`。这是当前 runtime 设计：首轮用户只唤醒，assistant 通过 compiled answer spec 和 confirmed memory 触发提醒。
- JSON 中 `scenario.origin/origin_type: random` 仍会出现，含义是“任意当前位置起点”。对应 stage location 已解析成实际 POI、地址和坐标；它不属于 unresolved destination。
- `script.log` 顺序问题已由后续 `2026-06-30-1013` 非阻塞收尾修复：build 侧延迟写日志，并按 session id 顺序记录。
- 上述长文件仍建议后续单独拆分，本任务没有做结构性重构。

## 下一位接手人建议顺序

1. 先打开最新产物 `output/workloads/2026-06-30-09-59-11/workload.json`，确认 `scripts`、`test_chains`、`answer_specs` 的形态。
2. 优先运行 `PYTHONPATH=. python scripts/benchmark_audit.py --workload output/workloads/2026-06-30-09-59-11/workload.json`。
3. 若继续挑 workload build 语义，先复用本记录里的自定义审计维度；`script.log` 顺序已在后续非阻塞收尾中修复。
4. 不要把本次 `output/workloads/*` 验证样本当作正式 benchmark 数据。
