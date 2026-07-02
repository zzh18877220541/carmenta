# Workload Stage Binding Fix

## 接收到的任务

用户跑完整 workload 后发现两个 build 问题：

1. `pre` session 中 schedule 埋点消失，示例 s3 是 `PreSchedule` 但没有 `schedule_setup:`。
2. `procedural_recall_implicit` 被作为普通中段 stage 插入；用户指出 implicit recall 更像 scenario 绑定触发，应该在通勤回家这类场景开头自然发生。

## 最终实现的结果

- `PreSchedule` 在 live/full build 没有 frozen schedule canonical slots 时，也会补插一个保守的 `schedule_setup:` stage，保证 runtime 可以捕获用户现场说出的具体安排。
- `procedural_recall_implicit:` 从普通 test middle pool 中分离，作为 scenario opening stage 生成；对应 session 的第一句就是隐式触发台词。
- benchmark profile 路径仍保留原先 canonical slots 投影，`schedule_setup:` 继续渲染具体地点、时间和业务槽位。
- `docs/PROMPT_ROUTING.md` 与 `tests/README.md` 已同步当前行为。

## 承接关系

- 前序调研：[workload build 前序问题复盘](../discovery/2026-06-29-2311-workload-build-issue-recap.md)
- 前序实现：[Schedule answer 术语迁移](2026-06-29-2306-schedule-answer-terminology-migration-changelog.md)
- 本记录补充：前序已经把 schedule truth source 和术语收口；本次修正 stage 物化层在 live/full build 和 implicit procedural trigger 上的表现。

## 修改的具体内容

- `miletalk/evaluation/workload_build/screenwriter.py`
  - 新增 `_render_live_schedule_setup_stage()`，在无 `schedule_canonical_slots` 且缺少现成 `schedule_setup:` 时补插 live marker。
  - 抽出 `_find_stage_with_prefix()` 复用前缀查找逻辑。
  - 新增 `_is_scenario_opening_test_assignment()`，把 procedural implicit recall 识别为 scenario opening trigger。
  - `_rule_generate_stages()` 增加 `opening_test_descriptions`，这些 stage 在普通开场位置渲染，不参与 middle shuffle。
- `tests/generateScript/test_schedule_setup_render.py`
  - 新增 live/full build 无 canonical slots 时仍补 `schedule_setup:` 的回归测试。
- `tests/generateScript/test_nontest_stage_render.py`
  - 新增 procedural implicit recall 必须成为开场 stage 的回归测试。
- `tests/README.md`
  - 同步新增测试条目。
- `docs/PROMPT_ROUTING.md`
  - 记录 `schedule_setup:` 在 live/full build 中仍必须保留，以及 `procedural_recall_implicit:` 的 scenario-opening 语义。

## 验证方式

- 先写测试并确认现有实现失败：
  - `PYTHONPATH=. pytest tests/generateScript/test_schedule_setup_render.py tests/generateScript/test_nontest_stage_render.py -q`
  - 结果：2 failed, 12 passed，分别命中缺 `schedule_setup:` 和 implicit 不在开场的问题。
- 实现后运行：
  - `python -m py_compile miletalk/evaluation/workload_build/screenwriter.py`
  - `PYTHONPATH=. pytest tests/generateScript/test_schedule_setup_render.py tests/generateScript/test_nontest_stage_render.py -q`
  - `PYTHONPATH=. pytest tests/generateScript/test_schedule_setup_render.py tests/generateScript/test_nontest_stage_render.py tests/generateScript/test_test_stage_render.py tests/generateScript/test_test_stages_assembly.py tests/generateScript/test_schedule_packages.py tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_scheduler_weekday_template.py -q`
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
  - `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`
  - live mini build direct check：`output/workloads/codex-live-stage-check-4/workload.json`
  - `git diff --check`

## 验证或测试结果

- 新增测试 TDD 初跑：2 failed, 12 passed。
- 修复后近邻测试：14 passed。
- 扩大近邻测试：100 passed。
- benchmark smoke audit：通过，输出 `output/workloads/2026-06-29-23-32-46/workload.json`；该输出中 `procedural_recall_implicit:` 位于 s4 第一句。
- benchmark test audit：通过，输出 `output/workloads/2026-06-29-23-34-07/workload.json`；所有 `pre` session 均有 `schedule_setup:`，所有 implicit session 的第一句均为 `procedural_recall_implicit:`。
- live mini build direct check：通过，`PreSchedule` 至少有一个 `schedule_setup:`；本次 mini 配置未必分配出 implicit procedural session。
- `git diff --check`：通过。

## Review-Diff 结论

- 文件长度：`screenwriter.py` 当前 917 行，已超过 600 行阈值；本次只在既有 screenwriter stage 物化职责内增加小型 helper，没有扩大跨模块职责。建议后续单独拆 `stage_rendering.py`，本次不顺手拆。
- 模块耦合：新增逻辑仍在 `evaluation/workload_build` 内部，依赖方向没有变化。
- 模型简化：没有新增 Pydantic/dataclass 模型或 workload 序列化字段。
- 冗余逻辑：`_find_stage_with_prefix()` 替换了本次触达的重复前缀查找；未发现可直接删除的兼容分支。
- 重复实现：live schedule marker 只负责无 frozen truth 的 capture 引导，未重复 `BenchmarkAnswerCompiler` 的 canonical slot 投影。

## 剩余风险或未完成项

- live/full build 的 fallback `schedule_setup:` 只提示用户说出该安排，不包含 per-profile canonical slots；真值仍依赖 runtime capture。
- `coverage_targets.yaml` 仍有 `procedural_recall` 与 `procedural_recall_explicit/implicit` 的命名漂移，benchmark audit 会报告 coverage gap；本任务未处理。
- active docs 中仍存在 `scripts/run_eval.py` 入口漂移问题；本任务只更新 stage 前缀 owner 文档。
- 本次验证产物位于 `output/workloads/2026-06-29-23-32-46/`、`output/workloads/2026-06-29-23-34-07/` 和 `output/workloads/codex-live-stage-check-4/`，只用于验证，不应当作正式 benchmark 数据。

## 下一位接手人建议顺序

1. 先读 `miletalk/evaluation/workload_build/screenwriter.py` 中 `render_schedule_setup_stage()`、`_rule_generate_stages()` 和 `ScreenwriterAgent.generate_script()` 的 stage 分流逻辑。
2. 首先运行 `PYTHONPATH=. pytest tests/generateScript/test_schedule_setup_render.py tests/generateScript/test_nontest_stage_render.py -q`。
3. 若继续修 workload build，优先处理 `coverage_targets.yaml` 的 procedural case type 命名漂移，或推进 stage metadata 迁移。
4. 不要盲信本次生成的 `output/workloads/*` 产物为正式数据；它们只是验证样本。
