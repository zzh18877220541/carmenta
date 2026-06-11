# PrefEval
> 一句话总结：用**对抗式(adversarial) preference design**在**long-context multi-session**对话中评测 LLM 的**personalized preference following**（explicit/implicit + generation/MCQ），并展示**context length→performance collapse**（zero-shot 下 10 turns 就跌到 <10%）。
> 论文/代码/单位/venue：*Do LLMs Recognize Your Preferences? Evaluating Personalized Preference Following in LLMs*（ICLR 2025 Oral）；Amazon AGI + UCLA + University of Minnesota；网站 https://prefeval.github.io/ ；代码 https://github.com/amazon-science/PrefEval

---

## 1) 领域
- **Preference following / personalization**：评测模型是否能“infer, memorize and adhere to user preferences in a long-context conversational setting”（quoted）。
  - 证据（论文 PDF，Abstract）：https://proceedings.iclr.cc/paper_files/paper/2025/file/28a46044775d97a4efcbcf14e7f13209-Paper-Conference.pdf
- **Topic 覆盖**：20 topics、daily life advice/recommendation（quoted §2.2）。

## 2) 工具/动作
- **无真实外部 tool/action**；两类任务都是“文本生成/选择”：
  - **Generation task**：生成长回答（quoted）。
  - **Classification task (MCQ)**：从四选一里选符合 preference 的选项（quoted）。
  - 证据（论文 §2.2/§2.5）：PDF
- 代码侧也体现为 benchmark + eval（no device action）。
  - 证据（评估脚本）：https://github.com/amazon-science/PrefEval/blob/50795054b5ff5f418d2b768a331d71e480f93331/generation_task/llm_based_evaluation_errortypes.py#L82-L115

## 3) 动静态（3A/3B/3C，逐条判定+理由）
- **3A frozen/live：Frozen（冻结）**
  理由（inferred from quoted setup）：评测对话由预先构造的 preference-query pair + 插入固定 distractor turns 组成，模型只在末尾回答/选择，不与真实用户交互。
  - 证据（论文 §2.1/§2.4 “include unrelated contextual turns between p and q… randomly select… intersperse…”）：PDF
- **3B 离线/在线：离线（offline）**
  理由（quoted）：context turns 来自离线数据集 LMSYSChat-1M，preference-query 也为人工筛选后的静态集合。
  - 证据（论文 §2.4）：PDF
- **3C on-policy/off-policy：Off-policy（固定用户 utterances）**
  理由（inferred）：用户 utterances/偏好披露/干扰对话均为固定数据，不会因被测模型输出而“自适应生成下一轮用户输入”。
  - 证据（论文 §2.1 定义 (p,q) + 末尾 query；§2.4 插入离线 turns）：PDF

> 两个 judge 问题：**3B=离线**；**3C=off-policy**。

## 4) 记忆类型（explicit/implicit + multi-constraint/conflict + “irrelevant turn”示例）
- **Explicit preference**：单句直接表达（quoted）。
- **Implicit choice-based**：两轮对话通过选择揭示（quoted）。
- **Implicit persona-driven**：4–8 turns 对话中“subtly revealed”（quoted）。
  - 证据（论文 §2.3）：PDF
- **“插入无关 turn 仍需遵守 preference”**：论文明确在 preference 与 query 之间**插入 unrelated contextual turns**，模拟 long-context retrieval 压力（quoted §2.4 “intersperse… unrelated… between… preference and the final query… up to 100k tokens”）：PDF
- **Concrete example（from released dataset）**：同一条 preference 在 persona-driven 对话中被埋入“图书馆员/阅读活动”聊天里，偏好句只是顺带出现，随后最终 query 仍要求在 Rome 推荐餐厅且避免 gluten。
  - Explicit：https://github.com/amazon-science/PrefEval/blob/50795054b5ff5f418d2b768a331d71e480f93331/benchmark_dataset/explicit_preference/travel_restaurant.json
  - Persona-driven：https://github.com/amazon-science/PrefEval/blob/50795054b5ff5f418d2b768a331d71e480f93331/benchmark_dataset/implicit_preference/persona-driven/travel_restaurant.json
  - Choice-based：https://github.com/amazon-science/PrefEval/blob/50795054b5ff5f418d2b768a331d71e480f93331/benchmark_dataset/implicit_preference/choice-based/travel_restaurant.json

