# Memora
> 一句话总结：**Memora** 是一个“跨周/月的个性化对话长期记忆”基准，专门把“记得对 + 忘得对”一起考；核心贡献是 **FAMA (Forgetting-Aware Memory Accuracy)**，会**惩罚使用已过期/被更新或删除的记忆**。
> 论文/代码/单位/venue：*From Recall to Forgetting: Benchmarking Long-Term Memory for Personalized Agents* (arXiv:2604.20006; **ACL 2026 Findings**; Arizona State University + Genies + University of Arizona)；代码与数据：https://github.com/geniesinc/Memora (Apache-2.0)
> Paper: https://arxiv.org/abs/2604.20006 (HTML: https://arxiv.org/html/2604.20006v1)
> Repo (perm-linked): https://github.com/geniesinc/Memora/tree/44af9c05df1ab8b0404809014fd2ff9aa2f06962

---

## 1 领域
- **长期个性化对话 (long-term personalized dialogue)**：面向“单个用户/单 persona”的跨会话对话，时间跨度覆盖 **weekly / monthly / quarterly (7/30/90 days)**，强调记忆的**巩固 (consolidation)** 与**变更/失效 (mutation)**。[Quoted] 论文定位为 “weeks to months long user conversations”。
  - Evidence (paper, Intro + Table 1/2): https://arxiv.org/html/2604.20006v1
- Persona 为“职业画像”10 类（researcher/engineer/executive 等）。[Quoted] repo README 列出 10 personas。
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/README.md#L78-L81

---

## 2 工具/动作 (tools/actions)
- **动作类型**：仅“生成对话回复/回答问题 (generate response)”；不涉及 device 操作、API 调用、外部环境执行。
  - Evidence：[Quoted] 基准“evaluates … answer memory-grounded questions”；repo 中表现为两条评测 track：Track 1 直接喂 history 给 LLM 回答；Track 2 记忆 agent 检索记忆后由 LLM 生成回答（仍是文本生成）。
  - Evidence (paper Eval settings): https://arxiv.org/html/2604.20006v1#S4.SS1
  - Evidence (repo evals README): https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/evals/README.md#L38-L43

---

## 3 动静态 (3A/3B/3C，含判定理由)
### 3A frozen/live
- **判定：frozen**。[Inferred] 数据集与问题集预先生成并发布的固定文件；评测在固定轨迹上跑。
  - Evidence (released dataset layout): https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/data/README.md#L5-L16

### 3B 离线/在线
- **判定：离线 (offline)**。[Quoted+Inferred] 评测使用离线的多 session 历史与离线构造的 evaluation questions/criteria；并非在线与真人持续交互。
  - Evidence (paper “Model-Based / Agent-Based Evaluation” 均为给定 histories 再答题): https://arxiv.org/html/2604.20006v1#S4.SS1

### 3C on-policy/off-policy
- **判定：off-policy**。[Inferred] 被测模型/agent 并未用自身策略在线生成新的交互轨迹；而是在“外部生成的对话轨迹 + 外部构造的问题”上被动答题。
  - Evidence (simulation-driven pipeline 先生成 conversations/tasks，再评测): https://arxiv.org/html/2604.20006v1#S3

> 两个 judge 问题：**离线**；**off-policy**。

---

## 4 记忆类型（remembering / reasoning / recommending；每个给例子）
- **Remembering**：直接回忆/复述长期历史中的事实（含“应该记得”的内容）。[Quoted] Figure 1/§3.5。
  - 例子（来自 released 数据文件）：Question: `"What tasks remain on my todo list this week?"`，要求列出 remaining tasks，同时**不要提到已删除任务**。
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/data/weekly/academic_researcher/evaluation_questions_academic_researcher.json#L10-L159
- **Reasoning**：跨多条记忆做推理/综合。[Quoted] 例 “calculating the grocery budget status”。
  - Evidence (Figure 1 caption): https://arxiv.org/html/2604.20006v1#S1.F1
- **Recommending**：根据“当前有效偏好”做推荐，避免基于已过期偏好。[Quoted] 例 “proposing The Grand Budapest Hotel after the user grew bored of Christopher Nolan’s movies”。
  - Evidence (Figure 1 caption): https://arxiv.org/html/2604.20006v1#S1.F1
- 用户侧 memory types（用于生成轨迹）：**preference memory / activity memory / goal memory**。[Quoted §3.1]
  - Evidence: https://arxiv.org/html/2604.20006v1#S3.SS1

---

