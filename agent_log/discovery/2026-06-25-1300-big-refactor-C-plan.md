# 大重构 C 详细计划：build → runtime → review 分层

> 状态：计划稿，等用户确认后执行。基于 2026-06-25 对真实依赖的探查。
> 前置：工作区已固化为干净基线（仅 `.env` 未跟踪改动），低风险冗余与旧别名已清理。

## 0. 总目标心智模型（基于代码事实修正后的 codex 方案）

```
core/                基础 schema / domain models / 通用状态（不含工具实现、不含 map 后端）
world/               静态世界后端：sandbox_map + map_types + map_provider + generator/schema/...
evaluation/
  workload_build/    造 workload：builder/scheduler/allocator/screenwriter/answer_compiler/...
  runtime/           跑 workload：orchestrator/session_runner/user_sim/director
    tools/           agent 可调用工具：navigation/vehicle/communication + registry(ALL_TOOLS/TOOL_MAP)
    environment/     工具背后的可变状态：navigation_state/navigationtools/vehicle_state/contacts/context
  review/            reviewer + scoring + truth rendering
assistants/          被测 agent 适配层（不变）
```

## 1. 关键依赖事实（决定顺序与陷阱）

### 1.1 world 波（最干净，先做）
- `map_types.py`：零内部依赖。
- `sandbox_map.py`：依赖 `configs.DATA_DIR` + `map_types` + `world.schema`（已在 world 包内）。迁入后变同包 import，方向更清晰。
- `map_provider.py`：仅 lazy import `sandbox_map`，是其薄封装，必须与 sandbox_map 同迁。
- 外部引用：`map_provider` 18 处（最多）、`sandbox_map` 4 处、`map_types` 3 处，跨 9 个文件。
- world 现有文件**没有**反向 import core，迁入无循环风险。

### 1.2 tools 波（最复杂，最后做）
- 内部依赖链：`tools.py → {tools_runtime, tools_vehicle, tools_navigation, tools_communication}`；`tools_runtime → {navigationtools, vehicle_state}`。
- **反向依赖陷阱**：`tools_runtime.py:119` lazy import `evaluation.agents.world_knowledge`。这是 core→evaluation 反向依赖，迁到 runtime/ 后**反而消除**（runtime 依赖 evaluation 是正向的）。
- **白盒助手强耦合**：`carmenta/assistant.py` 顶层 import `core.tools` 的 `ALL_TOOLS/TOOL_MAP/set_*`。迁移必须保留 `miletalk.core.tools` re-export，否则 carmenta 直接炸。
- `ALL_TOOLS`/`TOOL_MAP` 被 8+ 处引用（assistants/evaluation/registry/tests），大多 lazy。

### 1.3 workload_build / runtime / review 波
- 这三波主要是"移动文件 + 改 import 路径"，逻辑不变。
- `session_runner`/`orchestrator` 同时依赖 tools 和 navigation_state，所以 **runtime 波要在 tools 波之前或同步规划**（避免 runtime 迁完又因 tools 迁移再改一次）。

## 2. 执行原则（每一波都遵守）

1. **新建目标包 + 移动文件**，旧路径保留为 `re-export` shim（`from new.path import *` 或显式 re-export），不删。
2. 更新被迁移文件**自身**的内部 import 到新路径。
3. 跑相关测试 → 绿。
4. 逐步把调用方 import 改到新路径（可分多个 commit）。
5. 全部调用方迁完 + 测试绿后，**最后一个 commit 删除 re-export shim**。
6. 每一波至少 2 个 commit：①移动+shim ②调用方迁移；大波可拆更多。
7. 每个 commit 前 `.env` 绝不进暂存。

## 3. 分波顺序与每波内容

### 波 1：world 整合（sandbox_map + map_types + map_provider → world/）
- 难度：低。依赖最干净，先做建立信心。
- 步骤：
  1. `git mv` 三文件到 `miletalk/world/`。
  2. 改三文件自身 import：`core.map_types` → `world.map_types`（sandbox_map 内），`core.sandbox_map` → `world.sandbox_map`（map_provider 内）。
  3. 在 `miletalk/core/` 留 `map_types.py` / `sandbox_map.py` / `map_provider.py` 的 re-export shim。
  4. 跑 `tests/core/test_sandbox_map.py` + `tests/world/`。
  5. 逐个把 9 个调用方 import 改到 `miletalk.world.*`。
  6. 删 core shim，跑全量 evaluation 测试。
