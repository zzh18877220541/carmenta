# 离线沙盒地图：论文做法对比 + MileTalk 替换高德 API 的设计提案

---
接收到的任务：构建离线沙盒地图替换高德 API（实时 API 不符合 benchmark 精神），调研相关论文的做法，提出优化方案或更适合本项目的提案
任务目的：为 world sandbox 落地给出可执行的设计决策，明确论文界主流路线、本项目实际 API 需求面、以及差异化机会
最终的成果：确认论文界三条路线（快照固化 / 真实骨架+合成内容 / 纯程序化生成）；盘点出 MileTalk 实际只需 4 个查询能力 + 1 个路线能力；推荐"合成虚拟城市 + 在线图路由"方案（CAR-bench 的内容合成 × DeliveryBench 的程序化生成 × 本项目特有的 polyline 位置仿真），并给出 4 个超越竞品的优化点
---

## 调研范围

- 前续调研复用：`2026-05-31-1850-offline-world-sandbox-and-vehicle-benchmark-survey.md`（DeliveryBench / OSM+ / LogiCity / CityBench 已深挖，本次不重复）
- 本次新增：TravelPlanner (ICML 2024) 沙盒构建细节、CAR-bench (arXiv:2601.22027) 离线数据库构建方法（HF dataset 表结构实锤）、VehicleMemBench (arXiv:2603.23840) 环境构建管线
- 代码库内部：高德 API 全使用面盘点（explore agent 全量扫描，结论见附录 A）

## 一、论文界的三条路线

### 路线 1：真实数据快照固化（TravelPlanner / OSM+ / CityBench）

**TravelPlanner (ICML 2024)** 的做法最典型：
- 从互联网爬取真实数据（航班/餐厅/景点等约 400 万条），**爬取后修改**（增删改 key/value）以规避数据污染
- Google Distance Matrix API 只调用一次，结果存库 → 固定数据集
- 所有 agent 通过 6 个工具访问同一个静态封闭沙盒（"static and closed sandbox environment for consistent and unbiased evaluations"）
- 评测时若 plan 引用了沙盒外的信息直接判负（"Within Sandbox" 是硬约束）

优点：真实感强、成本低。缺点：**数据污染无法根除**（真实 POI 在模型预训练语料里）、版权/ToS 风险（高德数据再分发明确违反其服务条款）、无法随 benchmark 公开发布。

### 路线 2：真实骨架 + 合成内容（CAR-bench，最接近本项目需求）

**CAR-bench (arXiv:2601.22027, ACL 2026)** 的离线地图数据库构建方法（HF dataset 实锤表结构）：
- **城市层**：48 个真实欧洲城市坐标（Pareto Software simplemaps，CC BY 4.0）做地理锚点
- **POI 层**：130,693 个 POI，8 大类，**结构由代码生成、名称由 LLM 生成**（"primarily code-generated for structural consistency, while superficial attributes were LLM-generated to enhance realism without affecting reliability"）
- **路线层**：~176 万条**预生成路线查表**（mock_routes_index 1,763,870 行），每对连接给 3 个备选（距离/时长/道路规格与地理约束一致），不做实时路由
- 复现治理：全部数据冻结上 HF，代码基于 τ-bench

关键设计原则：**"代码管结构、LLM 管表皮"** —— 结构一致性（参照完整性、地理约束）由程序保证，真实感（名称、文化特色）由 LLM 一次性生成后冻结。

局限（对 MileTalk 而言）：路线是离散查表，**没有 polyline、不支持任意中途坐标为起点** —— 而 MileTalk 的 `advance_stage()` 位置仿真恰恰依赖 polyline 采样。

### 路线 3：纯程序化生成（DeliveryBench / LogiCity）

前续调研已深挖（见 2026-05-31-1850 正文），要点回顾：
- DeliveryBench 两段式：geometry（道路状态机 + 沿路建筑 + quadtree 碰撞）→ semantic（POI 打标 + 公交线）
- 运行时多图：centerline 派生可走图/车道图；POI 用 poi/dock/door 三节点锚定到路网
- seed 三层：world_seed / semantic_seed / episode_seed；道路名确定性生成 = 记忆锚点
- LogiCity：抽象网格 + 一阶逻辑规则，最纯粹但真实感最弱

