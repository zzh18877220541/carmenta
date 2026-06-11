# MemHome

> **一句话**：智能家居记忆 benchmark，提出并诊断 **Memory-to-Control gap（记忆到控制的鸿沟）**——模型"记得对但控错"的系统性失败。要求模型不仅记住偏好，还要把记忆转成**严格正确**的设备控制指令（add/update/delete/use/no-memory）。最贴 memory-to-action，但单家居域、无跨端、无导航/主动/程序性。
>
> 论文：arXiv:2604.10110《Trust Your Memory: Verifiable Control of Smart Homes through RL with Multi-dimensional Rewards》（2026-04）｜代码：未找到（论文称"will be open-sourced soon"）｜单位：美的集团 AI 研究中心

---

## 1 领域
单家庭/会话为单位的 smart home。环境复杂度高：平均 14.84 房间（max 16）、117 设备（max 129）。输入 = `(query q_t, dialogue history d_t, room layouts+devices c_t, memory state M_t)`。

## 2 工具/动作
- **不是可执行 API，而是带前缀的文本协议**，由 memory bank 按前缀执行：
  - `memory: <content>` — 写入/更新记忆（add/update 共用）
  - `memory: delete <content>` — 删除记忆
  - `rewrite: <rewritten device control command>` — 用记忆重写控制指令
  - `no-rewrite` — 不涉及记忆
- 控制语义一致性要求（判错点）：设备目标+房间作用域（"开空调" vs "开客厅空调"）、操作类型+参数、条件触发 vs 并列动作（"开洗衣机时设 40°C" vs "开洗衣机并设 40°C"）、拒绝记忆敏感信息。

## 3 动静态（Dynamics）
- **3A = frozen**：从真实日志切分构造成独立样本，session 起始固定 devices/room layouts/候选记忆/对话历史。
- **3B = 离线**：被测 history 来自匿名化长期交互日志，人工 curate+annotate 预生成，agent 不参与构建。
- **3C = off-policy**：user utterances 来自固定日志/样本；评测只对"最后一轮输出"做比较，无自适应 user。

## 4 记忆类型
- **Memory-to-Control gap 概念**（核心）：现有 benchmark 要么测即时控制、要么测 open-domain recall，导致"记得对但控错"的失败不被揭示。
- add/update：`memory: <content>`，用户跨天 "express/revise/revoke" 偏好。
- delete：`memory: delete`，Memory State Change 类含 memory deletion。
- use：`rewrite:`，retrieve 已有记忆并据此重写 query。
- 显式分类 Memory Use / Memory State Change / No-Memory，把"写/删/用/不触发"变成可评测维度。

## 5 评分 + ground truth
- **GT = 人工标注**：每轮标注 memory state change、依赖哪些 memory entries、任务类型、ground-truth output。三标注交叉验证。
- **评分**：不是执行 device API 比 state diff，而是对模型输出的"device control command 文本"与 GT 做一致性评估：
  - Text similarity：token-level F1 + BLEU-1（中文按单字 token）
  - **LLM-as-Judge（主指标）**：双裁判 Yes/No，不一致用第三裁判
  - 仅 Memory Use / Memory State Change 做内容级评估，No-Memory 不做
- 注：它的"verifiable"来自严格一致性判据+人工 GT，不是真执行到仿真器再对齐 state。

## 6 数据构造
- 数据源：匿名化真实长期交互日志（real-world）。
- pipeline：① 人工 curate+annotate 日志 → MemHomeLife；② 从中按 session 切分、固定环境、组装候选记忆（含 target + non-target 干扰）→ MemHome；③ 从真实不满意日志抽难例（多竞争记忆+口语化）；④ 交叉验证 QC。
- 规模：MemHome 共 1945 样本（80% train / 389 held-out eval）；MemHomeLife 平均 14.3 turns（max 33）、跨度平均 11 天（max 2626 天≈7年）、7.2 sessions（max 13）。

## 7 开源
**未开源**，承诺 "soon"。github/HF 链接未找到。单位美的。venue：arXiv preprint。

## 8 时间尺度 + 防泄漏
- 时间尺度：MemHomeLife 跨天长期（平均 11 天，最长 2626 天）；MemHome 短期历史平均<1 turn。
- 有 held-out eval set；更细 anti-leakage 细则未找到。

## 9 被测对象 + baseline
baseline：Mem0、Memory-R1。backbone：Qwen3-4B/8B。关键数字：PRISM（其方法）在 8B 上比 Mem0 最高 +15.43% overall accuracy；在线 A/B Task Completion Rate +1.34%。

## 10 失败归因
- Memory-to-Control gap 本身是诊断目标（记得对、控错）。
- 数据分 No-Memory / Memory Use / Memory State Change，可定位"不该用却用了/该用没用/该改没改"。
- 但**无独立 retrieval 评测**，fail-to-extract vs fail-to-recall vs fail-to-control 三分法做不到全自动分解（未找到）。

## 11 语言 / 多模态
**中文（ZH）**。输入含结构化 room/device 信息，无视觉/音频多模态。

## 12 难度分层 / 抗饱和
三大类样本即难度分层（Memory Use 220 / No-Memory 53 / Memory State Change 116）。抗饱和：non-target 干扰记忆 + 真实不满意难例 + 高环境复杂度。

## 13 insight
现有评测目标割裂，记忆系统真实失败（记得对、控错）不被揭露；MemHome 把记忆变成"驱动控制"的核心信息，从 passive recall 转为 active memory-driven control。

## 14 对比表反向分析
- **Table 1 列**（vs HomeBench/LoCoMo/MemoryBench）：Application Domain / Memory-related Task / Explicit Memory Subtasks / Instruction Tuning / Language。
- **没列（= MileTalk 入口）**：
  - 导航/具身交互（MemHome 是家居设备控制，无导航）
  - proactive（只对给定 query 决策，不主动提醒/计划）
  - 任务级 abstention（有"拒绝写记忆"但非"拒绝执行控制"）
  - procedural memory（无多步流程复现评测）
  - cross-device 跨设备联动（设备多但无多步联动执行轨迹）

## vs MileTalk
- **最像**：都把 memory 从"问答 recall"推到"行动/控制对齐"，都重最终行动 correctness。MemHome 把 gap 定义为"记得对但控错"。
- **差异**：① 家居 vs 车载；② MemHome 离线 off-policy（最后一轮文本对齐），MileTalk 在线 on-policy；③ MemHome 无 navigation/proactive/procedural/cross-device。
- **可借**：Memory-to-Control gap 的 framing + add/delete/use/no-memory 的行为分类，可迁移到 MileTalk 的车控任务（MileTalk 车机沙盒已支持状态对齐，可比 MemHome 更进一步真执行对齐）。
