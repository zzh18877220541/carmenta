# HaluMem

> **一句话**：面向 agent memory systems 的 **operation-level（操作级）hallucination benchmark**。把记忆系统拆成 **Memory Extraction / Memory Updating / Memory QA** 三段分别打分，把"错在记忆系统哪一步"定位出来，而不只看 end-to-end QA。这套操作级归因方法学是 MileTalk 最想借鉴的。评记忆系统、无动作/设备。
>
> 论文：arXiv:2511.03506《HaluMem: Evaluating Hallucinations in Memory Systems of Agents》｜代码：github.com/MemTensor/HaluMem（CC-BY-NC-ND-4.0, ~139 star）｜数据：HF IAAR-Shanghai/HaluMem｜单位：中国电信研究院 + MemTensor + 哈工程｜venue：ACL ARR 2026 January

---

## 1 领域
用户中心的长期对话记忆，围绕 **persona / event / relationship** 三类记忆事实，关注存/改/答过程中的 fabrication/errors/conflicts/omissions。例：用户"Martin Mark"的职业与心理健康事件（Event Memory）。

## 2 工具/动作
评测对象是 **memory system**（Mem0/MemOS/Zep/Memobase/Supermemory 的 wrapper），不是有动作的 agent。操作分 E（Extraction）/U（Updating）/R（Retrieval）/Q（QA），聚焦诱发 hallucination 的 E/U/Q。**无动作型任务**。

## 3 动静态（Dynamics）
- **3A = frozen**：dialogue/memory_points/questions 都是数据集预构建，固定输入产 memories/responses 比 GT。
- **3B = 离线**：评测脚本读 results/*.jsonl 已跑产物再聚合打分，trajectory 预生成非在线。
- **3C = off-policy**：user utterances 来自数据集固定 dialogue，不随系统输出改写下一轮。
- 特殊：**after each session** 评测时机（区别于多数 after all sessions），按 session 逐步检查记忆状态。

## 4 记忆类型 + 三阶段任务
- 三类记忆：Persona（稳定偏好）/ Event（经历状态变化）/ Relationship（社会关系）。
- 三阶段任务：
  - **Memory Extraction**：从 session 抽取应存 memory points。
  - **Memory Updating**：新对话带更新/冲突时检查是否正确修改/覆盖旧记忆。
  - **Memory QA**：检索记忆+生成回答，按 hallucination/omission 打分。

## 5 评分 + ground truth（MileTalk 要借的方法学）
- 三段各有 stage-specific gold standard：Extraction gold `G^ext`（应新增 memory points）、Updating gold `G^upd`（更新前后 `m_old→m_new` 对）、QA gold `y*`。
- **代码级对齐**（避免只看最终答对）：
  - Extraction **Memory Integrity**：按**每条 golden memory point**查 extracted 是否覆盖，0/1/2 分（2=fully covered）→ 测遗漏。
  - Extraction **Memory Accuracy**：按**每条 candidate**对照 dialogue+golden 给 0/1/2，并判字段是否属 golden 字段集 → 测抽取 hallucination。
  - Updating：分类 **Correct / Hallucination / Omission / Other**。
  - QA：分类 **Correct / Hallucination / Omission**，规定"既缺又编算 Hallucination"。

## 6 数据构造
- 规模：HaluMem-Medium（20 users / 30,073 dialogues / ~160k tokens / 14,948 memory points / 3,467 QA）；HaluMem-Long（53,516 dialogues / ~1M tokens，加 factual QA/math 干扰）。
- pipeline：user-centered 6 阶段（persona→life skeleton→event flow→sessions/memory points→multi-turn dialogues with distractors→questions）。
- QC：annotators 抽检给 Accuracy/Relevance/Consistency（repo 声明）。

## 7 开源
github ~139 star，CC-BY-NC-ND-4.0。HF IAAR-Shanghai/HaluMem。ACL ARR 2026 January。

## 8 时间尺度 + 防泄漏
对话时间跨度 **10~20 years**（模拟长期个人档案演化）。明确防泄漏条款未找到。

## 9 被测对象 + baseline
memory systems：Mem0（含 Graph）/ MemOS / Memobase / Zep / Supermemory。README leaderboard 给 Medium/Long 上各系统 extraction/update/QA 多列指标。

## 10 失败归因（STAR：operation-level attribution）
- **Extraction**：Fail-to-extract（Memory Integrity per-golden coverage）vs Extracted-but-wrong（Memory Accuracy per-candidate）。
- **Update**：Correct vs Hallucination vs Omission vs Other。
- **QA**：Correct vs Hallucination vs Omission（冲突时优先 Hallucination）。
- 这是把记忆失败拆到操作级的完整错误类型学。

## 11 语言 / 多模态
英文。文本为主，无多模态。

## 12 难度分层 / 抗饱和
Long 版 1M tokens 超长干扰；多类型 questions + distractor（含 difficulty/question_type 字段）。

## 13 insight
现有 memory system benchmark 多是 black-box end-to-end，hallucination 只能在最终 QA 间接看到、无法归因到具体 memory operations。HaluMem 贡献 = operation-level、stage-wise 可诊断评测。

## 14 对比表反向分析
- **Table 2 列**：Evaluation Granularity（operation-level）/ Timing（after each session）/ Tasks（extract-update-QA）/ Memory Type（persona/event/relationship）/ Update（Yes）/ Time Span（10-20y）/ Max Context（1M）——全勾。
- **没列（= MileTalk 入口，inferred）**：下游任务只是 Memory QA，无"记忆驱动动作/设备控制"闭环。借方法学时应把 Q 扩展到 memory-to-action correctness。

## vs MileTalk
- **MileTalk 要借的（强相关）**：operation-level 三段诊断框架——
  - Extraction：从每段行程/会话抽取应存的车主长期信息/偏好/事件（对齐 Memory Integrity + Accuracy）。
  - Updating：车辆状态/偏好/日程变化时检查是否正确覆盖/合并/废弃旧记忆（分 Hallucination vs Omission）。
  - QA→Action：把 QA 的 Hallucination/Omission 错误类型学迁移到 MileTalk 的回答/决策/动作评价。
- **关键差异**：HaluMem 评 memory systems 在对话记忆上的 E/U/QA，**无设备/无动作**；MileTalk 需把 Q 阶段扩成"memory-grounded action correctness + safety"。