### 竞品 VehicleMemBench 怎么处理地图？

精读其构建管线（arXiv:2603.23840）：环境改编自 VehicleWorld，核心是**车内设备状态**（23 工具模块），导航只是状态模块之一，**没有真实地图数据层**——没有路网、没有 POI 库、没有路由。评测靠"目标状态 vs 实际状态"比对。
→ **结论：地图沙盒是 MileTalk 相对 VehicleMemBench 的实质差异化资产**，不是补课。

## 二、MileTalk 的实际需求面（代码库盘点结论）

全量扫描后（详见附录 A），替换高德只需覆盖 **4 查询 + 1 路线**：

| 能力 | 对应 amap 方法 | 时期 | 关键约束 |
|---|---|---|---|
| POI 关键字搜索 | `search_poi` / `geocode` | 构建期 + 运行期 | 运行期关键词由助手自由提出，需模糊匹配 |
| POI 分类搜索 | `search_poi_by_type` | 构建期为主 | residential/office/school/car_dealer 等，每城每类 ≥50 条 |
| 周边搜索 | `search_poi_around` | 运行期 | 坐标+半径，需 distance 排序 |
| 驾车路由 | `plan_driving_route` | 构建期 + 运行期 | **polyline ≥3 点是位置仿真核心输入**，起点可为路线中任意坐标 |
| 路况查询 | （已不走高德） | 运行期 | 现由 WorldKnowledgeAgent LLM 模拟，主观不可审计 |

两个时期约束不同：
- **workload 构建期**（location_planner / profile_generator / helpers 预填充）：必须确定可复现（seed 固定 → 同一 workload 多次构建一致）
- **评测运行期**（start_navigation / search_poi 工具 / navigation_runtime）：必须能响应任意自由查询，合理即可

现状要点：
- 不存在任何沙盒雏形代码；`enable_cache` 基建存在但未启用
- `data/benchmark/profiles.yaml` 的 10 个档案地址是**已固化的真实高德地址** → 迁移时需在合成世界中重新生成（P0 依赖）
- `query_traffic` 已经不调高德，走 LLM 模拟 → 沙盒化是改善而非倒退的机会

## 三、推荐提案：合成虚拟城市 + 在线图路由

### 3.1 路线选择

**否决路线 1（快照固化）**：虽然 `enable_cache` 基建现成、改造最小，但 (a) 高德数据无法随 benchmark 发布（ToS + 版权），(b) 真实 POI 名进过预训练语料，助手可以绕过工具/记忆直接从参数知识作答，污染记忆评测——这正是"不符合 benchmark 精神"的根源；(c) 任意运行期查询无法保证缓存命中。

**否决纯 CAR-bench 式路线查表**：176 万条预生成路线解决不了 polyline 和"任意中途坐标起点"，而这是 MileTalk 位置仿真的硬需求。

**推荐：路线 2 × 路线 3 杂交** —— CAR-bench 的"代码管结构、LLM 管表皮" + DeliveryBench 的程序化路网 + 本项目特有的在线图路由：

```
┌─ 构建期（一次性，离线，seeded）──────────────────────┐
│ world_generator.py                                    │
│  Stage 1 geometry: 程序化路网（环线+放射+网格扰动，    │
│           道路状态机简化版），节点/边 + 道路等级/限速   │
│  Stage 2 semantic: 分区模型（住宅/商务/商业区）放置 POI │
│           POI 中文名 LLM 批量生成一次 → 冻结           │
│  产物: data/world/<city>/ (nodes/edges/pois, OSM-like  │
│        三表精简 schema + world_meta 含 seed/version/hash)│
└──────────────────────────────────────────────────────┘
┌─ 运行期（纯本地，零网络）────────────────────────────┐
│ SandboxMapClient（与 AMapClient 同签名，4+1 方法）      │
│  - search_poi: 名称/别名/分类 倒排 + 字符 n-gram 模糊   │
│  - search_poi_by_type / around: 分类索引 + 网格空间索引 │
│  - plan_driving_route: networkx A* on 路网图            │
│      → polyline = 真实边序列坐标（天然支持任意中途起点）│
│      → duration = Σ(边长/道路等级限速 × 时变拥堵系数)   │
│      → via_roads = 确定性道路名（seed 稳定 = 记忆锚点） │
│  - query_traffic: 确定性拥堵场 f(edge, time_of_day,     │
│      episode_seed) → 替换 LLM 模拟，可审计              │
└──────────────────────────────────────────────────────┘
```

