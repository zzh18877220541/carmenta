# 端侧/具身设备统一记忆评测 + VehicleMemBench 精读

---
接收到的任务：精读 VehicleMemBench 全文并与 MileTalk 对比；调研端侧/具身设备记忆 benchmark 全景，判断"统一端侧记忆评测"是否空白
任务目的：评估 MileTalk 是否扩展到"端侧设备统一记忆评测"，并摸清最直接竞品 VehicleMemBench 的方法与差异
最终的成果：确认"跨端侧统一记忆评测"高度空白；VehicleMemBench 与 MileTalk 互补而非替代，MileTalk 在地图/导航沙盒+主动服务+C1-C7 上有独占优势
---

## 一、VehicleMemBench 精读（arXiv:2603.23840, 2026-03，中科大+讯飞+厦大+国科大）

最直接竞品。讯飞产业背景，偏工业实战。

### 核心命题
车载 agent 从"助手"→"长期陪伴者"，需建模多用户偏好（司机+乘客）、处理偏好冲突 + 偏好时间演化。现有 benchmark 卡在单用户静态 QA。

### 数据构造 5 阶段流水线
1. Persona 生成：Persona-Hub 精英子集，100 组×3 用户，LLM 精炼成结构化画像，人工质检留 50 组
2. 事件链构造：5 类偏好动态 = **它的能力分类**：preference conflict / coreference resolution / conditional constraint / state shift / error correction
3. 时间交织：多偏好线按时间戳交织成统一时间线
4. 对话生成：事件→多轮对话（直接指令/乘客互动/隐式偏好）+ 人工核验
5. QA 生成：仅车内功能事件链生成 query + 可执行参考工具调用 + 仿真验证目标状态

规模：500 query / 50 场景，每场景 10 query 共享 80+ 事件长历史，30 事件链/场景。

### 仿真环境 + 评测（最强处）
- 基于 VehicleWorld(EMNLP 2025)：23 设备类 / 111 可执行 API，结构化状态+动作+参数约束
- **状态对齐评分（无 LLM-judge 无人工）**：执行参考工具得 v_ref，对比 agent 的 v_pred
  - ESM (Exact State Match)：严格全匹配
  - Field-F1 / Value-F1：改对哪些字段 vs 字段值也对
  - 效率：Calls、MemToken
- 三维度拆解：Overall / Tool Usage(给 Gold Memory 隔离工具) / Memory Capability = ESM_auto/ESM_gold（隔离纯记忆）

### 关键实验发现
- Gold Memory 表现好，自主记忆暴跌（Gemini-3-Pro 90.6→64.8）
- Field-F1 vs Value-F1 差距大 = 自主记忆只记粗粒度偏好，记不住精确值
- **通用记忆系统(Mem0/MemOS/LightMem)often 不如简单领域定制基线**——给记忆社区的警告
- 最难 conditional constraint，preference conflict 反而较易

## 二、MileTalk vs VehicleMemBench 逐维度对比

| 维度 | VehicleMemBench | MileTalk | 局面 |
|---|---|---|---|
| 多用户 | ✅ 核心 | 单用户为主 | ❌ 被压制 |
| 评分客观性 | ✅ 状态对齐无 judge | AnswerStore+LLM-judge | ⚠️ 被质疑 |
| 能力分类 | 5 类偏好动态 | C1-C7 七类 | ✅ 更系统 |
| 地图/导航 | ❌ 仅车机状态无地理 | ✅ 离线世界沙盒含导航 | ✅✅ 独占 |
| 主动服务 C6 | ❌ 全被动 | ✅ 主动提醒/预设 | ✅✅ 独占 |
| 拒答幻觉 C7 | ❌ 不评 | ✅ 校准维度 | ✅ 有 |
| 程序性记忆 C5 | ❌ 不评 | ✅ 工作流学习 | ✅ 有 |
| 数据真实性 | 讯飞产业+人工质检 | 待加强 | ⚠️ 略弱 |

