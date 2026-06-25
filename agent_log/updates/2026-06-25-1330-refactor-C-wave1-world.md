# 大重构 C 波 1：world 整合 + allocator 红灯修复

## 任务摘要

- 接收到的任务：先修 allocator pre-existing failure 让 `tests/evaluation/` 全绿，然后执行大重构 C 的波 1——把 map 后端从 core/ 迁到 world/。
- 最终实现的结果：红灯修复 + `sandbox_map`/`map_types`/`map_provider` 迁入 `miletalk/world/`，全部调用方切换到新路径，shim 删除，全量 336 测试通过。

## 承接关系

- 承接计划：`agent_log/discovery/2026-06-25-1300-big-refactor-C-plan.md`（波 1）。
- 承接前序：`agent_log/updates/2026-06-25-1230-core-models-alias-cleanup.md`。

## 修改的具体内容

### 红灯修复
- `tests/evaluation/test_testcase_allocator.py`
  - `test_benchmark_profile_allocates_only_answer_backed_preferences` 原硬编码 `assert "pref_setup_water_brand" not in selected_pref_ids`，在 truth pack 再生成后失效（p008 现在有 water_brand backing）。
  - 改为数据驱动断言：被分配的 preference 集合与「对 p008 无 backing 的 preference 集合」不相交，对 truth pack 再生成稳健。

### 波 1：world 整合
- `git mv` `miletalk/core/{map_types,sandbox_map,map_provider}.py` → `miletalk/world/`。
- 改迁移文件自身 import：`sandbox_map` 内 `core.map_types`→`world.map_types`；`map_provider` 内 `core.sandbox_map`→`world.sandbox_map`；同步更新 docstring 路径。
- core/ 三处临时 re-export shim（验证后已删除）。
- 切换 8 个调用方 import 到 `miletalk.world.*`：
  - `core/tools_navigation.py`、`core/navigation_state.py`、`core/address_provider.py`
  - `evaluation/agents/location_planner.py`、`evaluation/agents/profile_generator.py`
  - `evaluation/pipeline/helpers.py`、`evaluation/pipeline/navigation_runtime.py`
  - `tests/core/test_sandbox_map.py`
- 删除 core/ 三个 shim。

## 提交序列

1. `28e981e` Fix stale allocator test expectation after truth-pack regen
2. `<move>` Move map backend into world package with core re-export shims
3. `f228053` Point map-backend callers at world package
4. `<del>` Remove core map-backend re-export shims

## 验证或测试结果

- shim 阶段：`core` 与 `world` re-export 为同一对象（identity 校验通过）。
- `pytest tests/core/test_sandbox_map.py tests/world/ tests/evaluation/`：177 passed。
- 删 shim 后 `pytest tests/`：336 passed, 0 failed。

## 剩余风险或未完成项

- `.env` 安全问题仍待处理（全程未碰）。
- `core → evaluation` 反向依赖（`tools_runtime.py` lazy import world_knowledge）将在波 3 随 tools 迁入 runtime 解决。
- 波 2（workload_build）尚未开始。

## 下一位接手人建议顺序

1. 验证：`pytest -q tests/`（应 336 passed）。
2. 按计划进入波 2：workload_build 包（builder/scheduler/allocator/screenwriter/answer_compiler 等）。
3. 计划全文见 `agent_log/discovery/2026-06-25-1300-big-refactor-C-plan.md`。
