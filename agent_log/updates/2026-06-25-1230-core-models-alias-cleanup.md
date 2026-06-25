# core.models 旧别名清理

## 任务摘要

- 接收到的任务：进入大重构前，单独清理 `miletalk/core/models.py` 里重构遗留的向后兼容别名（注释标为 Phase 4 删除目标）。
- 最终实现的结果：把真实使用别名的 3 个文件迁移到 canonical 类型，删除全部 9 个别名定义，并修正引用旧名的字段注释。

## 承接关系

- 承接调研记录：`agent_log/discovery/2026-06-24-1658-core-and-frozen-workload-redundancy.md` 第 1 项。
- 承接前序实现记录：`agent_log/updates/2026-06-25-1200-low-risk-core-redundancy-cleanup.md`。

## 别名引用核实

删除前用 `rg` 区分真实代码使用 vs 注释引用：

- 真实使用（需先迁移）：
  - `scheduler.py`：import 并用 `MemoryTopic` 做类型注解
  - `test_testcase_allocator.py`：import 并 `MemoryTopic(...)` 实例化
  - `screenwriter.py`：import 7 个 Topic 别名，用于 `Union[...]` 注解
- 仅注释引用（删别名不影响代码）：`resolver.py` / `session_runner.py` / `reviewer.py` / `scheduler.py` docstring / `test_compiled_workload.py` 注释，均在描述"新路径不再依赖旧 XxxSchedule"，保留。
- `answer_store.py` 两处字段注释写成 `# AvoidanceSchedule.id`，像在引用实存类型，已改为 canonical 描述。

## 修改的具体内容

- `miletalk/evaluation/scheduler.py`
  - import `MemoryTopic` → `ScheduleTopic`
  - `create_pre_schedule` 的 `List[MemoryTopic]` → `List[ScheduleTopic]`
- `miletalk/evaluation/agents/screenwriter.py`
  - 删除 import 的 6 个 Recall/Update/Verify Topic 别名，只留 `PreferenceTopic` / `ProceduralTopic`
  - `SelectedTopics.preference_topics` / `procedural_topics` 的 `Union[...]` 注解简化为 `List[PreferenceTopic]` / `List[ProceduralTopic]`
  - 移除不再使用的 `Union` import
- `tests/evaluation/test_testcase_allocator.py`
  - import 与实例化 `MemoryTopic` → `ScheduleTopic`
- `miletalk/core/models.py`
  - 删除 `MemoryTopic` / `PreferenceRecallTopic` / `PreferenceUpdateTopic` / `PreferenceVerifyTopic` / `ProceduralRecallTopic` / `ProceduralUpdateTopic` / `ProceduralVerifyTopic` 别名定义
  - 删除 `AvoidanceSchedule = StandardSchedule` / `PreferenceReasoningSchedule = StandardSchedule`
- `miletalk/core/answer_store.py`
  - 两处字段注释由 `AvoidanceSchedule.id` / `PreferenceReasoningSchedule.id` 改为通用描述

## 验证或测试结果

- import smoke：`models` / `scheduler` / `screenwriter` / `answer_store` 均 OK。
- `rg` 确认别名定义全部删除、无真实代码残留引用。
- `pytest -q tests/evaluation/`：145 passed，仅 `test_benchmark_profile_allocates_only_answer_backed_preferences` 失败（pre-existing，truth pack 再生成导致预期过时）。
- `pytest -q tests/core/`：通过。

## 剩余风险或未完成项

- pre-existing failure（allocator 预期过时）仍待独立修复。
- `.env` 安全问题仍待处理（本次未碰）。
- 注释中描述历史兼容路径的旧名引用（resolver/session_runner/reviewer/scheduler docstring）保留，属文档性内容，无害。

## 下一位接手人建议顺序

1. 验证：`pytest -q tests/evaluation/ tests/core/`。
2. 进入大重构 C（world → workload_build → runtime 渐进迁移，用 re-export）。
3. 重构 C 搬 scheduler/screenwriter 时无需再处理别名（已清）。
