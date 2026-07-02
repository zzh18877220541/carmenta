# Short Test Workload Profile

## 接收到的任务

用户要求先构造测试：当前只有 `smoke`、`test`、`production`，需要新增一个 `short-test`，构造 5 session workload，并在这 5 个 session 里尽可能塞入所有记忆类型。

## 最终实现的结果

新增 `short-test` workload profile。它使用 `legacy-flat` 精确生成 5 个 session，包含 1 条 schedule memory 链和 1 条 navigation recall，并通过 compact case packing 在同一个 5-session workload 内物化 schedule / navigation / preference / procedural / avoidance / reasoning 核心 case 类型。

## 承接关系

- 前序任务记录：`agent_log/updates/2026-06-30-1223-avoidance-false-memory-catalog-changelog.md`
- 本记录补充前序 workload build / avoidance catalog 收口后的短测入口：前序保证 avoidance false-memory 可从 data catalog 安全读取，本次把 avoidance 纳入 5-session compact workload 的回归保护。

## 修改的具体内容

- 新增 `tests/evaluation/test_workload_profiles.py`，用 TDD 锁定：
  - `short-test` profile 存在并声明 5-session compact workload；
  - 调度骨架固定生成 5 个 session；
  - allocator 在 5 session 内至少覆盖 schedule / navigation / preference / procedural explicit / avoidance / reasoning。
- `miletalk/configs/pipeline.py` 新增 `short-test` profile 和 `COMPACT_CASE_PACKING` 字段。
- `scripts/_shared.py` 的 `apply_profile()` 同步更新 `SESSION_COUNT` 和 `GAP_RANGE` 兼容别名，避免 `legacy-flat` 继续使用默认 production gap。
- `build_workload()` / `TestCaseAllocator` 增加 `compact_case_packing` 传参；compact 模式放宽安全边界、把 topic setup 压到最早可用槽位，并允许 avoidance 在短 workload 中堆叠。
- `run_all.py`、`build_workload.py`、`benchmark_build.py` 的 help 文案加入 `short-test`，并避免 argparse 把 `short-test` 断行。
- 同步 `tests/README.md`、`docs/CONFIGURATION_GUIDE.md`、`docs/TESTING_GUIDE.md`。

## 验证方式

- TDD 失败确认：
  - `PYTHONPATH=. pytest -q tests/evaluation/test_workload_profiles.py`
- 近邻验证：
  - `PYTHONPATH=. pytest -q tests/cli/test_run_all_cli.py::TestProfileApplication::test_apply_short_test_profile_updates_compatibility_aliases`
  - `PYTHONPATH=. pytest -q tests/cli/test_run_all_cli.py::TestHelpOutput::test_benchmark_profile_default`
  - `PYTHONPATH=. pytest -q tests/cli/test_run_all_cli.py::TestIndividualScriptsHelp::test_build_workload_help tests/cli/test_run_all_cli.py::TestIndividualScriptsHelp::test_benchmark_build_help_includes_schedule_layout`
  - `PYTHONPATH=. pytest -q tests/cli/test_run_all_cli.py tests/evaluation/test_workload_profiles.py tests/evaluation/test_scheduler_weekday_template.py tests/evaluation/test_testcase_allocator.py`
  - `PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py`
- 收尾验证：
  - `PYTHONPATH=. pytest -q tests/cli/test_run_all_cli.py tests/evaluation/test_workload_profiles.py tests/evaluation/test_scheduler_weekday_template.py tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py`

## 验证或测试结果

- 新增 TDD 测试先按预期失败：`short-test` profile 不存在。
- 修复后近邻测试通过：`39 passed`。
- workload round-trip 相关测试通过：`39 passed`。
- 收尾验证通过：`78 passed`。
- 实际短测分配抽查结果：5 sessions；case types 为 `avoidance`、`navigation_recall`、`preference_recall`、`procedural_recall_explicit`、`reasoning`、`schedule_recall`。

## review-diff 结论

- 未发现阻塞性 correctness 问题。
- `miletalk/evaluation/workload_build/testcase_allocator.py` 当前超过 600 行，但本次只增加一个 allocator 策略开关，逻辑仍在 Stage 2 分配职责内；暂不拆分。
- 初版 compact setup 仍按桶分散，存在依赖固定 seed 的风险；已改为 compact 模式全部压到最早可用槽位，使 preference/procedural recall 更稳定。
- 未发现新的反向依赖或重复实现。

## 剩余风险或未完成项

- 本次没有运行 `python scripts/benchmark_build.py --benchmark-profile p001 --profile short-test --audit`，因为该命令会进入 screenwriter/LLM 生成；当前验证覆盖到配置、CLI、scheduler、allocator 和 workload round-trip。
- 5 session 无法实际覆盖所有 lifecycle 变体；当前工程定义锁定为核心 case 类型覆盖，不包含 post-update、second-round 和 procedural implicit。
- 工作区仍有大量前序目录重构和本地未提交改动；不要回滚无关文件。

## 下一位接手人建议顺序

1. 先读 `tests/evaluation/test_workload_profiles.py`、`miletalk/configs/pipeline.py` 的 `short-test` 配置和 `TestCaseAllocator` 的 `compact_case_packing` 分支。
2. 第一条验证命令建议运行：`PYTHONPATH=. pytest -q tests/evaluation/test_workload_profiles.py tests/evaluation/test_testcase_allocator.py`。
3. 如果要做真实 build 验证，再运行：`PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile short-test --audit`，并检查 auditor 是否允许短测 coverage gaps。
4. 不要把 5-session 短测当成 production coverage；它是快速构造和 runtime 开发前的高密度小样本。
