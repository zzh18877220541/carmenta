# MemConflict
> 一句话总结：一个专门测“记忆冲突消解(conflict resolution)”的长程多会话对话基准与诊断框架，把“答对没有(answer-level)”和“检索/排序对不对(retrieval/ranking-level)”分层评估，并把冲突系统化为 dynamic/static/conditional 三类（arXiv:2605.20926，2026-05-20；代码与样例数据开源）。
> 论文：https://arxiv.org/abs/2605.20926 （HTML：https://arxiv.org/html/2605.20926v1）
> 代码：https://github.com/TaoZhen1110/MemConflict （commit `17cbc14abfd606ef832b526dc7941872a8de6027`）
> 单位（quoted）：Renmin University of China；Shanghai University of Finance and Economics；MemTensor (Shanghai) Technology
> venue：未找到（TeX 模板里出现 “JACM/ACM licensed” 等占位信息，疑似未更新，不能当真实发表信息）

---

## 1 领域
- **多会话(multi-session)单用户对话记忆**评测（single user ↔ assistant），目标是长期记忆系统在跨 session 累积信息时，如何在**存在冲突的多条候选记忆**里选出对当前 query “有效(valid)”的那条。
  - quoted（动机/问题定义）：论文把长期记忆挑战表述为不仅要 recall，还要 “retrieve and rank memory items that are valid for the current query”（arXiv HTML Introduction 段落）。

## 2 工具/动作
- **任务形态是 memory-grounded QA**：系统看完（或逐 session ingest）历史后回答 query；不涉及真实世界 device action / tool-use 成功率。
  - quoted：黑盒评估是 “the system must answer conflict-targeted queries using its own memory mechanism”（main.tex 1038–1039）。
- 代码侧为评测脚本集合（A-Mem/LangMem/Letta/MemOS/Mem0/Memobase），无外部动作环境：
  - evidence（repo README 列出 eval 脚本）：https://github.com/TaoZhen1110/MemConflict/blob/17cbc14abfd606ef832b526dc7941872a8de6027/README.md#L82-L103

## 3 动静态（3A/3B/3C，含判定理由）
- **3A frozen/live：frozen**
  - 理由（quoted）：benchmark 是构造好的 multi-session histories + queries + gold labels；“We constructed 12 benchmark instances…”（main.tex 901–903）。固定数据集，非在线持续生成。
- **3B 离线/在线：离线(offline)**
  - 理由（quoted）：评估 query 是在“系统 ingest 到某个 session 后”发出，但仍是离线跑 benchmark：“each query is issued immediately after the system ingests a session …” 且 gold 基于当时可见 prefix（main.tex 588–590）。这属于离线回放式(offline replay)逐 session 评测。
- **3C on-policy/off-policy：off-policy**
  - 理由（inferred，但依据 quoted 定义）：benchmark 的对话历史是合成并固定的，系统不通过自身输出影响后续用户行为/轨迹（无环境闭环）。supporting quote：benchmark construction “simulate … histories … construct evaluation queries and gold labels”（算法1，main.tex 827–850）表明轨迹先固定再评。

> 两个 judge 问题：**离线**（quoted）；**off-policy**（inferred；论文未直接用 on/off-policy 术语）。

## 4 记忆类型（dynamic/static/conditional 三类冲突消解，含例子）
论文把“记忆有效性(validity)”分解成三维：**temporal validity / factual correctness / contextual applicability**，并据此定义三类冲突：
- quoted（总定义）：“MemConflict defines memory validity along three complementary dimensions: temporal validity, factual correctness, and contextual applicability…”（main.tex 583–585）；“Dynamic conflicts … Static conflicts … Conditional conflicts …”（main.tex 583–586）

1) **Dynamic conflict（Temporal validity）**
   - 含义（quoted）：当用户状态真的发生更新(update)，旧状态和新状态都在历史里，系统要选“当前时刻有效”的那条（main.tex 583–586；“identify the temporally valid value …” 803–805）。
   - 例子（inferred，结合 Figure 1）：用户早期说“住在 A 城”，后面真实搬家到“B 城”；问“现在住哪里？”应答 B 而不是 A。
2) **Static conflict（Factual correctness）**
   - 含义（quoted）：后续矛盾陈述不代表真实更新，系统应保持不变事实的 gold value：“static conflicts are constructed only over invariant profile attributes, which remain unchanged…”（main.tex 704–706）。
   - 例子（inferred）：用户出生地/教育背景等本该不变，后来对话里出现一次“说错/撒谎/误记”的矛盾版本；query 要求给出真实不变值。
3) **Conditional conflict（Contextual applicability）**
   - 含义（quoted）：同一偏好在不同条件下有不同取值；多个取值都“各自为真”，但要根据 query 的条件匹配正确的 condition-value binding：“Conditional conflicts … preserve the association between a preference value and the condition under which it applies.”（main.tex 720–723）。
   - 论文例子（quoted）：“a user may prefer coffee in the morning and milk in the evening; both preferences are valid, but their applicability depends on the time of day.”（main.tex 723–724）

