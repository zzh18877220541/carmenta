# Remove WorldAgent Side Surfaces

## 接收到的任务

用户确认工具返回值生成可以逐个规则化，但环境描述、`world_fixtures` replay 接线可以直接删除，并且可以移除 `take_picture` 工具。

## 最终实现的结果

- 删除 runtime 环境描述生成路径，不再在 `car_control` / `control_seat` / camera 类工具后调用 WorldKnowledge 生成用户感知描述。
- 从工具 catalog、communication 工具实现、screenwriter 工具短语、procedural answer tool boundary 中移除 `take_picture`。
- 删除 `prompts/en/WorldKnowledge/environment_description.md`、`take_picture.md`、`get_system_status.md`。
- 删除 `WorldKnowledgeAgent` 的 record/replay fixture 状态和相关方法。
- 从 `WorkloadBundle` schema、builder、runtime loader、workload HTML/CLI 报告中移除 `world_fixtures`，并把 `WORKLOAD_FORMAT_VERSION` 提升到 `2.1`。
- 保留 `Turn.environment_description` 和 run HTML 对该字段的渲染，只用于旧 run 展示兼容；当前 runtime 不再生成它。

## 承接关系

- 承接调研：`agent_log/discovery/2026-06-30-2034-world-agent-role-audit.md`
- 前序实现记录：`agent_log/updates/2026-06-30-1958-runtime-iteration-speedups-changelog.md`
- 本记录补充内容：把调研中列出的 WorldAgent 非必要职责实际裁掉，把 WorldAgent 收窄为 legacy tool-result generator。

## 修改计划

1. 先改测试，要求 `take_picture` 不再暴露，WorldKnowledge 不再包含 camera/env prompt。
2. 删除 runtime 环境描述分支和 `take_picture` 工具路径。
3. 删除 `world_fixtures` workload 契约和 runtime replay 接线。
4. 更新测试索引与架构文档。
5. 跑近邻 pytest、py_compile、diff check 和 benchmark smoke build。

## 修改的具体内容

- `miletalk/environment/external_world.py`
  - 移除 `take_picture` / `get_system_status` prompt map。
  - 移除 `environment_description` chain 和 `generate_environment_description()`。
  - 移除 fixture record/replay 状态、`set_replay_fixtures()`、`get_recorded_fixtures()`、`reset_record_mode()`、`set_current_session_id()`。
- `miletalk/environment/tools/communication.py` / `catalog.py`
  - 删除 `take_picture` 工具实现和导出。
- `miletalk/evaluation/runtime/session_runner.py` / `orchestrator.py`
  - 删除环境描述生成调用。
  - 删除 world fixture replay 初始化。
- `miletalk/evaluation/workload.py`
  - 删除 `WorldFixtureEntry`、`SessionWorldFixtures` 和 `WorkloadBundle.world_fixtures`。
  - 将 `world_fixtures` 纳入 legacy top-level fields。
  - `WORKLOAD_FORMAT_VERSION` 从 `2.0` 调整为 `2.1`。
- `miletalk/evaluation/workload_build/builder.py`
  - 不再向 `WorkloadBundle.from_pipeline()` 传 `world_fixtures=[]`。
- `miletalk/presentation/workload_report.py`
  - 删除 workload HTML / CLI summary 中的 World Fixtures 统计和展示。
- `tests/`
  - `test_take_picture_tool_is_not_exposed`
  - `test_world_knowledge_excludes_camera_and_environment_description_generation`
  - `test_load_rejects_world_fixtures_field`
  - 更新 `tests/README.md`。
- `docs/ARCHITECTURE.md`
  - 从冻结 workload 产物列表移除 `WorkloadBundle.world_fixtures`。

## 验证方式与结果

- 先写测试并确认旧实现失败：
  - `tests/core/test_shared_tools_validation.py::test_take_picture_tool_is_not_exposed`
  - `tests/evaluation/test_static_data_contracts.py::test_world_knowledge_excludes_camera_and_environment_description_generation`
  - `tests/evaluation/test_workload_bundle.py` 中 world_fixtures 相关新断言
- 近邻 pytest：
  - `PYTHONPATH=. pytest -q tests/core/test_shared_tools_validation.py tests/evaluation/test_static_data_contracts.py tests/evaluation/test_workload_bundle.py tests/presentation/test_workload_report.py tests/generateScript/test_nontest_stage_render.py tests/generateScript/test_memory_update_pipeline.py`
  - 结果：`98 passed`
- 补充版本变更后回归：
  - `PYTHONPATH=. pytest -q tests/evaluation/test_workload_bundle.py tests/presentation/test_workload_report.py tests/core/test_shared_tools_validation.py tests/evaluation/test_static_data_contracts.py tests/generateScript/test_memory_update_pipeline.py`
  - 结果：`90 passed`
- py_compile：
  - `python -m py_compile miletalk/evaluation/workload.py miletalk/evaluation/workload_build/builder.py miletalk/evaluation/runtime/orchestrator.py miletalk/evaluation/runtime/session_runner.py miletalk/environment/external_world.py miletalk/environment/tools/communication.py miletalk/environment/tools/catalog.py miletalk/presentation/workload_report.py miletalk/core/models.py`
  - 结果：通过
- CLI smoke：
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
  - 结果：通过，生成 `output/workloads/2026-06-30-20-50-35/workload.json`
  - 产物检查：`metadata.format_version == "2.1"`，顶层不含 `world_fixtures`，workload JSON/HTML 不含 `take_picture` / `World Fixtures` / `environment_description`
- `git diff --check`：通过

## review-diff 结论

- 未发现需要追加修复的 correctness 问题。
- `workload_report.py`、`session_runner.py`、`orchestrator.py` 本身超过 600 行，但本轮只删除分支和展示项；拆分这些既有长文件不属于本任务的最小安全变更。
- `Turn.environment_description` 与 run HTML 对该字段的渲染保留为旧 run 兼容；当前 runtime 不再写入。

## 剩余风险或未完成项

- 旧的 `format_version=2.0` workload 不再被当前 loader 接受，需要重新 build。
- WorldAgent 仍保留 `query_traffic`、`get_weather`、`ip_location`、`express_tracking`、`read_latest_message` 这 5 条 LLM-backed 工具结果生成路径，后续应逐个规则化。
- `query_traffic` 当前已有 sandbox route 短路，但显式 road_name fallback 仍可能走 WorldAgent。

## 下一位接手人建议顺序

1. 先读 `miletalk/environment/external_world.py`，确认剩余 5 个 legacy tool-result generator。
2. 再读 `miletalk/environment/tools/navigation.py` 的 `query_traffic`，优先把显式 road_name / 无路线 fallback 也规则化。
3. 首个验证命令建议跑：`PYTHONPATH=. pytest -q tests/core/test_shared_tools_validation.py tests/evaluation/test_static_data_contracts.py`。
4. 若要验证完整导出，跑 `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`，并确认 workload 顶层没有 `world_fixtures`。