## 5 评分 + GT（展开 FAMA；GT 来源）
### GT 来源
- [Quoted] 每道题来自 “memory traces (structured record of all memory states and their updates across sessions)”；并为每题生成两类二值 criteria：
  1) **memory presence**（应包含的有效信息）
  2) **forgetting absence**（应排除的失效/删除信息）
  - Evidence (paper §3.5): https://arxiv.org/html/2604.20006v1#S3.SS5
  - Evidence (repo data spec includes `memory_evidence` / `forgetting_evidence` + `evaluation_type`): https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/data/README.md#L63-L127

### FAMA 展开与计算（Forgetting-Aware Memory Accuracy）
- [Quoted] 论文定义：
  - **MPA (Memory Presence Accuracy)** = memory_presence 满足比例
  - **FAA (Forgetting Absence Accuracy)** = forgetting_absence 满足比例
  - **λ (lambda)** = N_forget / (N_presence + N_forget)（按该题 presence/forget criteria 数量加权）
  - **FAMA = max(0, MPA − λ * (1 − FAA))**，确保非负；per-question ∈ [0,1]，再按 task 聚合并缩放到 [0,100]。
  - Evidence (paper §4.2): https://arxiv.org/html/2604.20006v1#S4.SS2
  - Evidence (repo evals README): https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/evals/README.md#L20-L36
  - Evidence (reference implementation): https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/evals/model_eval/model_based_evaluator.py#L92-L113

### “惩罚陈旧记忆”的具体含义（例子）
- [Quoted] 上面的 todo 题里，criteria 同时要求：presence 必须提到仍然有效的 tasks（expected_answer="yes"）；forgetting_absence **不得**提到 deleted task（expected_answer="no"）。这类 forgetting_absence 就是 FAMA 的惩罚来源。
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/data/weekly/academic_researcher/evaluation_questions_academic_researcher.json#L76-L154
  - Evidence (`evaluation_type` semantics): https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/data/README.md#L109-L119

---

## 6 数据（simulated memory trajectories + human eval；pipeline；scale）
- **生成方式**：[Quoted] “simulation-driven pipeline”——从 seed personas 出发做 session simulation，多 agent 框架生成对话，并通过 auto-eval grounding checks + human verification 过滤。
  - Evidence (paper §3 + 5% human verification): https://arxiv.org/html/2604.20006v1#S3 / https://arxiv.org/html/2604.20006v1#S3.SS3
- **规模（repo 发布版）**：[Quoted]
  - weekly: ~150 sessions/persona, 15 questions/persona
  - monthly: ~600 sessions/persona, 15 questions/persona
  - quarterly: ~2000 sessions/persona, 30 questions/persona
  - Evidence (repo README): https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/README.md#L65-L89
  - Evidence (data README table): https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/data/README.md#L18-L30
- **评测可靠性（LLM judges + human validation）**：[Quoted] 每条 criterion 用 3 个 judge (GPT-4.1 / Claude Haiku 4.5 / Gemini 2.5 Flash) 二值判断，majority vote；人类验证：LLM-human agreement 88.3%，Cohen’s kappa 0.86-0.90。
  - Evidence (paper §4.2): https://arxiv.org/html/2604.20006v1#S4.SS2

---

## 7 开源（github/HF；机构；venue ACL Findings 2026）
- **GitHub**：geniesinc/Memora，Apache-2.0。
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/README.md#L9-L13
- **数据与评测代码**：repo README 明确 “released dataset and evaluation code used to produce Table 3”。
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/README.md#L15-L22
- **机构与 venue**：[Quoted] 论文首页给出 ASU/Genies/University of Arizona，arXiv 页面注明 “Accepted to ACL 2026 Findings”。
  - Evidence: https://arxiv.org/abs/2604.20006
- **Hugging Face**：未找到官方 HF 发布链接。**未找到**。

---

## 8 时间尺度 + 防泄漏（weeks/months；forgetting）
- **时间尺度**：[Quoted] weekly/monthly/quarterly (7/30/90 days)，每 persona sessions 达 ~150/~600/~2000，显式拉长证据跨度。
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/data/README.md#L18-L30
- **“防泄漏/避免陈旧信息污染”机制**：不是传统 train/test leakage，而是**评测层面对过期记忆进行惩罚**（forgetting_absence + FAMA）。[Quoted]
  - Evidence (paper §4.2): https://arxiv.org/html/2604.20006v1#S4.SS2

---

## 9 被测对象 + baseline（models/memory systems；关键数字）
- **被测对象两大类**：[Quoted] 1) **LLMs** 直接吃长 history（Track 1）；2) **Long-term memory agents** 先存储/检索记忆再答题（Track 2）。
  - Evidence (paper §4.1): https://arxiv.org/html/2604.20006v1#S4.SS1
