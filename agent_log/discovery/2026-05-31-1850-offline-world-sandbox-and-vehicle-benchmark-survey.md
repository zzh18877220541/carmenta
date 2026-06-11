# 离线世界沙盒 + 车载记忆 Benchmark 外部调研

---
接收到的任务：深挖 OSM+ 与 DeliveryBench 的实现，并调研车载场景 benchmark（尤其是合成离线地图的）
任务目的：为 MileTalk 的离线世界沙盒（world_sandbox.py：程序化虚拟城市 POI + 路网 + 路由）提供架构参照；同时为投稿摸清同类竞品与差异化
最终的成果：确认 2 个直接竞品（VehicleMemBench / CAR-bench）必须正面对标；确立"合成生成 + OSM-like schema + 本地路由 + 可审计 episode"的沙盒方案
---

## 调研范围

- DeliveryBench (github.com/SimWorld-AI/DeliveryBench, commit af7146c9) + 内嵌 SimWorld citygen
- OSM+ (github.com/SJTU-CILAB/OSM-dataset, arXiv 2512.06743)
- 2023-2026 车载 / 城市导航 / 合成地图 / 长期记忆 agent benchmark

---

## 一、最关键发现：两个直接竞品（投稿前必读）

### VehicleMemBench (2026, arXiv:2603.23840) —— 与 MileTalk 正面撞题
- 多用户车载长期记忆评测，可执行车载仿真环境
- 23 个 tool modules / 111 个可执行车载 API；每场景平均 80+ 历史记忆事件
- 评测：长期记忆（多用户、偏好演化）+ 记忆检索/更新 + 工具调用 + 状态一致性（目标状态 vs 实际状态客观评测）
- 代码：github.com/isyuhaochen/VehicleMemBench
- **与 MileTalk 关系**：这是最直接的同类。差异化要点：MileTalk 强调冻结 workload + C1-C7 能力分类 + 主动服务/拒答校准 + 离线世界沙盒；VehicleMemBench 偏多用户 + API 状态对齐。必须明确边界。

### CAR-bench (2026, arXiv:2601.22027, ACL 2026 Main) —— 车载工具 agent + 离线城市数据
- 全合成独立评测环境，LLM-simulated user + 58 工具 + 19 条车载 policy
- 静态离线数据库：48 城市、13 万 POI、170 万 routes（**正是离线世界数据的范例，且零实时地图 API**）
- 评测：多轮工具链、政策合规、不确定性处理（澄清）、能力边界（不瞎编）、一致性 Pass^k
- 代码：github.com/CAR-bench/car-bench
- **与 MileTalk 关系**：证明"离线城市数据 + 可执行工具"路线可行且被顶会接受；其"不瞎编 / 能力边界"维度与 MileTalk 的 C7 校准/幻觉抵抗重叠，需对标。

### 其他车载相关
- VehicleWorld (EMNLP 2025 Findings, OpenMOSS)：座舱 30 模块/250 API/680 属性，state-based function call，记忆弱
- Automotive-ENV (2025, arXiv:2509.21143)：车机 GUI 多模态 + geo-aware + 安全约束任务
- Audio2Tool (2026)：语音→工具调用，含 smart car 域

## 二、合成城市 / 离线世界参照

- **LogiCity** (NeurIPS 2024 D&B, arXiv:2411.00773)：最明确的"可配置规则生成城市式环境"，抽象城市网格 + 一阶逻辑规则，长程决策。合成世界设计的最佳参照。
- CityBench (2024, arXiv:2406.13945, 清华)：离线整合 OSM/街景/活动数据 + CitySim 城市模拟 + 13 城市多任务
- USTBench (ICLR 2026)：交互城市环境 + 能力拆维（understanding/forecasting/planning/reflection），对"记忆能力是否拆维"有借鉴
- MobileCity (2026 EACL)：tile-based 合成城市 + 低 token 离散行动
- 真实城市离线数据集类：AgentNav/CityNav (EACL 2026)、CitySeeker (2025)、PReP (2024)

> 重要结论：检索范围内"纯程序化生成城市地图"的 benchmark 很少（LogiCity 最明确），多数城市导航 benchmark 用真实 OSM/街景做离线数据集。MileTalk 走"合成虚拟世界"在这个维度上有空间。

## 三、DeliveryBench 实现可借鉴点（沙盒主骨架）

**两段式生成**（强烈推荐照搬）：
- Stage 1 geometry：`generate_city_layout.py` 生成 roads/buildings/elements/routes/progen_world（道路 state machine + 沿路建筑 + quadtree 碰撞检测）
- Stage 2 semantic：`enrich_deliverybench_map.py` 给建筑随机打 poi_type 标签（restaurant/store/rest_area/hospital/car_rental）+ 公交路线（roads 端点图随机游走）+ 路侧充电站

