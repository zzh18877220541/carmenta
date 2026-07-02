# MileTalk Target Directory Mental Model

## 接收到的调研任务

用户基于上一轮 `miletalk/` 目录心智模型审查，逐项追问：

- P0 文档旧路径可以先修。
- P1 payload helper 迁移会有什么影响。
- `world_knowledge` 是否还有存在必要，以及是否可以抽成工具运行环境。
- 根级 `registry.py` 为什么依赖 evaluation/benchmark，它应只读静态 YAML。
- `world` 和 `benchmark` 是否都属于静态数据构建，是否应合并，且 `benchmark` 命名是否合适。
- `testchain` 和 `pipeline` 应如何理解。
- 综合上述给出符合心智模型的树状结构。

## 任务目的

把目录审查从“发现错位”推进到“目标架构命名和迁移边界”，为后续 runtime 阶段前的目录整理提供决策依据。

## 最终给到的结果

建议采用五层心智模型：

1. `core/` 只放纯领域模型和无副作用通用类型。
2. `data_catalog/` 放静态 YAML/JSON 的 schema、registry、profile answers、profile/coverage/world generator 等数据资产逻辑。
3. `environment/` 放工具执行环境、车辆/导航/通讯运行态、离线地图 provider、外部世界模拟/fixture 服务。
4. `evaluation/` 放 workload contract、build、runtime replay、case truth、user/reviewer/scoring。
5. `assistants/`、`presentation/`、`configs/` 维持独立边界。

其中 `benchmark` 不建议继续作为包名，建议重命名为 `data_catalog` 或 `dataset`；`testchain` 建议降级为 `cases/` 下的一种拓扑模型；`pipeline` 建议改名为 `runtime/`。

## 调研范围

- `miletalk/registry.py`
- `miletalk/core/tools_runtime.py`
- `miletalk/evaluation/agents/world_knowledge.py`
- `miletalk/evaluation/benchmark/`
- `miletalk/evaluation/testchain/`
- `miletalk/evaluation/pipeline/`
- `miletalk/evaluation/workload.py`
- `miletalk/world/`
- `data/` 静态资产目录
- `docs/ARCHITECTURE.md` 和 `docs/AGENT_WORKFLOW.md` 的当前口径

## 关键信息与依据

- `registry.py` 当前既读取 `data/*.yaml`，又动态生成 tool topics，还从 `miletalk.evaluation.benchmark.compilation_spec` 导入 `TopicCompilationSpec` 和 `TopicChainBlueprint`。这让包根 registry 依赖 evaluation 子层，也让“静态 YAML registry”混入工具运行态。
- `world_knowledge.py` 当前包含两类能力：工具返回值模拟（weather/status/message/traffic 等）和环境描述生成；还支持 record/replay fixtures。它仍有功能价值，但不应作为 `evaluation.agents` 的一员，也不应被 `core.tools_runtime` 反向导入。
- `world/` 目录同时包含静态世界生成器、schema、地图 provider 和 sandbox map client；其中 generator/schema 更像数据资产构建，provider/client 更像 runtime environment。
- `evaluation/benchmark/` 当前实际职责是 profile/truth pack/answer bank/coverage/auditor 等静态评测资产与审计逻辑。`benchmark` 作为包名过宽，因为整个项目都是 benchmark。
- `testchain/` 当前存放 case topology、answer specs、resolver、topic lifecycle 和 registry。`avoidance`、`navigation`、`reasoning` 等并不天然是链式结构，放在 `testchain` 下会制造概念压力。
- `pipeline/` 当前实际职责是 frozen workload replay runtime：加载 bundle、恢复 truth/test_chains/navigation/world fixtures、逐 session 调用 assistant、capture/review/score。`pipeline` 命名过泛。
- P1 payload helper 迁移影响低。`_resolve_avoidance_payload` / `_resolve_reasoning_payload` 是纯解析 helper，迁到 `testchain/payloads.py` 或目标 `cases/payloads.py` 后只需更新 import；保持兼容 re-export 可以把 blast radius 降到最低。

## 结论

### P0

文档旧路径可以直接修，风险最低，零运行时影响。

### P1

payload helper 迁移主要影响 import 路径：

- `workload_build/screenwriter.py`
- `pipeline/session_runner.py`
- `testchain/resolver.py`
- `agents/reviewer.py`
- 直接导入旧私有函数的测试

建议迁到 `evaluation/testchain/payloads.py` 作为短期落点，未来随 `testchain` 改名一起迁到 `evaluation/cases/payloads.py`。迁移时保留 `screenwriter.py` 的兼容 re-export，可避免一次性改太多调用方。

### world_knowledge

它还有存在必要，但名字和目录错位。准确职责是“外部世界/工具环境模拟服务”：

- build record 阶段生成并记录 tool fixture。
- replay 阶段按 workload fixture 精确回放。
- live/debug 阶段可回退 LLM 模拟。
- 环境描述生成属于 user-sim/replay 的辅助服务。

建议目标名：`environment/external_world.py`、`environment/tool_fixtures.py` 或 `environment/world_simulator.py`。

### registry

根级 `registry.py` 应拆出：

- 静态 YAML registry：只读 YAML/JSON，校验 domain schema。
- build compilation catalog：输出 `TopicCompilationSpec` / `TopicChainBlueprint` 等 build-time 结构。
- tool catalog：从工具 schema 生成 tool topic，不进入静态 registry。

编译规格类型应从 `evaluation/benchmark` 下移到数据资产层，避免 registry 依赖 evaluation。