## 5 评分 + GT（核心亮点：双层评估 answer-level + retrieval/ranking-level）
- **Answer-level（black-box）：AA（Answer Accuracy）**（quoted 公式 main.tex 863–866）
- **Retrieval/ranking-level（white-box）：SEH@K + SRS**
  - SEH@K（Support Evidence Hit@K）（main.tex 869–872）
  - SRS（Support Rank Score，log 折扣按 rank 给分）（main.tex 873–879）
- **冲突识别诊断指标**
  - Dynamic：UOCS（Update Order Consistency Score）（main.tex 882–886）
  - Static：CRS（Conflict Recognition Score）（main.tex 886–889）
- **GT（gold answer / gold memory item）来源**
  - quoted：gold memory item `m_i^*` 是 “whose content is consistent with y_i^*”（main.tex 861–862）；“All answer and memory-item judgments are produced through LLM-assisted matching followed by human verification.”（main.tex 892–893）
  - 即：gold label 来自合成的结构化 profile/timeline 作为真值，评测时对系统输出与 gold 的匹配由 LLM 辅助 + 人工复核。
- 代码侧也做“检索失败 vs 使用失败(utilization)”分解：https://github.com/TaoZhen1110/MemConflict/blob/17cbc14abfd606ef832b526dc7941872a8de6027/Evaluation/diagnose_failures.py#L106-L166

## 6 数据（structured profile simulation + injected conflicts；合成/质检/规模）
- **生成管线（quoted，算法1）**：从 persona seed 生成 profile，模拟 session timeline，插入 dynamic updates / static conflict mentions / conditional bindings / related-entity distractors，再生成对话与 queries（main.tex 827–850）。
- **结构化 profile 组成（quoted）**：invariant attributes、dynamic status、conditional preferences、personality traits & life goals、related entities（main.tex 604–606）。
- **规模（quoted，Dataset Statistics）**：“We constructed 12 benchmark instances … On average … 52.33 sessions … 203,910.83 tokens … 124.33 evaluation queries.”（main.tex 901–905；表格行 920–943）
- **repo 开源数据现状（quoted）**：仓库当前只放 “six representative sample instances”，最终文件名 `Data/Step4_4.jsonl`（README 34–42）：https://github.com/TaoZhen1110/MemConflict/blob/17cbc14abfd606ef832b526dc7941872a8de6027/README.md#L34-L43
- **human QC（quoted）**：LLM-assisted matching + human verification（main.tex 892–893）。
- 未找到：是否有更大规模完整数据集（除 12 instances 外）在 HF/其他渠道发布。

## 7 开源（github/HF；机构；venue）
- **GitHub**：TaoZhen1110/MemConflict（paper footnote 也指向 GitHub，TeX abstract footnote 219）。
- **HF**：未找到。
- **机构**：quoted 如上（RUC 等）。
- **venue**：未找到（不能把模板 “JACM” 当成最终 venue）。

## 8 时间尺度 + 防泄漏
- **时间尺度（quoted）**：平均每个 instance 52.33 sessions、平均 context length 203,910.83 tokens（main.tex 920–923）。
- **关键防泄漏/评测时点设计（quoted）**：“each query is issued immediately after the system ingests a session … MemConflict treats each query as grounded in the history prefix available at query time, rather than in the full interaction history.”（main.tex 588–592）。含义：评测不是让系统看“全历史+未来”，而是强制按时间前缀(prefix)评估，降低未来信息泄漏。

## 9 被测对象 + baseline（models/memory systems；关键数字）
- **被测 memory systems（quoted）**：A-Mem、LangMem、Letta、MemOS、Mem0、Memobase（main.tex 960–961）。
- **主结果（quoted，表2/表3）**
  - 黑盒 AA：MemOS Average AA **0.5539**（best），Static AA **0.4375**（best），Conditional AA **0.8449**（best），UOCS **0.3818**（best）；LangMem Dynamic AA **0.4966**（best dynamic）；CRS 整体很低，best only **0.2501**（A-Mem）（Table 2，main.tex 1051–1086，尤其 1073–1078）。
  - 白盒（top-3）：MemOS Average SEH@3 **0.6710**、Average SRS **0.5879**（均 best）；LangMem Dynamic SEH@3 **0.7842**、Dynamic SRS **0.7089**（best dynamic）；Letta Conditional SEH@3 **0.9046**（best conditional retrieval hit）（Table 3，main.tex 1120–1155，尤其 1142–1147）。
- 未找到：与“纯 LLM 无记忆/仅长上下文”baseline 的对比；本文主要是 memory system 之间横评。

