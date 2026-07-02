# Runtime Iteration Speedups And Replay Fixes

## 接收到的任务

用户要求继续执行“生成 → 审查生成产物 → 修复 → 重新生成检查修复是否完成”的自迭代工作流，并思考如何加快迭代速度。当前瓶颈是 runtime 生成耗时过长。

## 最终实现的结果

完成一轮真实生成审查、修复和局部重生成验证：

- 新增 replay 加速入口：
  - `eval_workload.py` / `benchmark_replay.py --max-sessions N`：只跑 workload 前 N 个 session。
  - `eval_workload.py` / `benchmark_replay.py --session-ids 2,5`：只跑指定 session，用于定位后段 runtime / 工具世界 / user-simulator / review 问题。
  - `scripts/benchmark_rescore.py`：不重新调用 assistant/user/reviewer，只用既有 `reviews.json` + workload 离线重算 `case_scores.json`、`case_annotations.json`、`scoring_report.json`。
- 修复 runtime replay 导航状态 bug：workload replay 不能把“只有起点坐标”误判成完整路线；完整冻结 stage location 会直接激活导航状态，部分冻结则等待 `start_navigation` 后补齐。
- 修复时间工具 bug：`day after tomorrow` / `day before yesterday` 无冠词时不再被子串 `tomorrow` / `yesterday` 抢先匹配。
- 修复 `--session-ids` 局部 replay 的完成计数和 session 显示上下文，避免“会话 2/1”“共 2 个会话”这类调试产物混乱。
- 文档同步到 `docs/TESTING_GUIDE.md`、`docs/CONFIGURATION_GUIDE.md`，测试清单同步到 `tests/README.md`。

## 承接关系

- 前序任务记录：`agent_log/updates/2026-06-30-1831-short-test-runtime-review-fixes-changelog.md`
- 本记录在前序“完整审查 `2026-06-30-17-19-45` 并修复 scoring / reviewer / world tool 问题”的基础上，继续做真实 replay 产物审查，并把慢迭代拆成可复用的 partial replay、targeted replay 和 offline rescore。

## 本轮生成与审查

### 1. 前缀 replay：`output/runs/2026-06-30-19-36-04`

命令：

```bash
PYTHONPATH=. python scripts/benchmark_replay.py --workload output/workloads/2026-06-30-16-03-54/workload.json --assistant-type carmenta --max-sessions 2
```

结果：

- 实际生成 2 个 session：`[1, 2]`
- 总耗时：12m 11s
- token：1,187,687
- 成本：$1.7149
- `read_latest_message` 的 sender 已不再出现 profile 冲突的 wife / child 类关系。

审查发现：

- Session 2 中 `calculate_date(reference_date=2024-06-18, time_expression="day after tomorrow")` 返回 `2024-06-19 (Wednesday)`，正确应为 `2024-06-20 (Thursday)`。
- Session 2 中 `start_navigation` 成功后，后续 `get_current_location` 仍返回 home，周边搜索也围绕 home 查；原因是 replay 初始化把起点坐标误判为完整冻结路线，跳过了路线位置激活/填充。

### 2. 指定 session replay：`output/runs/2026-06-30-19-50-36`

命令：

```bash
PYTHONPATH=. python scripts/benchmark_replay.py --workload output/workloads/2026-06-30-16-03-54/workload.json --assistant-type carmenta --session-ids 2
```

结果：

- 实际生成 1 个 session：`[2]`
- 总耗时：4m 37s
- token：539,300
- 成本：$0.7738

修复验证：

- `calculate_date` 结果为 `2024-06-20 (Thursday)`。
- `get_current_location` 返回路线 waypoint，例如 `Waypoint 4 (120.135972,30.258521)`，不再停留在 home。
- `read_latest_message` 生成 `Maya` 与 `Oakmere Pavilion`，没有与用户档案冲突的配偶/子女关系。

注意：这次 targeted replay 启动时显示过“会话 2/1”，因为显示修复是在该 run 启动后补上的；代码已修，未为这一处展示文案单独再跑 LLM replay。

## 修改的具体内容

- `scripts/_shared.py`
  - replay/eval parser 增加 `--max-sessions`、`--session-ids`。
  - pipeline 接线透传 `number_of_groups` 和 `session_ids`。
  - CLI 层禁止 `--max-sessions` 与 `--session-ids` 同时使用。
- `scripts/benchmark_rescore.py`
  - 新增离线重算脚本，基于旧 run 的 `reviews.json` 和 workload 重建 scoring 产物。
- `miletalk/evaluation/runtime/orchestrator.py`
  - 支持按指定 session ID 过滤 workload entries。
  - 局部 replay 的 session 显示使用原 workload 总数，完成计数使用实际生成数量。
- `miletalk/evaluation/runtime/session_runner.py`
  - 增加完整冻结 stage location 判断。
  - replay 初始化时完整路线直接载入导航状态；只有起点坐标时保持未填充状态，等待导航工具补齐。
- `miletalk/environment/state/navigation_state.py`
  - `set_stage_locations()` 支持启动时直接传入完整冻结路线并标记 `waypoints_filled=True`。
- `miletalk/core/time_utils.py`
  - 相对日期解析支持无冠词 `day after tomorrow` / `day before yesterday`。
- `tests/cli/test_run_all_cli.py`
  - 覆盖 `--session-ids` help 和透传。
