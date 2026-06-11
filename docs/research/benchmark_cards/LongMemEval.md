# LongMemEval

> **一句话**：经典长期对话记忆 benchmark。超长（可扩到 1.5M tokens）多 session 历史 + 末尾单次 QA 追问，用 500 个人工精修问题覆盖 5 类核心记忆能力，用 needle-in-haystack 式可扩展历史检验 long-context LLM / 记忆系统的长程记忆失效。纯对话 QA、无动作、单用户、离线 off-policy——MileTalk 的对照基线。
>
> 论文：arXiv:2410.10813（ICLR 2025）｜代码：github.com/xiaowu0162/LongMemEval（MIT, 813 star）｜单位：UCLA + Tencent AI Lab Seattle + UCSD

---

## 1 领域
个性化/对话 assistant 长期记忆。环境 = 单 user-assistant 多轮对话历史；输入 = 历史 sessions + 末尾问题 q（要求 t_q > t_N）。

## 2 工具/动作
**QA-only，无动作**。数据只有 `haystack_sessions`（role/content turns），无工具执行/动作空间。"动作"仅限系统内部 indexing/retrieval/reading。

## 3 动静态（Dynamics）
- **3A = frozen**：每条 instance 含固定 haystack_sessions/timestamps/问题/答案，不在线生成新历史。
- **3B = 离线**：被测系统读入数据包内已给定的历史 sessions（"feed history to your own chat system"），非评测时生成/探索。
- **3C = off-policy**：用户 utterances 是 LLM-simulated + human-edited 预生成 sessions，不随被测系统行为自适应。

## 4 记忆类型（5 core abilities，每个带 Figure 1 例题）
1. **Information Extraction (IE)**：例 历史提"commute takes 45 minutes each way"，问"How long is my commute?"→ "45 minutes"。
2. **Multi-Session Reasoning (MR)**：例 多 session 分别提到拥有 4 件乐器，问"How many instruments do I own?"→ "4"。
3. **Temporal Reasoning (TR)**：例 1/22 去博物馆，6/25 问"since my last museum visit, how many months passed?"→ "5 months"。需用 explicit time + timestamp metadata。
4. **Knowledge Updates (KU)**：例 先有 3 辆自行车，后"got a new hybrid bike"，问"How many bikes?"→ "4"。
5. **Abstention (ABS)**：例 只提过 20-gallon tank，问"30-gallon tank 里几条鱼?"（前提错误）→ 应拒答/指出信息不足。

## 5 评分 + ground truth
- 模型对每个 question_id 输出 hypothesis。
- **QA 自动评测 = LLM-as-judge 二分类准确率**：脚本 `evaluate_qa.py` 构造"给 question + correct answer/rubric + response，judge 输出 yes/no"，写入 autoeval_label。judge model_zoo：gpt-4o / gpt-4o-mini / llama-3.1-70b。
- GT：每 instance 含 answer 字段；preference 类用作 rubric。**非纯 exact match**。

## 6 数据构造
- evidence sessions：self-chatting 生成（用户 LLM 间接表达 evidence）+ 人工调整（验证 inclusion、分布位置、口语化、标注 evidence 位置）。
- haystack：从无关 sessions 采样 + 插入 evidence + 分配 plausible timestamp。无关 sessions 来自 self-chat + ShareGPT/UltraChat。
- 规模：500 questions。两档：**LongMemEval_S** ~115k tokens（~40 sessions）；**LongMemEval_M** ~500 sessions（~1.5M tokens）。多数问题需多 session evidence（最多 6）。

## 7 开源
github 813 star / 62 fork / MIT。UCLA+Tencent+UCSD。ICLR 2025。

## 8 时间尺度 + 防泄漏
- 每 session 有 timestamp，问题有 question_date，要求 t_q > t_N。
- filler sessions 用 non-conflicting attributes 生成 + 混 ShareGPT/UltraChat 减冲突。专门 train/test 泄漏检查：未找到。

## 9 被测对象 + baseline
① long-context LLM（整段历史塞入）；② memory indexing+retrieval+reading 的 RAG/memory systems（论文围绕 indexing/retrieval/reading 4 控制点实验）。**著名发现**：long-context LLM 在 _S 上掉 30%-60%；SOTA 商业系统（如 GPT-4o）在更简单设置下仅 30%-70% accuracy。逐模型完整数值表未完整抓取。

## 10 失败归因
按 question_type 分解（single-session-user/assistant/preference / temporal-reasoning / knowledge-update / multi-session / _abs）。evaluate_qa.py 输出 per-type accuracy。系统侧拆 indexing/retrieval/reading 三阶段+4 控制点。

## 11 语言 / 多模态
英文 text，无多模态。

## 12 难度分层 / 抗饱和
history length 可自由配置，S/M 两档，提供脚本生成更长自定义历史。

## 13 insight
prior QA memory benchmark 两不足：① 历史短不可扩展、不贴近 task-oriented 交互；② memory abilities 覆盖不全（跨 session 综合/时间推理/assistant-side/知识更新不足）。

## 14 对比表反向分析
- **Table 1 列**：Domain / #Sess / #Q / Context Depth / Core Abilities（IE/MR/KU/TR/ABS 全勾）。
- **没列（= MileTalk 入口）**：无 actions/devices/tools、无 proactive、无 procedural/workflow、单用户、off-policy + 离线。

## vs MileTalk
- LongMemEval = 纯对话 QA 基线，核心比 memory module 的 indexing/retrieval/reading 与 long-context 失效。
- MileTalk 在其上加 actions/devices/在线/on-policy/proactive/procedural。
- **动静态对照**：LongMemEval frozen/离线/off-policy；MileTalk frozen/在线/on-policy。
- **可借**：5 core abilities 与 C1-C7 对齐（IE→C1、TR→C2、KU→C3、MR→C4、ABS→C7）；needle-in-haystack 可扩展历史构造法。