**关键数据结构**：
- roads.json：`{start:{x,y}, end:{x,y}, is_highway}`（米）
- buildings.json：`{center, rotation, type, bounds, segment_assignment}`
- progen_world.json：UE world nodes（厘米，米×100 确定性变换）

**运行时多图建模**（vlm_delivery/map/map.py）：
- centerline → 派生 sidewalk/crosswalk/endcap 可走图（graph_full）+ 车道图（graph_drive）
- POI 锚点模型：poi_node + dock_node（正交投影到路）+ door_node，用 aux_perp 边连接 → "从路网走到建筑入口"变成图上确定路径
- road_name 稳定生成 = 叙事/记忆锚点（同 seed 同命名）
- waypoint spacing（默认 50m）= 状态抽象 knob，影响路径粒度/记忆条目/token 成本

**seed 三层**：world_seed（城市）+ semantic_seed（POI/事件分布）+ episode_seed（初始条件）
**episode 持久化**：RunRecorder 把状态流结构化（非纯文本日志）= 记忆评测 ground truth

## 四、OSM+ 可借鉴点（数据建模 + 复现治理）

**三表骨架**（schema 借鉴，内容用合成，避免 ODbL）：
- node：osmid, x(lon), y(lat), node_type, tags
- split_edge：osmid, osmid_start, osmid_end（边 = (u,v)，路网图骨架）
- fulltag_edge：道路属性（highway/oneway/lanes/maxspeed...）

**复现治理**：固定 snapshot（OSM+ 用 March 2026 快照）+ 版本化（HF revision 锁 commit）→ 论文引用某 revision 即可复现
**查询方式**：OSM+ 本质是"云表 + SQL"，建议本地化为 SQLite/DuckDB/Parquet + bbox/nearest/subgraph 算子

**ODbL 合规**（若用 OSM 数据）：署名"© OpenStreetMap contributors" + Share-Alike（衍生数据库须同许可发布）+ 训练集若是 substantial extraction 也算 Derivative Database。**结论：零版权风险最稳妥做法是不引入 OSM 内容，只借鉴 schema/系统设计。**

## 五、推荐方案

**"OSM-like schema + DeliveryBench-like generator/enrichment + 本地 query/router + 可审计 episode 产物"**

- 数据建模：借 OSM+ 三表（node/split_edge/fulltag_edge），但字段精简、内容合成
- 生成流水线：照搬 DeliveryBench 两段式（geometry → semantic enrichment），POI 分布从 random 升级为 gravity model
- 运行时图：借 DeliveryBench 的 walk/drive 多图 + door/dock/aux_perp 锚点模型
- 复现治理：借 OSM+ 的 snapshot/revision（world_seed + generator_version + schema_version + hash）

最小 schema：WorldMeta / RoadSegment / Node / POI / RouteCache（详见正文调研附录字段清单）

## 风险与不确定项

- OSM+ 六表的"官方字段级 schema"在开源仓库侧只有 split_pipeline.py 的 legacy columns 为硬证据；roadnet-only 三表的精确过滤规则需读 arXiv Appendix A 确认
- SimWorld UE 资产导入（.pak 插件）流程需对照 SimWorld 主仓库；MileTalk 若纯做文本/数据沙盒可不涉及 UE
- VehicleMemBench / CAR-bench 的具体评测口径需进一步读论文，确认与 MileTalk 的 C1-C7 不是简单重叠

## 来源

- DeliveryBench: github.com/SimWorld-AI/DeliveryBench (commit af7146c9)
- OSM+: github.com/SJTU-CILAB/OSM-dataset, arxiv.org/html/2512.06743
- VehicleMemBench: arxiv.org/abs/2603.23840, github.com/isyuhaochen/VehicleMemBench
- CAR-bench: arxiv.org/abs/2601.22027, github.com/CAR-bench/car-bench
- VehicleWorld: aclanthology.org/2025.findings-emnlp.23, github.com/OpenMOSS/VehicleWorld
- LogiCity: arxiv.org/abs/2411.00773, github.com/Jaraxxus-Me/LogiCity
- CityBench: arxiv.org/html/2406.13945, github.com/tsinghua-fib-lab/CityBench
- USTBench: arxiv.org/html/2505.17572, github.com/usail-hkust/USTBench
- ODbL: opendatacommons.org/licenses/odbl/odbl-10.txt, openstreetmap.org/copyright