### MileTalk 独占优势（可打的牌）
1. **离线世界沙盒含地图/导航**——VehicleMemBench 完全无地理世界，导航类记忆(C1 地点/C3 地址更新)它结构上做不到
2. **主动服务 C6**——它 100% 被动响应 query，无 agent 主动行为
3. **C5/C7**——程序性、拒答校准它都不评
4. **C1-C7 系统 taxonomy** 覆盖比它 5 类偏好动态更广

### 必须正视的硬伤
1. **状态对齐 vs LLM-judge**：它赢在客观可复现，审稿必问"为什么还用 judge"。**反击点：MileTalk 车机沙盒已支持状态对齐，可在车控任务上改用状态对齐，LLM-judge 只留开放文本类**（对应 TODO"能否支持非 LLM-judge 测试"）
2. **多用户是它护城河**：MileTalk 要么补多用户，要么明确聚焦单用户深度（导航/主动服务），把多用户列为正交扩展

### 结论
两者互补非替代。它深耕"多用户车机状态偏好"，MileTalk 深耕"含地理世界 memory-to-action + 主动服务 + 能力全谱"。差异化站得住，但需打满三张独占牌 + 想清 LLM-judge 辩护。也印证：抬升到"端侧统一"可彻底跳出正面比较。

## 三、端侧/具身设备记忆 benchmark 全景（判断统一框架空白）

### 结论：跨端侧统一记忆评测"高度空白"
每个单设备域 2025-2026 都有专门记忆 benchmark（且 2026 爆发），但"把多种端侧设备统一评测"无人做。最接近的 AMA-Bench 是应用域拼盘非设备形态统一。

### 各域竞品
- **机器人/具身（最拥挤 6 个）**：RoboMME(ICML26)、RoboMemArena、FindingDory、3DMem-Bench、LMEE(CVPR26)、LIBERO-Mem(AAAI26)、Chameleon
- **手机/GUI（2026 爆发 5 个）**：MemGUI-Bench、AndroTMem、KnowU、STAMP/Memory-World、MementoGUI
- **家居/IoT**：MemHome(Memory-to-Control gap)、PersonalHomeBench
- **可穿戴/lifelog**：LifeDialBench(ACL26，在线评测防 temporal leakage)
- **通用/跨域**：AMA-Bench、Memora、PerMemBench、MemoryCD、LongMemEval、LoCoMo、MemoryAgentBench

### 统一框架的独占差异化空间（单域结构上做不到）
1. **跨设备记忆一致性链**：车→家 IoT→手机→可穿戴，同一记忆跨端一致性/冲突/断连重试
2. **端侧约束作为一等公民**：存储/算力/带宽/隐私分区/端云拆分
3. **在线时序因果评测**（防 temporal leakage，扩到多设备）
4. **统一记忆 taxonomy → 统一可验证动作**

### 战略选择
- 方案A：守住车载做深（船小好调头，半年可投，但车载窗口收窄）
- 方案B分阶段（推荐）：framing 抬到"端侧统一记忆评测"，v1 只实现车载+家居两域+车→家跨端链，其他域列为可扩展
- 方案B激进：全设备统一（卡位大，周期长）

## 风险与不确定项
- VehicleMemBench 是否中稿未知（v1 2026-03）
- 各单域 benchmark 的开源/数据状态需逐个核验（多数 2026 论文标"将开源"）
- 方案B需证明"统一"非拼盘，靠跨设备一致性链——这是 novelty 成败关键
- 4 个领域的深度子调研进行中（机器人/GUI/家居可穿戴/通用），结果将补充此记录

## 来源
- VehicleMemBench: arxiv.org/abs/2603.23840, github.com/isyuhaochen/VehicleMemBench, HF: callalilya/VehicleMemBench
- VehicleWorld: aclanthology.org/2025.findings-emnlp.23
- 端侧各域见上一条 discovery 记录的来源清单
