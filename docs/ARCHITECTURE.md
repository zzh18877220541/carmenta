# MileTalk Architecture

MileTalk 当前是一个**冻结 workload 驱动**的评测框架。
它不是“边生成脚本边评测”的旧式运行器，而是把系统拆成两个明确阶段：

1. `build-workload` / `benchmark-build` 生成冻结 workload
2. `eval` / `batch-eval` / `benchmark-replay` 消费 workload 并产出评测结果

串联入口是 `scripts/run_all.py`；单步入口是 `scripts/build_workload.py`、`scripts/eval_workload.py`、
`scripts/batch_eval.py`、`scripts/benchmark_build.py`、`scripts/benchmark_replay.py` 等独立脚本。

---

## 1. 架构不变量

- 框架负责 scenario、workload、ground truth、review 和 scoring；助手只负责基于 `AssistantContext` 回复。
- `WorkloadBundle` 是 build 阶段和 eval 阶段之间的冻结契约。
- `reviews.json` 的 session 级统计不等于正式评分；正式评分看 `scoring_report.json`。
- 默认分层是 `core/` → `data_catalog/` / `environment/` → `evaluation/` → `presentation/`。
- 任何影响 LLM 行为的改动，都要同时检查 `prompts/en/` 与 `miletalk/i18n.py`；进入 LLM 上下文或评测产物的字符串必须是英文。

---

## 2. 模块地图

| 层 | 目录 | 职责 |
| --- | --- | --- |
| Core | `miletalk/core/` | 基础数据模型与 `AnswerStore` |
| Data Catalog | `miletalk/data_catalog/` | 静态 YAML/JSON registry、profile answers、answer bank、coverage auditor、world 生成器 |
| Environment | `miletalk/environment/` | 工具 catalog/context、车辆/导航状态、外部世界 fixture、离线地图 runtime |
| Evaluation | `miletalk/evaluation/` | workload build、runtime replay、cases、review/scoring |
| Assistants | `miletalk/assistants/` | 被评估助手的统一接口、工厂、协议适配层 |
| Presentation | `miletalk/presentation/` | CLI 输出、HTML 报告、run/workload 产物写盘 |
| Configs | `miletalk/configs/` | 路径、profile、环境变量、语言和助手配置 |
| Prompts | `prompts/` | 各 agent 的英文 markdown 提示词（`en/`） |

当前 canonical 实现目录是：

- 静态数据加载与审计：`miletalk/data_catalog/`
- 工具运行环境、车辆/导航状态和离线地图：`miletalk/environment/`
- 冻结 workload 回放：`miletalk/evaluation/runtime/`
- 可评分 case、answer spec、payload 和 lifecycle：`miletalk/evaluation/cases/`
- reviewer 与正式 scoring：`miletalk/evaluation/review/`

旧的兼容 facade 已删除。新代码和测试都应从上述 canonical 目录导入。

---

## 3. 主流程

```text
CLI scripts
    |
    +-- build_workload.py / benchmark_build.py
    |       |
    |       +-- workload_build.builder.build_workload()
    |       +-- WorkloadBundle
    |       +-- output/workloads/<timestamp>/
    |
    +-- eval_workload.py / batch_eval.py / benchmark_replay.py
            |
            +-- runtime.generate_pipeline()
            +-- EvaluationPipeline.run(workload_path)
            +-- reviewer + scorer + OutputManager
            +-- output/runs/<timestamp>/
```

### 3.1 Build 阶段

入口：

- `python scripts/build_workload.py --profile ...`
- `python scripts/benchmark_build.py --benchmark-profile ...`

核心文件：

- `scripts/build_workload.py`
- `scripts/benchmark_build.py`
- `miletalk/evaluation/workload_build/builder.py`
- `miletalk/evaluation/workload_build/scheduler.py`
- `miletalk/evaluation/workload_build/testcase_allocator.py`
- `miletalk/evaluation/workload_build/navigation_fill.py`
- `miletalk/evaluation/workload_build/screenwriter.py`
- `miletalk/evaluation/workload_build/location_planner.py`
- `miletalk/evaluation/workload_build/answer_compiler.py`
- `miletalk/evaluation/workload.py`

