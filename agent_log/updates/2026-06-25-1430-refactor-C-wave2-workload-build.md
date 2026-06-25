# 大重构 C 波 2：workload_build 包提取

## 任务摘要

- 接收到的任务：执行大重构 C 的波 2——把 build 阶段逻辑从散落的 evaluation/ 各处集中到新包 `miletalk/evaluation/workload_build/`。
- 最终实现的结果：9 个 build 模块迁入 workload_build，所有调用方切换到新路径，shim 删除，`agents/` 按阶段拆分（build agent 移出），全量 336 测试通过。

## 承接关系

- 承接计划：`agent_log/discovery/2026-06-25-1300-big-refactor-C-plan.md`（波 2）。
- 承接前序：`agent_log/updates/2026-06-25-1330-refactor-C-wave1-world.md`。

## agents/ 拆分决策（用户确认）

按阶段彻底拆开 `agents/`。本波只迁 build 阶段的 4 个 agent（screenwriter/location_planner/profile_generator/answer_generator）。`user.py`/`director.py` 留波 3，`reviewer.py` 留波 4，`world_knowledge.py`/`scenario_validator.py` 暂留 agents/（build 辅助，后续归位）。

## 迁移内容（9 个模块 → workload_build/）

| 原路径 | 新路径 |
|--------|--------|
| `evaluation/workload_builder.py` | `workload_build/builder.py`（改名） |
| `evaluation/scheduler.py` | `workload_build/scheduler.py` |
| `evaluation/testcase_allocator.py` | `workload_build/testcase_allocator.py` |
| `evaluation/agents/screenwriter.py` | `workload_build/screenwriter.py` |
| `evaluation/agents/location_planner.py` | `workload_build/location_planner.py` |
| `evaluation/agents/profile_generator.py` | `workload_build/profile_generator.py` |
| `evaluation/agents/answer_generator.py` | `workload_build/answer_generator.py` |
| `evaluation/benchmark/time_planner.py` | `workload_build/time_planner.py` |
| `evaluation/testchain/answer_compiler.py` | `workload_build/answer_compiler.py` |

## 子批次（4 commit）

- 批 A `<2A>`：建包 + 迁 3 个低耦合叶子（answer_generator/time_planner/testcase_allocator）+ shim。
- 批 B `<2B>`：迁 screenwriter/location_planner/profile_generator/scheduler/answer_compiler/builder + shim，更新它们对彼此的内部 import。
- 批 C `4b28ed4`：切换 20 个文件的调用方 import 到 `workload_build.*`（含 scripts 动态 import 的字符串模块名）。
- 批 D `<2D>`：删 9 个 shim，拆 `agents/__init__`（移出 screenwriter/profile_generator）、`testchain/__init__`（移出 answer_compiler）、`evaluation/__init__`（scheduler lazy loader 改新路径）。

## 关键教训

- **`from x import *` 不 re-export 下划线名**。`test_schedule_packages` / `test_topic_manager_update_state` 通过模块属性访问 screenwriter 私有函数（`_validate_prefixed_stage_contract` 等），shim 救不了，必须把这类测试直接 repoint 到 canonical 新路径。批 B 已处理。
- `orchestrator`/`session_runner` 的 `from evaluation.agents import (...)` 导入的是 reviewer/world_knowledge（非 build），不受本波影响，未动。
- 删 shim 前用 `rg` 确认三个 `__init__` 导出的 build 名字无任何外部经包调用方（全为空），才安全清理。

## 验证或测试结果

- 每批后均做 import identity 校验（新旧路径同一对象）。
- 批 A：`tests/evaluation/ + tests/generateScript/` 204 passed。
- 批 B/C/D：`pytest tests/` 全量 336 passed, 0 failed。

## 剩余风险或未完成项

- `.env` 安全问题仍待处理（全程未碰）。
- `agents/` 目录仍含 user/director/reviewer/world_knowledge/scenario_validator，将在波 3（runtime）、波 4（review）继续按阶段归位。
- `benchmark/` 下 time_planner 已迁走，该目录仍有 answer_bank/profile_truth_pack/profiles/schema/scenario_rules/auditor/compilation_spec；这些是 benchmark 数据/规则层，归属待波 5 评估。

## 下一位接手人建议顺序

1. 验证：`pytest -q tests/`（应 336 passed）。
2. 进入波 3：runtime 包（pipeline/* → runtime/，user/director 迁入，tools/ 与 environment/ 子层拆分，注意 carmenta 对 core.tools 的强耦合需保留 re-export）。
3. 计划全文见 `agent_log/discovery/2026-06-25-1300-big-refactor-C-plan.md`。