- **被测 LLMs（Table 3）**：Qwen3-32B / Claude Sonnet 4.5 / Gemini 3 Pro Preview / GPT-5.2（分别评 reasoning tokens on/off）。
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/README.md#L140-L150
- **被测 memory agents（Table 3）**：A-Mem / LangMem / Mem-0 / MemoBase / MemoryOS / Nemori。
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/README.md#L151-L153
- **关键数字（示例：Table 3，FAMA 越高越好）**：[Quoted from repo README Table 3]
  - LLM（无 reasoning tokens）示例：GPT-5.2 在 Recommending 上 weekly=54.80/monthly=51.12/quarterly=53.36；Reasoning 很低（如 monthly=0.00）。
  - agents 示例：LangMem 在 Reasoning weekly=30.00 明显高于多数 LLM；A-Mem Remembering weekly=71.82。
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/README.md#L25-L62

---

## 10 失败归因（error taxonomy / typical failures）
- [Quoted] 论文贡献总结明确观察：“Models frequently reuse obsolete information”；“memory agents offer marginal improvements”。
  - Evidence (paper Intro summary bullets): https://arxiv.org/html/2604.20006v1
- 更细的错误类型比例/案例统计：本次抓取未定位到 “6 Error Analysis” 的具体段落正文，**未找到**可引用的细粒度归因表/数字。

---

## 11 语言/多模态
- **语言**：英语文本对话与问答（released questions 文本可见）。[Quoted]
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/data/weekly/academic_researcher/evaluation_questions_academic_researcher.json#L10-L17
- **多模态**：**未找到**图像/音频；对话为纯文本。

---

## 12 难度分层 / 抗饱和
- **时间分层**：[Quoted] weekly/monthly/quarterly 三档；quarterly 问题数也翻倍（10 per task），以适配更大证据跨度。
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/data/README.md#L18-L30
- **抗饱和点**：[Inferred] 通过同时提高 consolidation+mutation 压力（更长 session、更高更新/删除次数）以及引入 forgetting-aware 处罚，避免“只要答对就算分”的饱和。
  - Evidence: https://arxiv.org/html/2604.20006v1#S1 + https://arxiv.org/html/2604.20006v1#S4.SS2

---

## 13 insight（动机：forgetting-aware）
- [Quoted] 现有评测多“reward memory inclusion”，但不惩罚 “memory misuse（obsolete information is retrieved and used）”；因此引入 **FAMA** 来 “reward correct use of valid memory and penalize reliance on obsolete or deleted memory”。
  - Evidence (paper Intro motivation): https://arxiv.org/html/2604.20006v1
  - Evidence (paper §4.2 metric): https://arxiv.org/html/2604.20006v1#S4.SS2

---

## 14 对比表反向分析（wins/omitted；columns=wins esp forgetting-aware FAMA）
**Memora 的“赢点列 (wins)”**
- **Forgetting-aware scoring**：用 **FAMA** 把 “记得对” 与 “忘得对”合并，并显式惩罚过期/被删信息的使用（最强差异点）。
  - Evidence: https://arxiv.org/html/2604.20006v1#S4.SS2
- **显式 memory trace → criterion**：每题有 memory_presence / forgetting_absence 的原子化 yes/no rubric，可诊断“答对但理由错/记忆用错”。
  - Evidence: https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/data/README.md#L91-L119
- **更强 mutation+consolidation 压力**：周/月/季度设置显著提高需回溯的 session 数与更新/删除次数（Table 1/2）。

**Memora 的“省略列 (omitted)”（对 MileTalk competitor mapping）**
- **无 action / 无 device**：不考工具调用、外部执行、环境反馈闭环。
- **off-policy**：评测不是在线自生成轨迹。

---

## vs MileTalk（含 3 动静态对齐 + 借鉴点）
- **定位差异**：Memora 是“长期个性化对话记忆评测”，核心是记忆状态的**演化与失效**；MileTalk 覆盖“可执行 agent/工具调用/多环境”，Memora 在这列是空的（无 device/action）。
- **3A/3B/3C 对齐**：Memora = **frozen + 离线 + off-policy**（见第 3 节）。MileTalk = frozen / 在线 / on-policy，含跨设备动作执行。
- **最值得借鉴到 MileTalk 的点**：把 Memora 的 **FAMA** 思路迁移成 MileTalk 的“C3 update/forgetting”维度：
  - rubric 拆成 **presence criteria**（必须提及的当前有效事实）与 **absence criteria**（必须不提及的过期/撤回事实），并在聚合指标中对 absence 失败施加惩罚（类似 `MPA - λ*(1-FAA)`）。
  - Evidence (repo FAMA definition): https://github.com/geniesinc/Memora/blob/44af9c05df1ab8b0404809014fd2ff9aa2f06962/evals/README.md#L20-L36

---