`build_workload()` 当前可以理解为三段：

1. **Stage 1: skeleton**
   - `scheduler` 先生成 session 骨架和调度顺序。
2. **Stage 2: testcase allocation**
   - `TestCaseAllocator` 为脚本分配 topic、冻结 `test_chains`，并派生过渡期 compat bindings。
3. **Stage 3: script materialization**
   - `screenwriter`、位置规划、时间规划、answer compiler 等把 skeleton 物化成最终脚本。
   - 非 navigation session 先物化并提取 canonical `navigation_facts`；navigation recall session 再用这些前序事实填充目的地和时间真值，随后才生成脚本。
   - benchmark build 时，`answer compiler` 会把 `profile_truth_pack.yaml`、`reasoning_answers.yaml` 与 `reasoning_topic.yaml`
     物化成冻结的 `answer_specs`；其中 reasoning 不再把 leaf 偏好当最终答案，而是冻结
     `domain + label + sampled evidence`。

当前 build 阶段必须满足这些冻结契约：

- `pre` schedule session 必须包含 `schedule_setup:`，用来承载或捕获后续 memory session 要召回的 schedule 事实。
- `memory` schedule session 必须包含 `schedule_recall:`；非 temporal 场景的首句可以只是唤醒，具体真值由 `answer_specs` 和运行时 confirmed memory 提供。
- `procedural_recall_implicit:` 是 scenario-opening trigger，不能被打散到普通中段。
- `test_chains` 是 case topology 的统一容器；没有 setup 链路的 case，例如 `avoidance`，也会以单节点 `recall` chain 冻结。
- 每个需要评分的 node 都必须回填 `answer_spec_id`，并且 `answer_specs` 中必须存在对应 spec。
- navigation recall 的 `destination`、`actual_date`、`actual_time_expression` 和 `is_ready` 必须在 build 阶段冻结；如果找不到可用前序 navigation fact，build 应 fail-fast。
- navigation recall 的 `correct=True` 表示用户说出的时间与实际访问时间一致；`correct=False` 表示用户说出的时间故意错开，真实时间仍写入 `actual_time_expression` / `actual_date`。
- navigation recall 的实际 `resolved_destination` 和最后一个 stage 的 location 必须等于 schedule 中的 recall `destination`。
- 所有 stage 都必须有 `location` 和坐标；路线中间 waypoint 可以没有地址。
- `scenario.origin` / `origin_type` 可以是 `random`，含义是“任意当前位置出发”；它不是未解析的目的地。

产物：

- `WorkloadBundle.metadata`
- `WorkloadBundle.user_profile`
- `WorkloadBundle.scripts`
- `WorkloadBundle.navigation_facts`
- `WorkloadBundle.test_chains`
- `WorkloadBundle.answer_specs`

输出位置：

```text
output/workloads/<timestamp>/
├── workload.json
├── workload.html
└── script.log
```

补充：

- `benchmark-build` 只是 build 阶段的特化入口；一旦 bundle 冻结，后续 replay 路径与普通 eval 一致。
- benchmark workload 额外强调 `test_chains`、`answer_specs` 和 `navigation_facts` 这些冻结事实，而不是旧的临时运行态。
- runtime 调试应优先相信 `workload.json` 中的 `scripts`、`test_chains`、`answer_specs` 和 `navigation_facts`；`script.log` 只是生成日志，但 build 侧会按 session id 顺序记录，便于和 bundle 对照。

### 3.2 Eval / Replay 阶段

入口：

- `python scripts/eval_workload.py --workload ... --assistant-type ...`
- `python scripts/batch_eval.py --workload ... --assistants ...`
- `python scripts/benchmark_replay.py --workload ... --assistant-type ...`

核心文件：

- `scripts/eval_workload.py`
- `scripts/batch_eval.py`
- `scripts/benchmark_replay.py`
- `miletalk/evaluation/runtime/orchestrator.py`
- `miletalk/evaluation/runtime/session_runner.py`
- `miletalk/evaluation/runtime/answer_capture.py`
- `miletalk/evaluation/runtime/navigation_runtime.py`
- `miletalk/evaluation/workload.py`

