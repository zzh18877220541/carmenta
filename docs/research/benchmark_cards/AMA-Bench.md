# AMA-Bench

> **一句话**：AMA-Bench（Agent Memory with Any length）把 agent memory 从对话记忆拉到 **agent-environment trajectory QA**：给预采集的 action/observation 轨迹日志，让被测系统构建/检索记忆并回答覆盖 Recall/Causal/State-Update/State-Abstraction 的问题。是 **6 个应用域的 mashup，不是跨设备形态统一（device-form unification）**——这点对 MileTalk 立"统一"framing 关键。
>
> 论文：arXiv:2602.22769（ICML 2026）｜代码：github.com/AMA-Bench/AMA-Bench（MIT, ~50 star）｜单位：未找到

---

## 1 领域
6 个 agent domain = 应用任务家族：Web / Open-world tool QA / Text2SQL / Software Engineering / Gaming / Embodied AI。**不是 device-form unification**——统一点只是"trajectory = action/observation 序列"这一抽象，各域 action 语义本质不同（Spider2/SWE-bench/WebArena/TextWorld 等），只是被字符串化进同一日志格式。

## 2 工具/动作
主评测形态是 **trajectory QA**：被测系统读已存在的轨迹日志（action/observation）回答问题，**不在 env 里 rollout**。real-world 环境当 black box，只 observe logs。`MemoryQAInterface` 把 trajectory 转文本 → memory_construction/retrieve → LLM 回答。

## 3 动静态（Dynamics）
- **3A = frozen**：固定 trajectory logs + 固定 QA pairs。
- **3B = 离线**：默认只有 test split，对固定文件做 generation+judge，不要求在线 rollout 生成新 trajectory。
- **3C = off-policy**：qa_pairs 离线标注固定，用户输入不影响后续轨迹/问题分布。

## 4 记忆类型（4 类，每类带例）
1. **Recall**：识别时间/顺序信息（"step X 发生了什么"）。
2. **Causal Inference**：验证 action preconditions + 状态依赖关系。
3. **State Updating**：跟踪状态更新（inventory changes / hidden states）。
4. **State Abstraction**：过滤冗余、提炼关键信息（trajectory summarization）。

## 5 评分 + ground truth
- LLM-as-judge 二分类（question/reference/predicted → yes/no → 1.0/0.0）。
- GT：real-world subset 由 graduate-level 标注者写 QA（answer 须 trajectory 内有显式 evidence）+ cross-review；synthetic subset 规则/状态跟踪生成。
- repo 提供 judge reliability（与人工一致性 + leniency bias 分析）。

## 6 数据构造
- real-world 2,496 QA（跨 6 域）+ synthetic 1,200 QA（按 8K/16K/32K/64K/128K token bins 分层）。
- 统一 two-stage 接口：`memory_construction(traj_text, task)` → memory；`memory_retrieve(memory, question)` → context。
- 人工 QC：cross-review sanity check。

## 7 开源
github ~50 star MIT。ICML 2026。单位未找到。

## 8 时间尺度 + 防泄漏
synthetic 拉到 128K，real-world 也有十万级 tokens。明确 leakage prevention protocol 未找到（仅"只有 test split"）。

## 9 被测对象 + baseline
two-stage 接口方法：bm25/embedding/longcontext/ama_agent。关键数字：AMA-Agent 57.22%（超 strongest baseline 11.16%）。

## 10 失败归因
作者归因：现有 memory system 缺 causality/objective info + lossy similarity retrieval。工程侧：检索不足触发 NEED_CODE（生成 Python 在全轨迹做计数/聚合），等于承认 top-k 相似度会 undercount。

## 11 语言 / 多模态
trajectory 含大量 machine-generated 表征（ASCII tables/JSON/code blocks），非纯自然语言。多模态未找到（字段核心是文本 action/observation）。

## 12 难度分层 / 抗饱和
synthetic 按 token bins 分层（最长 128K）+ difficulty/verbosity 调节。抗饱和：count/list/aggregation 类问题迫使 NEED_CODE，压测纯相似度 RAG。

## 13 insight
bridge "natural language-centric evaluations" 与 "machine-generated, causally grounded real-world agent trajectories" 之间的鸿沟。

## 14 对比表反向分析
- **wins**：trajectory（非纯对话）输入；A-D 能力拆解；synthetic 128K 长程；two-stage Build/Retrieve 统一接口。
- **没列（= MileTalk 入口）**：无跨设备 UI/传感器抽象层（6 域是任务拼盘）；缺"设备形态统一后同一 action space 迁移"；离线为主无在线闭环。
- **核心论点**：AMA-Bench 的"统一"是**评测接口统一**，不是把 phone tap/car infotainment/robot/IoT 抽象到同一 device-agnostic action semantics。

## vs MileTalk
- **3 动静态**：frozen/离线/off-policy。
- **可借**：two-stage memory method API（干净的方法对比框架）+ judge 校准/leniency bias 分析（多 judge、跨设备输出格式不一致时有用）。
- **差异**：MileTalk 要明确自己不是"6 应用域拼盘"，而是**跨设备形态统一**（统一 action/perception/constraints across modalities & devices & sessions），且可从离线 trajectory QA 扩到在线/on-policy。
