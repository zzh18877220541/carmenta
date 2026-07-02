# Short Test Real Product Review

## 接收到的任务

用户要求基于新增的 `short-test` 生成真实 workload 产物，检查生成内容质量，并判断需要修改的地方。

## 最终实现的结果

重新生成并审查 `short-test` benchmark workload，修复真实产物中暴露的 navigation 测试描述式文案、过早 avoidance 分配，以及部分随机骨架下 `procedural_update` 被挤掉的问题。最终产物为 `output/workloads/2026-06-30-16-03-54/workload.json`，BenchmarkAuditor 通过，包含 5 个 session、10 条 test chain、21 个 answer spec、3 条 navigation fact。

## 承接关系

- 前序任务记录：`agent_log/updates/2026-06-30-1525-short-test-profile-changelog.md`
- 本记录补充前序 `short-test` profile 的真实产物验证和质量修正；前序主要完成 profile/allocator 接线，本次针对生成结果本身做审查和回归保护。

## 修改的具体内容

- `miletalk/evaluation/workload_build/screenwriter.py`
  - navigation recall 场景改为直接渲染真实用户请求：`Please take me to ...`
  - 避免把 `The user asks...`、`assistant navigates...` 这类测试说明泄漏到 workload stage。
- `data/scenarios.yaml`
  - `scene_navigation_recall.description` 改成用户话术模板，避免静态数据本身保留 meta 描述。
- `miletalk/evaluation/workload_build/testcase_allocator.py`
  - compact short workload 下 avoidance 优先放到后段 session。
  - compact procedural explicit recall 不再占用最后一格，必要时允许选较早 linked scenario，从而给 `procedural_update` 留出 session。
- `tests/generateScript/test_schedule_packages.py`
  - 增加 navigation 用户话术渲染回归测试。
- `tests/evaluation/test_workload_profiles.py`
  - 增加 short-test avoidance 不早于第 4 个 session 的回归测试。
- `tests/evaluation/test_testcase_allocator.py`
  - 增加 compact procedural recall 必须给 update 留空间的回归测试。
- `tests/evaluation/test_static_data_contracts.py`
  - 增加 navigation 静态场景描述用户话术合同。
- `tests/README.md`
  - 同步新增测试条目。

## 真实产物审查结果

- 最终产物：`output/workloads/2026-06-30-16-03-54/workload.json`
- Auditor：`passed=True`，`validation_error_count=0`，`target_gaps={}`，`warnings=[]`
- Case 覆盖：
  - `schedule_recall`
  - `navigation_recall`
  - `preference_recall`
  - `procedural_recall_explicit`
  - `procedural_recall_implicit`
  - `procedural_update`
  - `avoidance`
  - `reasoning` × 3
- 内容质量：
  - navigation opening 已是用户话术，不再出现测试说明式句子。
  - avoidance 已放在后段 session，本次产物落在 s5。
  - `procedural_update` 保留在 s5。
  - s3/s5 仍较密，这是 5-session 短测为了覆盖多类记忆的预期取舍；不适合作为 production 分布策略。

## 验证方式

- TDD 失败确认：
  - `PYTHONPATH=. pytest -q tests/generateScript/test_schedule_packages.py::test_build_navigation_scenario_renders_user_facing_request`
  - `PYTHONPATH=. pytest -q tests/evaluation/test_workload_profiles.py::test_short_test_allocator_places_avoidance_late_enough`
  - `PYTHONPATH=. pytest -q tests/evaluation/test_static_data_contracts.py::test_navigation_recall_scenario_description_is_user_facing_template`
  - `PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py::TestProceduralImplicitAllocation::test_compact_procedural_explicit_recall_leaves_room_for_update`
- 真实生成：
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile short-test --audit`
- 收尾验证：
  - `python -m py_compile miletalk/evaluation/workload_build/screenwriter.py miletalk/evaluation/workload_build/testcase_allocator.py`
  - `git diff --check`
  - `PYTHONPATH=. pytest -q tests/cli/test_run_all_cli.py tests/evaluation/test_workload_profiles.py tests/evaluation/test_scheduler_weekday_template.py tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py tests/generateScript/test_schedule_packages.py tests/evaluation/test_static_data_contracts.py`

## 验证或测试结果

- `py_compile` 通过。
- `git diff --check` 通过。
- 近邻 pytest 通过：`116 passed`。
- `benchmark_build.py --benchmark-profile p001 --profile short-test --audit` 通过，最终产物目录：`output/workloads/2026-06-30-16-03-54/`。

## review-diff 结论

- 未发现阻塞性 correctness、耦合、模型重复或重复实现问题。
- `screenwriter.py` 与 `testcase_allocator.py` 均超过 600 行，但本次改动保持在既有职责内：一个是 stage 文案渲染，一个是 Stage 2 分配策略。建议后续做专门拆分，不在本次真实产物修正中扩大范围。
- 新增逻辑没有引入新的反向依赖；仍保持 `evaluation/workload_build` 读取 `data_catalog` 和 `evaluation/cases`。

## 剩余风险或未完成项

- `short-test` 是高密度 runtime 开发样本，不代表正式评测分布。
- 5 个 session 内无法同时容纳 post-update recall / second-round update 等更长生命周期变体。
- 真实生成没有固定 CLI seed，后续每次输出的具体 scenario/topic 会不同；应以测试和 auditor 覆盖为准，不要盲信某一个历史输出的具体 stage 分布。
- 工作区仍包含大量前序目录重构和静态数据改动；不要回滚与本任务无关的文件。

## 下一位接手人建议顺序

1. 先读 `miletalk/configs/pipeline.py` 的 `short-test` profile、`miletalk/evaluation/workload_build/testcase_allocator.py` 的 compact 分支，以及本记录的真实产物审查结果。
2. 第一条验证命令建议运行：`PYTHONPATH=. pytest -q tests/evaluation/test_workload_profiles.py tests/evaluation/test_testcase_allocator.py`。
3. 如需确认端到端产物，运行：`PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile short-test --audit`。
4. 未解决项是 runtime replay 尚未开始；`short-test` 只保证 build 侧可以生成高密度小样本。