`generate_pipeline()` 会创建：

- 被评估助手
- `MemoryTools` / `NavigationTools`
- `AnswerStore`
- `OutputManager`
- `MileTalkScorer`

`EvaluationPipeline.run(workload_path)` 会：

1. 加载 `WorkloadBundle`
2. 恢复 `user_profile`
3. 恢复 `test_chains`、`answer_specs`、`navigation_facts`、world fixtures
4. 把 `WorkloadScriptEntry` 还原为 `Script`，并从 `test_chains` 派生运行时 compat bindings
5. 逐 session 执行 `generate_session()`
6. 在 session 后做 review、score 和写盘

这意味着当前 `eval` 的语义是：

- **消费冻结 workload**
- **不重新生成脚本**
- **按 bundle 中的事实进行 replay**

---

## 4. 运行时状态与 Source of Truth

| 状态 | 主文件 / 结构 | 作用 |
| --- | --- | --- |
| 冻结 workload | `miletalk/evaluation/workload.py` 的 `WorkloadBundle` | build 与 eval 之间的唯一冻结契约 |
| scenario skeleton | `data/scenarios.yaml` / `miletalk/data_catalog/registry.py` | 定义可调度场景、起终点语义、benchmark slot metadata，以及 schedule pre-memory topic id |
| general topic blueprint | `data/topics.yaml` | 定义普通闲聊话题的 ID、名称和描述；topic 类型由模型默认值提供 |
| preference topic blueprint | `data/preference_topic.yaml` | 定义普通偏好记忆的 setup/recall/update 台词蓝图、类别、验证形态与可选行为契约；不再承载 reasoning evidence |
| procedural topic blueprint | `data/procedural_topic.yaml` | 定义程序性记忆的 setup/update 台词、implicit recall 适用场景，以及 explicit/implicit recall 台词蓝图 |
| schedule topic catalog / generator schema | `data/schedule_pool.yaml` | 定义 schedule topic 的标题、描述和 AnswerGenerator 要生成的 slots；不承载 per-profile truth |
| benchmark build-time truth | `data/benchmark/profile_truth_pack.yaml`、`data/benchmark/reasoning_answers.yaml`、`data/reasoning_topic.yaml` / `miletalk/data_catalog/profile_answers.py` | 只在 build 阶段提供 canonical source；per-profile answer truth 只在 `profile_truth_pack.yaml`，replay 不直接回查静态 YAML |
| avoidance false-memory pool | `data/avoidance_false_memories.yaml` / `miletalk/data_catalog/avoidance.py` | 定义 C7 hallucination-refusal 的虚假记忆候选；build 分配前检查它与 benchmark truth 无语义冲突，auditor 再检查已冻结 workload 内部无冲突 |
| 答案真值 | `miletalk/core/answer_store.py` | setup / update 阶段写入的运行时答案；保留 live/debug 兼容 |
| V2 测试链 | `miletalk/evaluation/workload.py` 的 `WorkloadBundle.test_chains` | build 阶段冻结的 case topology，也是 replay 主真相 |
| compat bindings / case registry | `miletalk/evaluation/cases/resolver.py`、`registry.py` | replay 时由 `test_chains` 派生，供兼容模块过渡使用 |
| 编译后的答案规格 | `CompiledAnswerSpec` | benchmark / replay 的主真值来源，由 `WorkloadBundle.answer_specs` 冻结 |
| 记忆运行态 | `MemoryTools` | 当前记忆文件与运行态镜像 |
| 导航运行态 | `NavigationTools` | 当前导航记录与回放上下文 |
| 车辆运行态 | `miletalk/environment/state/vehicle_state.py` 的 `VehicleState` | 每个 session 开始重置，并由车控、座椅、媒体工具写入；`get_system_status` 从该状态读取 |
| 输出目录 | `miletalk/presentation/output_manager.py` | workload/run 产物的唯一标准写盘路径 |

运行时默认目录在：

```text
data/runtime/
├── memories.json
├── navigation.json
└── answers/
```

输出目录默认在：

```text
output/
├── workloads/
└── runs/
```