### world 与 benchmark

不建议把整个 `world/` 移入当前 `evaluation/benchmark/`。更合理的拆法：

- 世界静态资产构建：进 `data_catalog/world/`。
- 世界运行时 provider/client：进 `environment/map/`。
- `evaluation/benchmark/` 改名为 `data_catalog/` 或 `dataset/`，承载 profiles、truth pack、answer bank、coverage、auditor 等静态评测资产逻辑。

### testchain 与 pipeline

- `testchain` 应变成 `evaluation/cases/`，其中 `chains.py` 只是 case topology 的一种表达。这样 avoidance 这类单节点/非链 case 不会显得别扭。
- `pipeline` 应变成 `evaluation/runtime/`。它的核心语义是消费 frozen workload 执行 replay，而不是泛化的数据流水线。
- `scenario_validator` 已并入 workload build 阶段，目标位置应是 `evaluation/workload/build/validators.py`。

## 目标树状结构

```text
miletalk/
├── core/
│   ├── models.py                 # 纯领域模型：Profile / Scenario / Script / Stage / Topic
│   ├── time_utils.py             # 无副作用通用工具
│   └── contracts.py              # 可选：跨层共享的轻量契约
│
├── data_catalog/                 # 原 benchmark + registry + world 静态资产构建
│   ├── registry.py               # 只读静态 YAML/JSON，不导入 evaluation runtime
│   ├── schemas.py                # 静态数据 schema
│   ├── topics.py                 # topics/preference/procedural/schedule catalog
│   ├── scenarios.py              # scenario catalog
│   ├── profiles.py               # 原 benchmark/profiles.py
│   ├── profile_answers.py        # 原 profile_truth_pack.py，per-profile canonical answers
│   ├── answer_bank.py            # 原 benchmark/answer_bank.py
│   ├── coverage.py               # coverage target schema/loader
│   ├── auditor.py                # 静态资产和 workload coverage 审计
│   ├── compilation.py            # TopicCompilationSpec / TopicChainBlueprint
│   └── world/
│       ├── schema.py             # World / City registry / slug resolve
│       ├── generator.py          # world-build 生成器
│       ├── lexicon_builder.py
│       └── name_validator.py
│
├── environment/                  # 工具和沙盒运行环境
│   ├── tools/
│   │   ├── catalog.py            # ALL_TOOLS / tool schema / tool topic projection
│   │   ├── context.py            # current time/city/session context, no evaluation import
│   │   ├── vehicle.py
│   │   ├── navigation.py
│   │   └── communication.py
│   ├── map/
│   │   ├── provider.py           # get_map_provider()
│   │   ├── sandbox_client.py     # 原 sandbox_map.py
│   │   └── types.py              # POIResult / RouteResult
│   ├── state/
│   │   ├── vehicle_state.py
│   │   └── navigation_state.py
│   └── external_world.py         # 原 world_knowledge：tool fixtures + optional LLM simulator
│
├── evaluation/
│   ├── workload/
│   │   ├── bundle.py             # 原 evaluation/workload.py
│   │   ├── build/
│   │   │   ├── builder.py
│   │   │   ├── scheduler.py
│   │   │   ├── testcase_allocator.py
│   │   │   ├── screenwriter.py
│   │   │   ├── time_planner.py
│   │   │   ├── location_planner.py
│   │   │   ├── validators.py
│   │   │   ├── navigation_fill.py
│   │   │   ├── answer_compiler.py
│   │   │   └── build_console.py
│   ├── runtime/
│   │   ├── orchestrator.py
│   │   ├── session_runner.py
│   │   ├── answer_capture.py
│   │   ├── navigation_runtime.py
│   │   └── helpers.py
│   ├── cases/
│   │   ├── models.py             # TestCaseType / TestNode / TestChain / compat binding
│   │   ├── answer_specs.py
│   │   ├── payloads.py           # avoidance/reasoning/navigation payload resolver
│   │   ├── resolver.py
│   │   ├── lifecycle.py
│   │   └── registry.py
│   ├── simulators/
│   │   ├── user.py
│   │   └── director.py
│   └── review/
│       ├── reviewer.py
│       └── scoring.py
│
├── assistants/
├── presentation/
├── configs/
├── prompts/
└── utils/
```

## 可借鉴点

建议迁移顺序：

1. 先修 P0 文档旧路径。
2. 把 `_resolve_*_payload` 迁到 `evaluation/testchain/payloads.py`，保留旧 re-export。
3. 把 `world_knowledge` 从 `evaluation.agents` 抽到工具环境层，先做 import facade，再改调用方。
4. 拆 `registry.py`：先把 `TopicCompilationSpec` / `TopicChainBlueprint` 移到数据资产层，再切调用方。
5. 最后做目录大改名：`benchmark -> data_catalog`、`testchain -> cases`、`pipeline -> runtime`、`world` 拆成静态生成和 runtime map。

## 风险或不确定项

- 大目录迁移会影响大量 import 和文档路径，适合分 PR/分提交进行。
- `core.tools` 当前被 assistant adapter、pipeline 和 registry 共同使用；抽 `environment/tools` 前要先建立兼容入口。
- `testchain` 类型暂时在 `core/testchain_types.py`，目标树里可以移动到 `evaluation/cases/models.py`，但必须先确认没有 core 层必须依赖这些类型的路径。
- `benchmark` 改名涉及 CLI 命令名时要谨慎。包名可以改为 `data_catalog`，CLI `benchmark-build` / `benchmark-replay` 可以暂时保留，避免用户入口震荡。