- 注意：`map_provider` 是 thin wrapper，迁移时一并评估是否直接收敛进 `sandbox_map`（可选，先平移更安全）。

### 波 2：workload_build 包
- 难度：中。主要是平移 + 改路径。
- 迁入 `miletalk/evaluation/workload_build/`：
  - `workload_builder.py` → `builder.py`
  - `scheduler.py`、`testcase_allocator.py`
  - `agents/screenwriter.py`、`agents/location_planner.py`、`agents/profile_generator.py`、`agents/answer_generator.py`
  - `benchmark/time_planner.py`、`testchain/answer_compiler.py`
- **agents/ 拆分决策（已确认）**：按阶段彻底拆开 `agents/`。本波只迁 build 阶段的 4 个 agent；`user.py`/`director.py` 留波 3，`reviewer.py` 留波 4，`world_knowledge.py`/`scenario_validator.py` 暂留 agents/（build 辅助，后续再归位）。
- 子批次（每批一个 commit，旧路径留 re-export shim）：
  - 批 A：建包 + 迁 3 个低耦合叶子（answer_generator / time_planner / testcase_allocator）+ shim
  - 批 B：迁 screenwriter / location_planner / profile_generator / scheduler / answer_compiler / builder + shim
  - 批 C：切换所有调用方到 `miletalk.evaluation.workload_build.*`
  - 批 D：删 shim + 全量测试
- 保留旧路径 re-export（screenwriter 被 8 处、profile_generator 6 处、scheduler 5 处引用）。
- 注意：`scheduler.py` 延迟 import `agents.scenario_validator`（非迁移），路径不变；`screenwriter.py` 延迟 import `benchmark.time_planner`（同迁移），需更新为新路径。
- 跑 `tests/evaluation/` + `tests/generateScript/`。

### 波 3：runtime 包（含 tools/ 与 environment/ 子层）
- 难度：高。先建 runtime/ 主体，再拆 tools/environment。
- 3a：`evaluation/pipeline/*` → `evaluation/runtime/`（orchestrator/session_runner/navigation_runtime/answer_capture/helpers）；`agents/user.py`、`agents/director.py` 一并迁入。
- 3b：建 `runtime/tools/`，迁入 `core/tools.py`(→registry.py)、`tools_navigation/vehicle/communication`。保留 `miletalk.core.tools` re-export（carmenta 依赖）。
- 3c：建 `runtime/environment/`，迁入 `navigation_state`(→location_state)、`navigationtools`(→navigation_history)、`vehicle_state`、`tools_runtime`(→context)、contacts。
- 反向依赖：`tools_runtime` 迁入 runtime 后，其对 `evaluation.agents.world_knowledge` 的 import 变正向，可去掉 lazy 包装（可选）。
- 跑全量 + carmenta 冒烟（`tests/test_avoidance.py`、`tests/test_preference_reasoning.py`、`tests/generateConversation/`）。

### 波 4：review 包
- 难度：低中。
- 迁入 `miletalk/evaluation/review/`：`agents/reviewer.py`、`scoring.py`、`conflict_builder.py`，以及 `testchain/resolver.py` 里 truth rendering 部分（可后续再拆）。
- 跑 reviewer 相关测试。

### 波 5：收尾
- 删除所有遗留 re-export shim。
- 更新 `docs/ARCHITECTURE.md` 的目录地图与 `AGENTS.md` 仓库地图。
- 全量 pytest。

## 4. 风险登记

- carmenta 顶层 import `core.tools` —— 必须全程保留 re-export 直到 carmenta 自身迁移。
- `tests/` 里大量 lazy import 旧路径 —— 删 shim 前必须先迁测试。
- `data/world/` 读取入口分散（sandbox_map / generator / answer_generator / check_name_collisions）—— world 波只迁代码，不动 data 路径。
- pre-existing failure（allocator 测试）会持续红灯，建议波 0 先修，否则干扰信号判读。
- `.env` 始终隔离。

## 5. 建议先决动作

进入波 1 前，先修复 `test_benchmark_profile_allocates_only_answer_backed_preferences`（truth pack 再生成导致预期过时），让 `tests/evaluation/` 全绿，重构期间测试信号才干净。