---

## 5. 真值、Review 与正式评分

### 5.1 Ground Truth 的两条来源

当前系统有两条真值来源：

1. **运行时真值**
   - 来自 `AnswerStore`
   - 由 setup / update 阶段的 answer capture 写入
   - 主要服务 live/debug 兼容路径
2. **冻结真值**
   - 来自 `CompiledAnswerSpec`
   - build 时由静态 benchmark source 编译进 `WorkloadBundle.answer_specs`
   - benchmark / frozen workload replay 中，user-sim 与 reviewer 优先读取这一路

对 benchmark build 来说，当前 build-time source 的边界是：

- `preference` / `procedural` / `schedule`：来自 `profile_truth_pack.yaml`
- `reasoning`：`profile_truth_pack.yaml` 提供每个 profile 在每个 domain 下的 canonical `label`，
  `reasoning_answers.yaml` 定义 domain/label taxonomy，`reasoning_topic.yaml` 提供各 label 的 setup evidence 蓝图；
  replay 时 `ReasoningAnswerSpec` 还会通过 `evidence_spec_ids` 回连 supporting `PreferenceAnswerSpec`，把具体 evidence 文本提供给 user-simulator 与 reviewer
- `schedule_pool.yaml` 只定义 schedule topic catalog 和 generator schema，不提供 benchmark build fallback
- `navigation`：由 workload/planner 侧冻结，不并入 per-profile truth pack
- `avoidance`：false-memory 候选来自 `data/avoidance_false_memories.yaml`；allocator / planner 把候选 ID 与描述冻结进 binding payload，answer compiler 继续写入 `AvoidanceAnswerSpec`，auditor 验证该虚假记忆没有撞上同 workload 的真实 spec 或 navigation fact

`preference_topic.yaml` 只保留普通偏好话题蓝图。`linked_recall_topic` 子项只保留 `id` 与安全的 `user_line`；`category` 与 `answer_kind` 用于后续 coverage / audit 分组。`procedural_topic.yaml` 同样把 recall 子项收敛为 `id` / `user_line`，并用两个 recall 子项的顺序表达 explicit → implicit。`topics.yaml` 不再写静态 `topic_type`，类型由 `GeneralTopic` 默认值决定。`scenarios.yaml` 的 `pre_memories` 只写 schedule topic id，registry 会用 `schedule_pool.yaml` hydrate 成运行时 `ScheduleTopic`。C4 reasoning 的 label 由 `reasoning_answers.yaml` 维护，setup evidence topic 由 `reasoning_topic.yaml` 维护。

benchmark profile build 中，`preference` / `procedural` / `reasoning` / `schedule` 缺少上述 source 时应 fail-fast 或进入 audit failure，不能回落到 topic `candidate_values` / `benchmark_steps` / `schedule_pool.yaml` 生成 benchmark truth。两条来源都通过 primary test binding 与当前 script 对齐。

### 5.2 Session 结束后的评审链路

在 `EvaluationPipeline._post_session_processing()` 中，框架会按顺序做这些事：

1. 推进 topic lifecycle
2. 注册本 session 对应的 test case
3. 调用 `reviewer.review(...)`
4. 把 `scenario`、`test_ids`、`test_bindings`、`primary_case_type` 与 reviewer 输出合并到 `review_results`
5. 调用 `MileTalkScorer.score_session(...)`
6. 由 `OutputManager` 写出 `reviews.json`、`conversation.json`、`answers.json`

### 5.3 Reviewer 和正式 Scorer 不是同一层

Reviewer 输出的是：

- 逐 turn 的 `reviews`
- 逐 session 的 `session_summary`

正式评分器 `MileTalkScorer` 做的是：

1. 从 `script + scenario metadata + primary binding` 派生 `ScoreableCase`
2. 把 reviewer 输出映射为数值分
3. 聚合出 capability 分、overall 分和分桶统计

所以：

- `reviews.json` 偏向诊断和 session 级可解释性
- `scoring_report.json` 偏向正式 case 评分和 benchmark 汇总

两者都重要，但不能混为一谈。

---

## 6. Assistant 边界

