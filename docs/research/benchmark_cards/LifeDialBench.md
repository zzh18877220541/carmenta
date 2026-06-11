# LifeDialBench

> **一句话**：面向"可穿戴麦克风常开"的连续 lifelog 对话记忆基准（真实 EgoMem 7天 + 合成 LifeMem 1年），最大亮点是提出严格遵循 temporal causality 的 **Online Evaluation Protocol**：按时间流式喂数据，每个时间点先 **freeze memory state** 再答当下问题，从机制上杜绝 temporal leakage。这套防泄漏协议是 MileTalk 最想借鉴的。QA-only、无动作、单 wearable 域。
>
> 论文：arXiv:2604.11182《Evaluating Memory Capability in Continuous Lifelog Scenario》（ACL 2026 Findings）｜代码：github.com/RayNeo-AI-2025/LifeDialBench（数据已放，评测脚本 coming soon）｜单位：南科大 + RayNeo.AI + 清华 + 深大 + 上交｜基于 EgoLife（真实 egocentric，6人7天）

---

## 1 领域
wearable lifelog memory。每 session 单主角视角（`history_name`），记录其生活环境中的多方对话，测长期对话流中的记忆检索与时间定位。

## 2 工具/动作
**QA-only**（MCQ 四选一 + Open-Ended QA），无 tool use/action 闭环。被测对象是 memory system（索引/摘要/图/overwrite 机制）。数据只有 chat_history + qa。

## 3 动静态（Dynamics）
- **3A = frozen**：数据集是发布的静态 JSON；"streaming"指评测按时间喂入，非每次重采样。
- **3B = 离线**：chat_history 与 qa 都预生成；系统被动接收 d_t 更新记忆再答 Q_t，不生成环境轨迹。
- **3C = off-policy**：对话流固定，每时间点回答固定集合 Q_t，不因 agent 回答改后续对话。
- **术语澄清**：它的"online/streaming"= 防泄漏评测协议（时间因果 + state freezing），**不等于** MileTalk 3B 的"在线生成轨迹"。

## 4 记忆类型
连续对话 lifelog 的 episodic memory，强调 **Temporal Grounding**（何时发生）+ **Long-Horizon Multi-Hop Reasoning**（跨天/月整合）+ memory 动态更新/覆盖导致的信息丢失冲突（`M_t = Update(M_{t-1}, d_t)`）。

## 5 评分 + ground truth
- **MCQ**：`golden_option`（A-D）exact match。
- **Open-Ended QA**：reference 来自正确 MCQ 选项，用 **LLM-as-Judge** 评生成答案。

## 6 数据构造
- **EgoMem（7天）**：基于真实 EgoLife（6人7天 egocentric video），因 ASR 不可用改用 Ego-R1 的 10分钟摘要做 factual anchor，LLM 合成 lifelog 对话。
- **LifeMem（1年）**：HITL 分层生命模拟框架，top-down（year→month→week→day→event→dialogue）+ calendar signals（holidays/weekends/workdays）。
- QA 三步 pipeline（含防泄漏）：① Causality Preservation（distractor 只用 query 时间戳之前事件）② Leakage Filtering（Qwen3-32B 重写去掉显式 timestamp 泄漏）③ Answerability Check（先给 evidence rationale 再选项，过滤不可答 + 人工抽检）。
- 规模：论文称 EgoMem 1774 + LifeMem 1717 QA；但 release JSON 实测 EgoMem 939（6 session）、LifeMem 1717（1 session）——**release 与论文统计不一致**（原因未解释，记录不臆测）。

## 7 开源
数据已放 repo；评测脚本与 baselines coming soon。ACL 2026 Findings。

## 8 时间尺度 + 防泄漏（STAR）
- 时间尺度：LifeMem 1 年，EgoMem 7 天。
- **Online Evaluation Protocol（MileTalk 最值得借）**：lifestream 建模为 time-ordered chunks `D={d_1..d_T}`，每步有 queries `Q_t`，4 步循环：
  1. **Streaming Ingestion**：t 步接收 d_t，把 M_{t-1} 更新到 M_t。
  2. **State Freezing**：给出任何未来 d_{t+1} 前，把 M_t freeze 成只读快照，确保不能访问未来。
  3. **In-Stream Assessment**：仅用 freeze 的 M_t 回答 Q_t。
  4. **Causal Progression**：答完 Q_t 才进 t+1。
- **它指出 offline 的两大根本缺陷**（借协议时要一并继承）：
  - **Future Context Contamination**：offline 用全量 M_T 答任意时刻问题，未来数据通过 global summarization 非法影响回答。
  - **Irreversible Memory Modification**：overwrite/consolidation 系统的 offline M_T 可能已丢失当时 d_t 信息。
- **量化证据**：future memory 检索 vs correctness 的 AUROC（RAG=0.64、A-Mem=0.68，>0.5 说明未来信息实质扭曲表现）；Mem0 上"online 对 offline 错"子集即使限时间戳检索 + top-k 20→100 仍只 34.91%。

## 9 被测对象 + baseline
memory systems：RAG / A-Mem / Mem0 / MemOS（backbone gpt-4o-mini / qwen-plus）。LifeMem MCQ overall（在线）：RAG 73.63 / A-Mem 71.98 / Mem0 60.97 / MemOS 64.00（gpt-4o-mini）。**反直觉发现：简单 raw-text RAG 持续优于复杂结构/压缩系统**。

## 10 失败归因
① offline 指标失真（future contamination，AUROC 量化）；② lossy compression（结构化摘要丢 lifelog 细节）；③ temporal retrieval 是通用瓶颈；④ overwrite 致不可逆信息丢失。

## 11 语言 / 多模态
评测输入是 text（对话+QA）；EgoMem 源自 egocentric video 但最终以对话文本发布（非多模态评测）。

## 12 难度分层 / 抗饱和
question types QT1-QT4（single_event / event_detail / multi_event / time_query）+ timescale 字段（10min/hour/day 或 day/week/month）。抗饱和：online protocol 下 memory pool 随时间扩大，检索难度自然上升（"Accuracy Decay over Time"）。

## 13 insight
传统 offline 评测有 temporal leakage 风险；offline 指标受 future context contamination 污染而 unreliable（AUROC>0.5 实证）。

## 14 对比表反向分析
- **Table 1 列**：Scenario(Multi-Person) / Time Span(7天/1年) / Cont.Rec.(✓) / TS(✓) / Online(✓)。
- **没列（= MileTalk 入口）**：无 action closed-loop（只 QA）；单 wearable 域；无 proactive/procedural 显式任务；源自 video 但发布为 text（非多模态评测）。

## vs MileTalk
- **MileTalk 最值得直接借**：Online Evaluation Protocol（streaming ingestion + state freezing + in-stream assessment + causal progression）+ offline 两大漏洞定义。
- **借用时配套**：若 MileTalk 有自动构造问题/选项，须继承 Causality Preservation + Leakage Filtering，否则"协议在线"但"题面 timestamp shortcut"仍泄漏。
- **结构差异**：LifeDialBench QA-only/off-policy/frozen；MileTalk 含车辆世界 action/agent policy，会把 3B/3C 推向更在线/交互式，此时 Q_t 定义、freeze 边界（冻结 memory 还是 world state）、日志粒度 d_t 切分（trip segment/drive event）都更复杂。