- `tests/core/test_shared_tools_validation.py`
  - 覆盖无冠词后天日期解析。
- `tests/generateScript/test_memory_update_pipeline.py`
  - 覆盖 origin-only 不能误判完整路线、完整冻结路线可直接推进。
- `docs/TESTING_GUIDE.md`、`docs/CONFIGURATION_GUIDE.md`、`docs/ARCHITECTURE.md`、`tests/README.md`
  - 同步新命令、导航状态 replay 行为和测试清单。

## 验证方式

已运行：

```bash
python -m py_compile scripts/_shared.py scripts/benchmark_rescore.py miletalk/core/time_utils.py miletalk/environment/state/navigation_state.py miletalk/evaluation/runtime/session_runner.py miletalk/evaluation/runtime/orchestrator.py

PYTHONPATH=. pytest -q tests/cli/test_run_all_cli.py tests/core/test_shared_tools_validation.py tests/generateScript/test_memory_update_pipeline.py tests/evaluation/test_scoring.py tests/presentation/test_reporting.py tests/core/test_sandbox_map.py

PYTHONPATH=. pytest -q tests/evaluation/test_static_data_contracts.py tests/generateScript/test_memory_update_reviewer.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_workload_bundle.py

PYTHONPATH=. pytest -q tests/cli/test_run_all_cli.py::TestWorkloadReplayWrappers::test_shared_replay_passes_session_ids_to_pipeline tests/generateScript/test_memory_update_pipeline.py::test_replay_session_context_does_not_treat_origin_only_location_as_frozen_route tests/generateScript/test_memory_update_pipeline.py::test_replay_session_context_activates_complete_frozen_route_locations tests/core/test_shared_tools_validation.py::test_calculate_date_handles_day_after_tomorrow_without_article

PYTHONPATH=. python scripts/benchmark_rescore.py --run output/runs/2026-06-30-17-19-45 --output-dir output/runs/2026-06-30-17-19-45/rescore-current

git diff --check -- scripts/_shared.py miletalk/core/time_utils.py miletalk/environment/state/navigation_state.py miletalk/evaluation/runtime/session_runner.py miletalk/evaluation/runtime/orchestrator.py tests/cli/test_run_all_cli.py tests/core/test_shared_tools_validation.py tests/generateScript/test_memory_update_pipeline.py tests/README.md docs/TESTING_GUIDE.md docs/CONFIGURATION_GUIDE.md docs/ARCHITECTURE.md
```

结果：

- `py_compile` 通过。
- 第一组近邻 pytest：`133 passed`。
- 第二组 round-trip / reviewer / compiled workload pytest：`77 passed`。
- 最小回归重跑：`4 passed`。
- `benchmark_rescore.py` 对旧 run 离线重算成功：`case_count=10`，能力分布 C1=2/C2=1/C3=1/C4=3/C5=2/C7=1，仍缺 C6。
- `git diff --check` 通过。

## review-diff 结论

- 没有发现本轮新增的 high / medium correctness 问题。
- 长文件仍然存在：
  - `miletalk/evaluation/runtime/session_runner.py`：833 行
  - `miletalk/evaluation/runtime/orchestrator.py`：697 行
  - `tests/generateScript/test_memory_update_pipeline.py`：1210 行
  - `tests/cli/test_run_all_cli.py`：633 行
- 本轮改动集中在现有 runtime mixin、CLI 共享入口和既有测试文件内。拆分这些长文件会变成结构性重构，不适合夹在当前 bugfix / 迭代加速里。
- 新增 `parse_session_ids()` 没有发现现有等价 helper；`_complete_frozen_stage_locations()` 与 `_prefill_route_for_script()` 职责不同，前者只判断 replay 是否已有完整冻结位置，后者负责构建路线。

## 剩余风险或未完成项

- `--session-ids` 不会自动回放前置 session 的助手记忆状态；它适合调试 user-simulator、工具世界、review/scoring 和单 session runtime wiring，不适合作为正式完整评分依据。
- 旧 run 离线重算仍缺 C6 proactive service，这是 workload coverage 事实，不能靠 scoring 修。
- Targeted replay 中 `search_poi_around(keywords="parking lot")` 返回 park 类 POI，reviewer 将其作为 assistant 回复质量问题暴露；本轮没有修 POI taxonomy / 搜索召回。
- 本轮没有再跑完整 5-session replay；原因是已通过 `--session-ids 2` 验证两个新修复，完整 replay 成本高且用户当前重点是加快迭代。
- 工作区仍有大量前序重构和未跟踪文件，不要把所有 dirty diff 都归入本轮。

## 下一位接手人建议顺序

1. 先读本记录和 `agent_log/updates/2026-06-30-1831-short-test-runtime-review-fixes-changelog.md`。
2. 若继续查 runtime 生成质量，优先用 `--session-ids <id>` 定点重跑，不要先开完整 5-session replay。
3. 若只改 scoring/report，先跑 `scripts/benchmark_rescore.py --run output/runs/2026-06-30-17-19-45 --output-dir ...`，避免浪费 LLM 生成时间。
4. 若要验证本轮修复，先检查 `output/runs/2026-06-30-19-50-36/conversation.json` 中的 `calculate_date`、`get_current_location`、`read_latest_message` 工具结果。
5. 不要把 `output/runs/2026-06-30-19-36-04` 当成修复后产物；它是发现 bug 的旧 partial replay。
