# MileTalk Directory Mental Model Audit

## 接收到的调研任务

用户指出当前问题仍是“目录匹配心智模型”，要求查看 `miletalk/` 目录架构是否能匹配当前心智模型。

## 任务目的

对照当前冻结 workload 心智模型，审查 `miletalk/` 下实际目录、文件归属和 import 关系，判断哪些部分已经匹配，哪些路径仍会误导后续开发。

## 最终给到的结果

整体结论：大方向已经接近，但尚未完全匹配。`workload_build/`、`pipeline/`、`benchmark/`、`testchain/`、`world/` 的一级边界已经成形；主要问题集中在 runtime 仍回引 build 私有 helper、`core/` 混入工具运行态和评测 agent 依赖、文档路由仍残留旧路径，以及 `registry.py` 的静态数据注册表放在包根且依赖 benchmark 编译规格。

## 调研范围

- `miletalk/` 顶层目录和三层内文件分布。
- `docs/ARCHITECTURE.md` 与 `docs/AGENT_WORKFLOW.md` 当前架构描述。
- `miletalk/evaluation/` 下 build、runtime、testchain、benchmark、agents 的 import 关系。
- `miletalk/core/` 下模型、工具、运行态和 world 依赖。
- `miletalk/world/` 与旧 `core/map_*` 文档引用。

## 关键信息与依据

- 顶层目录现有：`assistants/`、`configs/`、`core/`、`evaluation/`、`presentation/`、`utils/`、`world/`，和当前文档模块地图大体一致。
- `evaluation/workload_build/` 已集中承载 build-time 模块：`builder.py`、`scheduler.py`、`testcase_allocator.py`、`screenwriter.py`、`location_planner.py`、`answer_compiler.py`、`navigation_fill.py` 等。
- `evaluation/pipeline/` 已集中承载 replay runtime：`orchestrator.py`、`session_runner.py`、`answer_capture.py`、`navigation_runtime.py`、`helpers.py`。
- runtime 仍直接导入 build 内部 helper：
  - `evaluation/pipeline/session_runner.py` 导入 `workload_build.screenwriter._resolve_avoidance_payload` 和 `_resolve_reasoning_payload`。
  - `evaluation/testchain/resolver.py` 与 `evaluation/agents/reviewer.py` 也导入 `workload_build.screenwriter._resolve_avoidance_payload`。
- `core/tools_runtime.py` 懒加载 `miletalk.evaluation.agents.world_knowledge.get_world_knowledge_agent`，使 core 反向依赖 evaluation。
- `miletalk/registry.py` 作为包根静态数据注册表，加载 YAML 同时导入 `evaluation.benchmark.compilation_spec.TopicCompilationSpec` 和 `TopicChainBlueprint`，导致根级 registry 依赖 benchmark 结构。
- `world/` 已是实际地图后端目录，代码使用 `miletalk.world.map_provider`、`miletalk.world.sandbox_map`、`miletalk.world.map_types`；但 `docs/ARCHITECTURE.md` 和 `docs/CONFIGURATION_GUIDE.md` 仍有 `miletalk/core/map_provider` 旧口径。
- `docs/AGENT_WORKFLOW.md` 的 “Screenwriter / 时间 / 位置规划” 行仍指向 `miletalk/evaluation/agents/screenwriter.py`、`location_planner.py`、`time_scheduler.py`、`benchmark/time_planner.py` 旧路径；实际已迁到 `evaluation/workload_build/`，且没有 `time_scheduler.py`。
- `evaluation/__init__.py` 注释仍把 screenwriter/profile_generator 列成 evaluation agents，虽然 lazy import 已切到 `workload_build.scheduler`。
- 多个大型文件仍会弱化目录心智模型：`scheduler.py` 2090 行、`testcase_allocator.py` 1229 行、`answer_compiler.py` 1106 行、`screenwriter.py` 957 行、`session_runner.py` 771 行、`reviewer.py` 754 行、`scoring.py` 692 行、`orchestrator.py` 668 行。

## 结论

当前目录对“build workload”和“eval replay”两阶段心智模型已有明显支撑，但还不能算完全匹配：

1. **Build 侧目录最接近目标。**
   `workload_build/` 已经能让人自然找到 build 的 scheduler、allocator、screenwriter、compiler、navigation fill。
2. **Runtime 侧边界仍有泄漏。**
   `pipeline/`、`testchain/`、`reviewer` 仍依赖 `workload_build.screenwriter` 的 payload resolver，造成 replay/runtime 反向知道 build 内部实现。
3. **Core 仍过宽。**
   `core/` 同时放 domain models、tool schema、tool runtime global state、memory/navigation tools、vehicle state、contact file 操作，并且反向依赖 evaluation agent。它已经不只是“基础层”。
4. **World 目录代码正确，文档心智模型过时。**
   实际地图后端在 `miletalk/world/`；active docs 仍有 `core/map_*` 路径，会误导后来者。
5. **Evaluation agents 命名仍有歧义。**
   `evaluation/agents/` 现在是 user/reviewer/director/world_knowledge/scenario_validator，build-time agents 已迁出，但文档和注释还混着旧说法。
6. **包根 registry 位置不理想。**
   `miletalk/registry.py` 对使用者很方便，但把 static data loading、tool topic generation、benchmark compilation spec 绑在一起，心智上不属于包根。

## 可借鉴点

建议的目标目录心智模型：

```text
miletalk/
├── domain/ or core/          # 纯模型、基础类型、通用时间工具
├── environment/              # tools、vehicle state、navigation state、contacts、world-knowledge facade
├── world/                    # 合成世界生成与离线地图 provider
├── data_registry/            # YAML registry、topic catalog、scenario catalog
├── evaluation/
│   ├── workload.py           # frozen bundle contract
│   ├── workload_build/       # build-time only
│   ├── runtime/ or pipeline/ # replay runtime only
│   ├── testchain/            # case topology + binding + payload resolver
│   ├── benchmark/            # benchmark profile/truth/audit
│   ├── simulators/           # user/director/world_knowledge
│   └── review/               # reviewer + scoring
├── assistants/               # 被评估助手和协议适配
├── presentation/             # output/report/formatters
└── configs/
```

## 风险或不确定项

- `core/` 拆分会影响 assistant protocol server、tool tests、pipeline 注入和 carmenta 白盒助手，应该分阶段做。
- `workload_build.screenwriter` 的 `_resolve_*_payload` 迁出风险较低，应优先处理，可放到 `evaluation/testchain/resolver.py` 或独立 `evaluation/testchain/payloads.py`。
- 文档旧路径可以先修，风险最低。
- 本次只做目录和 import 调研，未修改运行代码，未运行测试。