## 10 失败归因
- **论文的失败分解（quoted）**：把错误拆为 retrieval failures 与 utilization failures：“Figure 8 further decomposes incorrect cases into retrieval failures and utilization failures…”（main.tex 1436–1438）；并指出 dynamic 下 LangMem utilization failure 占比更大、conditional 下多个系统也有 utilization 问题。
- 代码侧也实现了该分解（见上面 `diagnose_failures.py`）。

## 11 语言 / 多模态
- **语言**：论文/提示模板为英文；数据应为英文多会话对话（inferred：repo profile 字段为英文；论文未明确写 “English-only”）。
- **多模态**：未找到（论文 future work 提到可扩展到 multimodal，main.tex 1472 附近，属未来方向，非当前能力）。

## 12 难度分层 / 抗饱和（controlled factors）
- quoted（可控因素列表）：Retrieval Depth、Dialogue Length、Distractor Injection、Query Formulation（direct vs implicit）、Conflict Distance（main.tex 998–1007）。
- quoted（implicit queries 的解释价值）：implicit wording 会降低 SEH@3/SRS/AA，说明更贴近真实用户问法时更难（main.tex 1250–1253）。
- 这些旋钮有助于抗饱和：不是只测一个固定难度点，而是能拉出性能曲线（K 从 2→5 的 SEH@K/SRS 变化，main.tex 1176–1178）。

## 13 insight（动机原话，conflict resolution）
- quoted（核心 gap/贡献）：“existing evaluations mainly assess outcome-level performance or temporal updating, providing limited insight into how systems retrieve and rank … under conflicting alternatives.”（Abstract）；“MemConflict … treats memory validity as a query-conditioned fitness-for-use problem.”（Abstract；main.tex 218–219）
- 直观 insight：把“冲突消解”从模糊的最终答对与否，拆成“是否检索到了对的证据 + 是否把对的证据排在足够靠前 + 是否把证据用对”，让系统诊断可操作。

## 14 对比表反向分析（columns = wins；OMITTED = MileTalk 该项缺失）
**MemConflict 的优势列（wins）**
1) **Conflict taxonomy 明确且可控**：dynamic/static/conditional 对应 temporal/factual/contextual validity（quoted main.tex 583–586）。
2) **Dual-layer evaluation**：AA + (SEH@K,SRS) + (UOCS/CRS)（quoted main.tex 859–890）。
3) **Prefix-at-query-time 评测时点**：每次冲突 session 后立刻发 query，且只允许用当时 prefix（quoted main.tex 588–592）。
4) **可调难度旋钮**：retrieval depth / distractor / implicit query / conflict distance / dialogue length（quoted main.tex 998–1007）。
5) **Failure decomposition**：retrieval vs utilization（quoted main.tex 1436–1438；代码也实现）。

**对 MileTalk 的“反向缺项(OMITTED)”提示（MileTalk no action/no device；想借 conflict-resolution eval 做 C3 版本管理）**
- Omitted-1：无 action/device 评测列——MemConflict 也同样不覆盖，所以这一列不是 MemConflict 的差异点。
- Omitted-2：**conflict resolution 专项诊断列**（建议补）：版本管理/记忆更新最像 MemConflict 的 dynamic + UOCS 与 prefix-time evaluation。
- Omitted-3：**retrieval/ranking 透明层**（建议补）：MileTalk 若主要看 answer-level，需补 SEH@K/SRS 类指标，避免“答对但证据没取对/排序不对”的假阳性。
- Omitted-4：**off-policy 标注**：MemConflict 是 frozen/offline/off-policy（见第3节）。

---

## vs MileTalk（竞品映射卡点）
- **共同点**：都偏“对话记忆评测”，且不以真实工具动作为核心（注：MileTalk 本身有 action/device，MemConflict 无）。
- **MemConflict 值得 MileTalk 借鉴的部件（面向 C3 update/version management）**
  1) **C3 更新一致性诊断**：用 dynamic conflict + **UOCS** 把“是否识别到更新”与“是否保持更新顺序”拆开（quoted main.tex 882–886）。
  2) **版本冲突/同槽位矛盾**：static conflict + **CRS**（暴露“系统可能答对却没意识到矛盾”的风险）（quoted main.tex 1043–1047）。
  3) **双层指标**：把 MileTalk 记忆链路拆成 Answer Accuracy + Retrieval Hit + Ranking score（quoted main.tex 863–880），并做 retrieval-vs-utilization failure decomposition（main.tex 1436–1438）。
  4) **防泄漏评测协议**：严格“query time prefix”评估（quoted main.tex 588–592），对应多会话系统最常见的“未来信息泄漏”坑。
- **3 动静态对照**
  - MemConflict：**3A frozen / 3B 离线 / 3C off-policy**（见第3节）。
  - MileTalk：frozen / 在线 / on-policy。

---
