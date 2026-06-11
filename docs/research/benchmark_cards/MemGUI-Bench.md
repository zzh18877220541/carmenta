# MemGUI-Bench

> **一句话**：mobile GUI agent 记忆 benchmark，snapshot-based Android emulator 跑真实多步任务，用 **pass@1（短期记忆）/ pass@k（长期记忆）** + 分阶段 **LLM-as-Judge（Progressive Scrutiny）** 评测 intra-task state retention / cross-app transfer / cross-attempt learning。128 tasks / 26 apps。
>
> 论文：arXiv:2602.06075《MemGUI-Bench: Benchmarking Memory of Mobile GUI Agents in Dynamic Environments》｜代码：github.com/lgy0404/MemGUI-Bench（MIT, ~43 star）｜单位：浙大｜venue：arXiv（OpenReview 显示 ICLR 2026 withdrawn）

---

## 1 领域
mobile GUI（Android）。128 tasks / 26 real-world apps（115 memory-intensive + 13 standard）。单指令任务执行（single user instruction，inferred）。

## 2 工具/动作
agent 读 observation（screenshots + UI hierarchies）执行 taps/swipes/text input。snapshot-based reset。失败或到步数上限 reset 重试。log.json 存 action sequence + 逐步截图。

## 3 动静态（Dynamics）
- **3A = frozen**：128 固定任务，组织为 64 mirror task pairs。题目用"Dynamic Environments"但 eval 强调 snapshot reset 可复现，非 resample 新任务。
- **3B = 在线**：agent 真实跑 emulator（`--mode full` = exec+eval）产出 trajectory 被 judge，非对预生成轨迹做 action matching。（注：HF 也提供 trajectories 数据集供离线复用，但主线是在线 exec+eval。）
- **3C = off-policy**：固定 task spec 下发，无对话回路。

## 4 记忆类型
1. **Intra-task short-term**：session 内保留 previous actions/intermediate results/UI state changes。例：跨 app 比价时保留 product prices。
2. **Cross-app transfer**：例 *AnalyzeApartmentCommute* 跨 4 app（Apartments.com 提取房源 → Bing 搜公司地址 → Citymapper 算通勤 → Joplin 记录）。
3. **Cross-attempt learning**：pass@k（默认 k=3）多次尝试 + 64 mirror task pairs（相似但不同要求）测经验迁移。

## 5 评分 + ground truth
**pass@1**（短期）/ **pass@k**（长期）。judge = **MemGUI-Eval**（Progressive Scrutiny 三阶段 LLM-as-Judge，含 visual verification）。GT：任务有 golden_steps（reference step count）。

## 6 数据构造
128 tasks / 26 apps（real-world），人工设计。任务跨 1-4 app，长度 3-160 golden steps（平均 36.2），分 easy/medium/hard。HF 托管 tasks + trajectories。human QC 未找到。

## 7 开源
github ~43 star MIT。浙大（contact @zju.edu.cn）。

## 8 时间尺度 + 防泄漏
intra-task short-term + cross-session（pass@k multi-attempt）。RQ4 long-context +18.8pp，但硬 token budget 未找到。防泄漏未找到。

## 9 被测对象 + baseline
11 agents（含 2 个 explicit long-term memory）。关键：M3A 最高单次 32.8%；Agent-S2 最高多次 49.2%；long-term memory +21.9pp（27.3%→49.2%）。

## 10 失败归因
failure modes：Partial Memory Hallucination (PMH) / Process Memory Hallucination (ProcMH) / Output Memory Hallucination (OMH) / Knowledge Deficiency (KD) / Intent Misunderstanding (IM)。

## 11 语言 / 多模态
多模态：screenshots + UI hierarchies。自然语言指令。输出动作序列 + 截图，MemGUI-Eval stage 3 视觉核验。

## 12 难度分层 / 抗饱和
easy/medium/hard。抗饱和：115/128 memory-intensive + cross-app（1-4 app）+ 长步骤（最高 160 golden steps）。

## 13 insight
现有 mobile GUI benchmark 只有 5.2-11.8% memory-related tasks 且无 cross-session learning 评估。要建同时评 short-term retention 与 long-term learning 的框架。

## 14 对比表反向分析
- **wins**：真实可执行环境 + 在线 rollout；short-term/long-term 用 pass@1/pass@k 显式对齐；cross-app（1-4 app）主轴；mirror task pairs 把经验迁移做进数据结构；Progressive Scrutiny judge。
- **没列（= MileTalk 入口）**：on-policy user（off-policy 固定指令）；跨设备（都在 Android AVD）；proactive 主动记忆写入；token budget 硬约束。

## vs MileTalk
- **3 动静态**：frozen / 在线 / off-policy。
- **可比**：cross-attempt learning（pass@k + mirror pairs，从上次失败抽经验下次更好）对标 MileTalk procedural C5——但 MileTalk C5 更偏高层流程沉淀，MemGUI 偏 GUI 操作迁移。
- **差异**：单设备 GUI、off-policy、无 cross-session preference persistence——MileTalk 的跨 session + on-policy 是差异点。