统一助手契约在 `miletalk/assistants/interface.py`：

- `AssistantInterface.respond(...)`
- `assistant_type`
- `AssistantContext`
- `AssistantResponse`

工厂入口在 `miletalk/assistants/__init__.py` 的 `create_assistant()`：

- `carmenta` 直接实例化白盒助手
- `generic_api`、`mem0`、`rag`、`letta`、`full_context` 统一走协议适配层

边界要点：

- scenario 的选择、扩展和调度归框架侧所有
- 助手只消费已经收窄后的上下文，不拥有 workload 编排权
- 黑盒协议路径重点是 `GenericAPIAdapter`
- runtime 隔离依赖 `user_id`、服务端 reset 能力，以及框架侧的标准 runtime 目录

---

## 7. 离线世界沙盒（地图后端）

所有地点 / 路线相关查询走**完全离线、合成的虚拟城市**，全程零网络，避免实时 API 的数据污染与不可复现问题。

### 7.1 入口与契约

- 工厂：`miletalk/environment/map/provider.get_map_provider()` → 始终返回 `SandboxMapClient`
- 客户端：`miletalk/environment/map/sandbox_client.SandboxMapClient`，方法面 = `search_poi` / `search_poi_by_type` / `search_poi_around` / `geocode` / `plan_driving_route`
- 返回类型：`miletalk/environment/map/types.POIResult` / `RouteResult`
- 业务代码**只**通过工厂获取地图客户端，禁止直接实例化

### 7.2 数据资产

| 路径 | 内容 |
| --- | --- |
| `data/world/<city_slug>/world_meta.json` | seed、版本号、content hash、bbox、计数 |
| `data/world/<city_slug>/roads.json` | 路网节点 + 边（含确定性道路名 / 等级 / 限速） |
| `data/world/<city_slug>/pois.json` | POI 列表（含 category / 别名 / 评分 / 电话） |
| `data/world/<city_slug>/anchors.json` | 可混淆 POI 对清单（same_brand / similar_name） |
| `data/world/lexicons/en_lexicon.yaml` | 英文虚构命名词库（属于世界版本的一部分；纯虚构地名/品牌，防预训练污染） |

注册城市分两档：

- **main**（6 城）：Bramleigh / Costermere / Aldermere / Veldpost / Marrowden / Pellmont —— 评测主城，POI ≈ 548 个（slug 即小写城市名，亦是 `SUPPORTED_SLUGS`）
- **hometown**（8 城）：Thornwick / Caldwater / Sedgemoor / Hollantry / Wrenfield / Ostmere / Quillborough / Larkholt —— 回老家终点城，POI ≈ 222 个

全部城市为纯虚构英文命名（2026-06-12 英文化迁移，generator v2.0.0），`resolve_city` 接受英文名或 slug（大小写不敏感）。

### 7.3 生成器

- 入口：`miletalk/data_catalog/world/generator.generate_world(city, world_seed, semantic_seed, scale)`
- 两段式：
    1. **geometry**：扰动网格路网（主干道 / 次干道分级，确定性道路名）
    2. **semantic**：分区模型（business / residential / mixed / suburban）按权重放置 POI，词库组合命名（零 LLM），构造 anchor manifest
- 确定性：`world_seed`（路网） + `semantic_seed`（POI/命名） + 词库共同决定 content hash，同输入字节级一致
- CLI：`python scripts/world_build.py --city <name|all> --seed N [--sample]`

### 7.4 路由

- 单城内：Dijkstra（时间权重）+ POI 到路网的垂直接入段（30 km/h），polyline 含真实边序列坐标 + 起终点投影
- 跨城（回老家场景）：本地段 + 合成高速段 + 本地段；高速段命名为 `<起点城><终点城>高速`，速度 100 km/h，绕行系数 1.25
- ETA 在城市内乘 `URBAN_FACTOR=1.3`，高速段不乘

### 7.5 导航位置状态

`miletalk/environment/state/navigation_state.py` 维护模块级状态（纯内存，无网络依赖）：