### 3.2 关键设计决策

1. **城市命名**：保留真实城市名（杭州/上海/北京/深圳/广州/成都）做语义锚点（用户档案、场景语义都引用它们），但**区/路/POI 全合成**。这是 CAR-bench 的做法（真实城市坐标 + 合成 POI 名），既保留"在杭州生活"的叙事真实感，又保证助手无法从参数知识作弊。
2. **接口形态**：定义 `MapProvider` 协议（4+1 方法，返回现有 `POIResult`/`RouteResult` dataclass 不变），`SandboxMapClient` 实现之；调用方只改 `get_amap_client()` → `get_map_provider()` 一处工厂。13 个调用方的字段消费面（附录 A）全部兼容，改造面最小。
3. **规模**：每城路网 1-2k 节点、POI 2-5k 条足够（CAR-bench 的 130K 是为 48 城选择题式任务服务的；MileTalk 每场景只需覆盖搜索语义 + 足量干扰项）。全部数据 < 20MB，可直接进 git。
4. **seed 分层**（照搬 DeliveryBench）：`world_seed`（路网+POI 结构）/ `semantic_seed`（名称分配）/ `episode_seed`（拥堵场、随机起点）。world_meta 记 generator_version + content hash，对齐 OSM+ 的 snapshot 治理。
5. **存储**：JSON/Parquet 静态文件 + 启动时载入内存（networkx 图 + dict 索引）。规模小，不需要 SQLite；空间索引用均匀网格分桶即可。

### 3.3 超越竞品的 4 个优化点（论文卖点）

1. **连续位置仿真**：CAR-bench 路线是查表、无 polyline；MileTalk 在线图路由 + polyline 采样使"车辆沿真实路网移动、周边搜索结果随位置变化"成立——这是车载长期记忆评测里"地点-记忆绑定"测试链（C 系能力）的物理基础。
2. **可审计的确定性路况**：把 `query_traffic` 从 WorldKnowledgeAgent（LLM 现编，不可复现）换成确定性拥堵场。直接回应 VehicleMemBench 调研中记下的"LLM-judge 客观性"硬伤，也对齐其 state-based 评测的客观性主张。
3. **记忆锚点清单（anchor manifest）**：world generator 在生成时显式输出"可混淆 POI 对"（同品牌多分店、近音名）与稳定道路名清单，供 screenwriter/testchain 绑定记忆测试用例。把沙盒从"被动环境"升级为"评测设计的供给侧"——检索范围内无任何竞品这么做。
4. **零版权 / 可发布**：全合成内容无 ODbL/高德 ToS 负担，世界数据可与 benchmark 一起公开（CAR-bench 证明该路线被顶会接受）。

### 3.4 迁移顺序建议（后续实现任务拆分）

1. P0：world generator + 6 城世界数据冻结（含 LLM 批量起名）
2. P0：`MapProvider` 协议 + `SandboxMapClient` + 工厂切换；`profiles.yaml` / `data/runtime/user_profile.json` 在合成世界中重新生成
3. P1：路由引擎接 polyline 位置仿真（navigation_runtime / session_runner 回归）
4. P2：确定性路况场替换 WorldKnowledgeAgent 的 query_traffic 路径；anchor manifest 接 screenwriter
5. 每步对照 `tests/` 现有套件 + workload round-trip 兼容检查

## 结论

- 论文界主流是三条路线；与"benchmark 精神"（封闭、可复现、防污染、可发布）最匹配的是 CAR-bench 式合成内容 + DeliveryBench 式程序化结构
- MileTalk 实际 API 需求面很窄（4 查询 + 1 路线），但 polyline/任意起点这一硬需求排除了纯查表方案，必须做在线图路由——这反而成为相对 CAR-bench 的差异化
- 地图沙盒对 VehicleMemBench 是不存在的层，对 MileTalk 是可写进论文的资产

## 可借鉴点速查