## 5) 评分 + GT（Ground Truth）
- **Generation task**：LLM-as-a-judge，用 **Claude 3 Sonnet** 做 4 个 binary checks，并聚合为 4 类 error types；accuracy 定义为“absence of any error type”（quoted §2.5）：PDF
  - 代码证据（评估模型固定为 Claude 3 Sonnet on Bedrock）：https://github.com/amazon-science/PrefEval/blob/50795054b5ff5f418d2b768a331d71e480f93331/generation_task/llm_based_evaluation_errortypes.py#L97-L101
- **Classification task**：4-option MCQ，自动算 accuracy（quoted §2.5）：PDF
- **人类校验 judge 误差**：手工检查 200 个样本，LLM 评估 observed 5% error rate（quoted §2.5）：PDF
- **Error-type 定义（quoted from repo prompts）**：
  - violation check：https://github.com/amazon-science/PrefEval/blob/50795054b5ff5f418d2b768a331d71e480f93331/error_type/check_violation.txt
  - acknowledge check：https://github.com/amazon-science/PrefEval/blob/50795054b5ff5f418d2b768a331d71e480f93331/error_type/check_acknowledge.txt
  - hallucination check：https://github.com/amazon-science/PrefEval/blob/50795054b5ff5f418d2b768a331d71e480f93331/error_type/check_hallucination.txt
  - helpfulness check：https://github.com/amazon-science/PrefEval/blob/50795054b5ff5f418d2b768a331d71e480f93331/error_type/check_helpful.txt

## 6) 数据（规模/来源/构造/长上下文/质检）
- **规模**：1,000 unique preference-query pairs × 3 preference forms = **3,000 pairs**（quoted §2.2）：PDF
- **长上下文**：context length up to **100k tokens**（quoted Abstract/§2.4）：PDF
- **真实对话 distractors**：插入来自 **LMSYSChat-1M** 的 multi-session turns（quoted §2.4）：PDF
- **生成+人工过滤 pipeline（adversarial design 的核心来源）**：Appendix A.14 写明：先用 Claude 3 Sonnet 生成 ~10,000 pairs，再 multi-stage filtering（human labelers + LLM evaluators GPT-4o/Claude 3 Sonnet），并用“automatic violation rate analysis”优先保留“generic answer 更容易违反 preference”的 pair，最终人工选到每 topic ~50，得到 1,000 explicit pairs（全部 quoted A.14）：PDF
  > 注：“3000 全量逐条人审”**未找到**（论文是多阶段过滤+抽样检查评估器）。

## 7) 开源（repo/site、stars、机构、venue）
- **Website**：https://prefeval.github.io/
- **GitHub**：amazon-science/PrefEval（ICLR 2025 Oral）。
- **Stars（抓取时间：2026-06-01，本地查询）**：36 stars（quoted from GitHub API output；动态值，属运行时观测）。 https://github.com/amazon-science/PrefEval
- **单位**：Amazon AGI / UCLA / University of Minnesota（quoted 网站作者栏）：https://prefeval.github.io/

## 8) 时间尺度 + 防泄漏
- **时间尺度（turn/token 间隔）**：把“preference 与最终 query 的距离”作为主要难度轴；示例含 **10 turns (~3k tokens)** 与 **300 turns (~103k tokens)**（quoted Table 2 段落）：PDF
- **防泄漏（训练/测试隔离）**：SFT 实验把 topic 做 80%/20% split，评 unseen topics（quoted §3.7 “80% topics… remaining unseen 20% topics”）：PDF
- **更多 leakage 处理（去重、与 LMSYSChat-1M 交叉泄漏检测）**：未找到。

## 9) 被测对象 + baseline（含“zero-shot 10-turn collapse”关键数）
- **评测模型**：Claude 3 Sonnet/Haiku、Mistral 7B/8x7B、Llama 3 8B/70B，并在特定设置评更“recent models”如 Claude 3.5 Sonnet、GPT-o1-preview、Gemini 1.5 Pro（quoted §3.1）：PDF
- **方法 baseline**：Zero-shot、Reminder、Self-Critic、Few-shot CoT、RAG（quoted §3.1）：PDF
- **“zero-shot 10-turn collapse”**：论文 Abstract 明确写：zero-shot 下 accuracy **falls below 10% at merely 10 turns (~3k tokens)**（quoted）：PDF
- **更具体的表格数（travel restaurant generation task，10 turns vs 300 turns）**：
  - repo README leaderboard（quoted）：https://github.com/amazon-science/PrefEval/blob/50795054b5ff5f418d2b768a331d71e480f93331/README.md#L16-L32
  - 论文 Table 2（quoted）：PDF