- `set_stage_locations` / `advance_stage` / `get_current_location` / `reset_navigation_state` …
- `build_stage_locations_from_route(route, stage_count)` 把 polyline 采样为各 stage 的 Location
- workload replay 初始化时，只有所有 stage 都已有坐标才视为完整冻结路线并直接标记 `waypoints_filled=True`；如果只有起点坐标，则保持未填充状态，等待首次 `start_navigation` 后由 `_fill_navigation_waypoints` 补齐，避免 `get_current_location` 全程停在 home。

调用方：`session_runner`、`orchestrator`（注入 AssistantContext.current_location）、`tools_navigation.start_navigation`、`navigation_runtime._fill_navigation_waypoints`。

### 7.6 已删除的旧路径

Phase 6 已删除：

- `miletalk/core/amap_client.py`（高德 HTTP 客户端，原 1271 行）
- `MILETALK_MAP_PROVIDER=amap` 分支与 `AMAP_API_KEY` 代码引用
- 评测运行期硬编码的杭州 fallback 坐标 `(120.153576, 30.287459)`（改为按推断城动态取 `CITY_REGISTRY[city].center`）
- `AMapAddressProvider` 类（改名为 `SandboxAddressProvider`）

如果未来重新接入实时 API，应实现 `MapProvider` 协议并在 `get_map_provider` 中按环境变量切换，而不是恢复旧的 amap_client。

---

## 8. Prompt、Stage 前缀与数据流

提示词目录通过 `get_prompts_dir("AgentName")` 解析到 `prompts/en/<Agent>/`（仓库已英文单语化，无语言路由）。

Stage 前缀不仅影响 prompt 语义，也影响 answer capture 和 trigger 判定。
在当前 V2 主路径里，更新后的检查点仍使用 `preference_recall:` / `procedural_recall_*:` 触发；
评分与 ground truth 解析再根据 `test_chains` / `answer_specs` 把它们归回 update case，
不再额外引入新的 verify 前缀。
例如：

- `schedule_setup:` / `schedule_recall:`
- `preference_setup:` / `preference_recall:` / `preference_update:`
- `procedural_setup:` / `procedural_recall_explicit:` / `procedural_recall_implicit:` / `procedural_update:`
- `reasoning_recall:`（题面是 domain，评分答案落在 label，setup 只提供 evidence）
- `avoidance:`

修改 stage 前缀、prompt 路由或 truth 触发规则时，要一起检查：

- `docs/PROMPT_ROUTING.md`
- `miletalk/evaluation/runtime/answer_capture.py`
- `miletalk/evaluation/cases/resolver.py`
- reviewer / scoring 相关测试

---

## 9. 关键入口文件

| 主题 | 先看这里 |
| --- | --- |
| CLI 入口 | `scripts/run_all.py` 与 `scripts/*_workload.py` / `scripts/benchmark_*.py` 等独立脚本 |
| workload 构建 | `miletalk/evaluation/workload_build/builder.py` |
| 冻结 workload 模型 | `miletalk/evaluation/workload.py` |
| runtime 编排 | `miletalk/evaluation/runtime/orchestrator.py` |
| session 执行 | `miletalk/evaluation/runtime/session_runner.py` |
| answer capture | `miletalk/evaluation/runtime/answer_capture.py` |
| reviewer | `miletalk/evaluation/review/reviewer.py` |
| 正式评分 | `miletalk/evaluation/review/scoring.py` |
| 输出产物 | `miletalk/presentation/output_manager.py` |
| 助手接口与工厂 | `miletalk/assistants/interface.py`, `miletalk/assistants/__init__.py` |
| 提示词路由 | `docs/PROMPT_ROUTING.md` |

---

## 10. 最容易写错的地方

- 把 `eval` 写成“在线随机生成脚本”的流程。当前不是。
- 把 `reviews.json` 的 session 统计当成正式 benchmark 总分。正式总分看 `scoring_report.json`。
- 把 scenario 写成助手拥有的业务输入。当前由框架控制。
- 改 workload、`test_chains`、`answer_specs` 或序列化结构时漏掉 round-trip 验证。
- 改 reviewer / scoring 却不更新 `docs/EVALUATION_SYSTEM.md` 和 presentation 展示。