- CAR-bench："代码管结构、LLM 管表皮"、真实城市名锚点 + 合成内容、数据冻结发布
- DeliveryBench：两段式生成、seed 三层、确定性道路命名、POI 锚点模型
- OSM+：三表 schema 精简版、snapshot/version/hash 复现治理
- TravelPlanner："Within Sandbox" 硬约束思想（助手引用沙盒外地点可作为幻觉信号）

## 风险与不确定项

- LLM 批量生成中文 POI 名的质量/重名控制需要一次试产验证（CAR-bench 未公开其去重策略）
- `profiles.yaml` 已固化的真实地址迁移会改变 benchmark 数据 → 影响已有 workload 的 round-trip 兼容，需要一次性版本切割
- 合成路网的 duration 估算（限速×拥堵系数）与高德真实 ETA 的分布差异是否影响场景时间编排（time_scheduler），实现期需抽查
- 本次为纯调研，未做代码执行类验证

## 来源

- TravelPlanner: arxiv.org/abs/2402.01622, github.com/OSU-NLP-Group/TravelPlanner（沙盒构建：爬取后修改 + Distance Matrix 快照固化）
- CAR-bench: arxiv.org/abs/2601.22027, huggingface.co/datasets/johanneskirmayr/car-bench-dataset（表结构实锤：mock_pois 130,693 / mock_routes_index 1,763,870）
- VehicleMemBench: arxiv.org/abs/2603.23840, github.com/isyuhaochen/VehicleMemBench（环境改编自 VehicleWorld，无地图数据层）
- DeliveryBench / OSM+ / LogiCity / CityBench：见 `agent_log/discovery/2026-05-31-1850-offline-world-sandbox-and-vehicle-benchmark-survey.md`

---

## 附录 A：高德 API 使用面盘点（explore agent 全量扫描摘要）

**amap_client 公开方法**（miletalk/core/amap_client.py）：`search_poi`(L373) / `search_poi_by_type`(L473) / `search_poi_around`(L526) / `geocode`(L639，内部即 search_poi) / `plan_driving_route`(L725) / `query_traffic_road`(L854，工具层未用) / `query_traffic_circle`(L925，未用)；另有模块级导航位置状态函数组（L1067-1197，纯内存，无网络依赖，沙盒化时保留不动）。

**调用方矩阵**（13 处）：

| 调用方 | 方法 | 时期 | 无 key fallback |
|---|---|---|---|
| core/address_provider.py L214/240/285 | search_poi_by_type / search_poi | 构建期 | 无，直接抛 ValueError |
| profile_generator.py L198 | search_poi(学校) | 构建期 | 捕获后 None |
| agents/location_planner.py L338/354/401/434 | geocode / around / by_type | 构建期 | 返回 None，脚本无坐标 |
| pipeline/helpers.py L78 | plan_driving_route | 构建期 | 直接 return，stage 无坐标 |
| pipeline/navigation_runtime.py L78-237 | geocode / around / by_type / route | 运行期 | 硬编码 (120.153576, 30.287459) |
| pipeline/session_runner.py | 仅状态函数 | 运行期 | 无网络依赖 |
| pipeline/orchestrator.py L206 | get_current_location | 运行期 | None |
| assistants/protocol_server.py L148 | set_stage_locations | 运行期 | 无 |
| core/tools_navigation.py start_navigation L83 | search_poi + route | 运行期 | `{"mode":"simulated"}` |
| core/tools_navigation.py search_poi 工具 L221 | search_poi | 运行期 | 空结果+"服务暂不可用" |
| core/tools_navigation.py search_poi_around 工具 L328 | search_poi_around | 运行期 | 同上 |
| core/tools_navigation.py query_traffic L391 | （WorldKnowledgeAgent，不走高德） | 运行期 | 天然可用 |
| presentation/formatters/console.py L139 | 仅展示数据来源标签 | 展示 | - |

**字段消费面**：POIResult 用到 name/address/city/district/type_name/location/tel/distance/rating/cost/business_area；RouteResult 用到 distance_meters/duration_seconds/via_roads/polyline（polyline 被 `build_stage_locations_from_route` L1200 采样为 stage Location，是位置仿真核心）。

**现有本地资产**：data/benchmark/profiles.yaml（10 档案，已固化真实地址）、data/runtime/user_profile.json、scenarios.yaml（仅语义 origin/destination，无坐标）；address_cache 基建存在未启用；无任何沙盒雏形代码。