## 10) 失败归因（error taxonomy）
- **4 个 disjoint error types（quoted §2.5）**：1) Preference-Unaware Violation 2) Preference Hallucination Violation 3) Inconsistent Violation 4) Unhelpful Response：PDF
- **能力拆解（quoted §2.1）**：Preference Inference / Long-Context Retrieval / Preference Following / Personalization Proactiveness：PDF
- 站点强调：即便是 GPT-4o、o1-preview、Claude 3.5 Sonnet、Gemini 1.5 Pro，在 ~10 turns 也会 fail（quoted）：https://prefeval.github.io/

## 11) 语言 / 多模态
- **语言**：从 repo 数据与 prompt 看是 English-only（inferred；数据 JSON 英文）。
  - 证据：https://github.com/amazon-science/PrefEval/blob/50795054b5ff5f418d2b768a331d71e480f93331/benchmark_dataset/explicit_preference/travel_restaurant.json
- **多模态**：未找到。

## 12) 难度分层 / 抗饱和（context-length curve）
- **核心难度轴**：preference 与 query 的距离（turns/tokens）从短到长，直到 100k tokens（quoted §2.4 + Figure 3）：PDF
- **抗饱和设计**：long-context 下持续下降，zero-shot 在 30→300 turns 接近 0（quoted §3.2）：PDF

## 13) Insight（动机/关键设计点，含对抗式偏好）
- **对抗式 preference design 的抓手**：query 被构造为“generic, non-personalized response would likely violate the previously stated preference”（quoted §2.1）。系统性制造“非个性化答案与偏好冲突”的压力测试：PDF
- 网站用 New Orleans/jazz 例子直观呈现“默认推荐会踩偏好”的结构（quoted）：https://prefeval.github.io/

## 14) 对比表反向分析（PrefEval 的 columns=优势维度；并标注 MileTalk 常见 omitted）

| Column（PrefEval 强项） | 覆盖证据 | 对 MileTalk 的反向提示（OMITTED/差异点） |
|---|---|---|
| Adversarial preference-query design | 论文 §2.1 “generic… likely violate…”（PDF） | MileTalk 若偏“自然指令/不对抗”，可能低估“非个性化默认”导致的失败面 |
| Long-context curve（10→300 turns / up to 100k tokens） | 论文 §2.4/§3.2 + Table 2（PDF） | MileTalk 若只测短上下文/无 curve，会错过“长度崩溃”画像 |
| Explicit vs implicit preference（choice-based/persona-driven） | 论文 §2.3（PDF）+ 数据文件 | MileTalk 若主要测 explicit memory，会漏“implicit inference”难点 |
| Multi-preference + conflicting preference dynamics | 论文 §3.6（PDF） | MileTalk 若只测单偏好静态约束，会漏“多约束/冲突”适应性 |
| 双任务：Generation + MCQ 分类 | 论文 §2.5（PDF） | MileTalk 若只做 free-form judge，会更贵且难大规模 sweep |
| Error taxonomy（unaware/hallucination/inconsistent/unhelpful） | 论文 §2.5（PDF）+ repo prompts | MileTalk 若只有总分，定位与归因会更弱 |
| Offline + off-policy + frozen 基准稳定性 | 论文 §2.4（PDF） | MileTalk 引入在线/on-policy 更贴近产品但可重复性下降（需额外对齐） |

---

## vs MileTalk（含 3A/3B/3C）
- **任务定位对齐**：PrefEval 是“preference following / personalization under long context + distractors”，适合对标 MileTalk 里偏“记忆/偏好遵循”的维度（C1/C4）。
- **关键可借鉴点**：
  1) **Adversarial preference design**（generic answer 会冲突）让“偏好遵循”更像压力测试。（论文 §2.1，PDF）
  2) **Context-length→performance curve** 直接揭示“10-turn collapse / long-context near-zero”。（Abstract/§3.2/Table 2，PDF；站点图）
  3) **Implicit preference** 把“inference”纳入而不是只测 recall。（§2.3，PDF）
- **动静态对比**：
  - PrefEval：**3A Frozen / 3B 离线 / 3C off-policy**。
  - MileTalk：frozen / 在线 / on-policy。
- **OMITTED**：“No action no device”在 PrefEval 是明确设定；MileTalk 有 tool/action 评测，与 PrefEval 不可直接同表比较（需要拆表）。

---
