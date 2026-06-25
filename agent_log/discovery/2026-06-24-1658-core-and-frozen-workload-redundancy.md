# core 与 build frozen-workload 冗余扫描

## 接收到的调研任务

用户要求扫描当前项目中围绕 build frozen-workload 的冗余内容，并补充关注 `miletalk/core` 中多轮重构后留下的重复或兼容残留。当前目标口径：世界地图可生成，profile 可生成；偏好 / 话题 / 程序性记忆主题硬编码；具体某人的记忆内容计划由 LLM 离线生成并冻结。

## 任务目的

在不改运行行为的前提下，识别哪些代码、数据文件、入口或模型属于旧架构残留、双源、重复入口或可降级兼容层，为后续清理提供顺序。

## 最终给到的结果

结论：冗余主要集中在四层：

1. `core` 的旧模型别名、testchain re-export、旧 AnswerStore runtime truth；
2. benchmark answer bank 的 per-type answer fallback 与 `profile_truth_pack` 双源；
3. script/CLI 层的旧入口与文档漂移；
4. map/address/world 迁移后留下的抽象层和未使用类型。

本次只读扫描，未修改生产代码。

## 调研范围

- `miletalk/core/`
- `miletalk/evaluation/workload_builder.py`
- `miletalk/evaluation/testcase_allocator.py`
- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/benchmark/answer_bank.py`
- `scripts/build_workload.py`
- `scripts/benchmark_build.py`
- `scripts/run_eval.py`
- `data/benchmark/*.yaml`
- `docs/ARCHITECTURE.md`

## 关键信息与依据

### 1. `core.models` 里存在明确标注的旧别名

- `miletalk/core/models.py:232-238`：`MemoryTopic = ScheduleTopic`、`PreferenceRecallTopic = PreferenceTopic`、`PreferenceUpdateTopic = PreferenceTopic`、`PreferenceVerifyTopic = PreferenceTopic`、`ProceduralRecallTopic = ProceduralTopic` 等。
- `miletalk/core/models.py:367-368`：`AvoidanceSchedule = StandardSchedule`、`PreferenceReasoningSchedule = StandardSchedule`。
- `rg` 结果显示 `AvoidanceSchedule` / `PreferenceReasoningSchedule` 当前主要出现在注释、旧 TODO、兼容说明中；实际新路径已经用普通 `StandardSchedule + binding.case_payload`。
- `screenwriter.py` 仍 import recall/update/verify topic aliases，只用于类型注解；这类可先迁移类型注解再删别名。

建议动作：先删 schedule 旧别名和旧注释路径，再迁移 `screenwriter` 类型注解，最后删 topic lifecycle aliases。

### 2. `core.testchain_types` 仍保留 compat binding/case 定义

- `miletalk/core/testchain_types.py:4-6` 已写明 V2 canonical 是 `TestNode` / `TestChain`，`SessionTestBinding` / `TestCaseDefinition` 是 Phase 4 删除目标。
- `miletalk/evaluation/testchain/models.py:1-15` 只是从 core re-export，属于兼容层。
- 现实调用仍很多：`scheduler.py`、`testcase_allocator.py`、`resolver.py`、大量测试仍用 `SessionTestBinding`。

建议动作：当前不能直接删；清理顺序应是让 runtime/reviewer/scorer 只读 `TestChain + answer_spec_id`，再删 `SessionTestBinding` / `TestCaseDefinition`，最后删 `evaluation/testchain/models.py` re-export。

### 3. `AnswerStore` 的 live truth 与 frozen truth 双源

- `miletalk/core/answer_store.py:1-10` 文档说明它捕获用户原文作为 ground truth。
- 这与 2026-06-24 15:30 调研定下的 benchmark/frozen workload 方向冲突：benchmark truth 应来自 `CompiledAnswerSpec` / frozen bank，AnswerStore 只应是 live evidence 或 replay 兼容。
- `AvoidanceAnswer` / `PreferenceReasoningAnswer` 注释仍引用旧 `AvoidanceSchedule` / `PreferenceReasoningSchedule`（`answer_store.py:61-79`）。
- `session_runner.py` 里已有 `not self._workload_path` 限制，说明 replay/frozen 路径正在绕开一部分 live 保存逻辑。

建议动作：不要马上删整个 `AnswerStore`。先把 benchmark/replay 的 reviewer/user-sim 全部改为优先 `CompiledAnswerSpec`，再把 AnswerStore 文档与模型重命名为 live/evidence store；旧 avoidance/reasoning answer 可逐步删除。

### 4. `profile_truth_pack` 与 per-type answer 文件是双源

- `miletalk/evaluation/benchmark/answer_bank.py:60-65` 默认路径下只加载 `profile_truth_pack.yaml`，不会读取 `preference_answers.yaml` / `procedural_answers.yaml`。
- `data/benchmark/preference_answers.yaml` 和 `data/benchmark/procedural_answers.yaml` 文件头也写明它们只是 fallback，且需与 truth pack 保持一致。
- 生产默认路径下这两个文件对 benchmark build 没有效果，只增加双源同步风险。

建议动作：把 `preference_answers.yaml` / `procedural_answers.yaml` 删除或改成由 `profile_truth_pack` 生成的测试 fixture；`answer_bank.py` 去掉默认 fallback 分支，只在测试里用显式临时 path。

### 5. `answer_compiler` fallback 会破坏“生成后冻结”的目标

- `answer_compiler.py:71-73` 明确写着查不到 bank 后 fallback 到 topic `candidate_values` / `benchmark_steps` / `schedule_answer_pool`。
- `answer_compiler.py:555-561` 查不到偏好 canonical 后从 topic `candidate_values` 随机选。
- `answer_compiler.py:629-642` 查不到 update replacement 后从 topic `update_replacements` 随机选。
- `answer_compiler.py:724-730` 查不到 procedural canonical 后从 topic `benchmark_steps` 回退。

建议动作：benchmark profile 存在时应 fail-fast；topic metadata 只保留主题 / 工具契约 / 适用条件，不再承载具体人物答案兜底。live 模式可以另留 fallback，但不要混在 benchmark compiler 主路径里。

### 6. `build_workload.py` 与 `benchmark_build.py` 入口重叠

- `scripts/build_workload.py:32-34` 也支持 `--benchmark-profile`。
- `scripts/benchmark_build.py:32-39` 也调用同一个 `build_workload_three_stage`，但额外有 `--schedule-layout` 与 `--audit`。
- 对当前目标，`benchmark_build.py` 才是 frozen benchmark build 入口；`build_workload.py --benchmark-profile` 是重叠入口。
- `scripts/run_eval.py:1-22` 已变成提示用户改用 `run_all.py` / 独立脚本的 stub，但 `docs/ARCHITECTURE.md:9` 仍说统一入口是 `scripts/run_eval.py`。

建议动作：收敛到 `benchmark_build.py` / `run_all.py benchmark`；移除或隐藏 `build_workload.py --benchmark-profile`；同步更新 docs。

### 7. `core.map_provider` 已退化为 thin wrapper

- `miletalk/core/map_provider.py:1-4` 说明高德后端已移除，只剩离线沙盒。
- `get_map_provider()` 仅返回 `get_sandbox_map_client()`（`map_provider.py:21-24`）。

建议动作：如果短期没有多 provider 计划，可把调用方迁到 `sandbox_map.get_sandbox_map_client()`，删除 `map_provider.py`；如果想保留 provider 抽象，则更新命名为 `sandbox_map_provider` 并删除历史高德说明。

### 8. `core.address_provider` 保留了过度抽象

- `AddressProviderInterface` 只有一个实现 `SandboxAddressProvider`，没有其他 provider。
- `Address.to_full_address()` / `Address.to_dict()` 在扫描范围内没有外部调用；当前实际用的是 `to_named_address()`。
- `search_poi_candidates()` 当前也没有生产调用，只在类内部定义。

建议动作：先删 `AddressProviderInterface`；保留 `SandboxAddressProvider` 直到 profile 生成器迁移完成；未调用方法可逐步删或转测试 fixture。

### 9. `map_types` 中路况 dataclass 未被使用

- `TrafficRoadInfo` / `TrafficResult` 只在 `miletalk/core/map_types.py` 自身出现。
- `tools_navigation.query_traffic()` 现在直接调用 `WorldKnowledgeAgent.generate_result()` 返回 dict，不使用这些 dataclass。

建议动作：删除 `TrafficRoadInfo` / `TrafficResult`，除非后续把 world_knowledge 的返回结构强类型化。

### 10. `tools_runtime` 有 core → evaluation 反向依赖

- `miletalk/core/tools_runtime.py:115-121` 懒加载 `miletalk.evaluation.agents.world_knowledge`。
- `tools_navigation.query_traffic()` / `get_weather()` 通过该函数走 LLM/world knowledge agent。
- 这违反 `core/ -> evaluation/ -> presentation/` 分层方向。

建议动作：不建议直接删功能；应把 world knowledge provider 注入到 runtime 或迁到 evaluation/assistant tool adapter，避免 core 依赖 evaluation。

### 11. `output_patches` 有未使用兼容 API

- `validate_and_fix_json()` 扫描范围内没有外部调用。
- `fix_quotes_in_json_values` / `fix_chinese_quotes_in_json` / `fix_invalid_escape_sequences` / `fix_unescaped_quotes_in_json` 是兼容旧 API，外部无调用。

建议动作：保留 `fix_json_output()` 主入口；删除未调用兼容别名与 `validate_and_fix_json()`，或先标 deprecated。

### 12. 不是冗余的相似模块

以下名字相近，但当前职责不同，不能按重复文件直接删：

- `NavigationTools`：导航历史文件读写与查询。
- `navigation_state`：session 内当前位置模拟。
- `tools_navigation`：对外 LangChain 工具面。
- `MemoryTools`：被评估助手的记忆文件管理，不等同于 frozen truth。
- `SandboxMapClient`：真实离线世界查询后端，不是 `map_provider` 的重复实现。

## 结论

后续清理可分三批：

1. 低风险删除：`output_patches` 未用兼容 API、`map_types` 未用 Traffic 类型、`address_provider` 接口抽象与未调用方法。
2. 中风险收敛：`map_provider` thin wrapper、`build_workload.py --benchmark-profile` 重叠入口、`run_eval.py` stub 与 docs 漂移。
3. 高价值但需迁移：`profile_truth_pack` 与 per-type answer 双源、`answer_compiler` fallback、`AnswerStore` runtime truth、`SessionTestBinding` / `TestCaseDefinition` compat 层、`core.models` 旧别名。

## 可借鉴点

- 先清“定义处自证冗余”的 thin wrapper / unused alias，再动 truth 链。
- benchmark/frozen workload 方向下，任何“查不到冻结 truth 就随机/从 topic 兜底”的逻辑都应变成 hard failure。
- `core` 清理重点不是文件名相似，而是移除旧兼容层、反向依赖和多 source-of-truth。

## 风险或不确定项

- `SessionTestBinding` 仍是 runtime 桥接层，直接删除会影响 replay、reviewer、answer compiler、测试。
- `AnswerStore` 仍支撑 live eval / carmenta 路径，不能按 benchmark 目标整体删除。
- `map_provider` 是否保留取决于是否还要支持可替换地图后端。
- 本次未执行测试，只做静态调用关系与代码路径核验。
