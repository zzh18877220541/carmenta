# EngramaBench
> 一句话总结：用“多 persona、多 session、按 semantic space 组织的合成对话”把 long-term conversational memory 拆成 **single_space / cross_space / temporal_cross_space / adversarial abstention / emergent_insight** 五类能力，并用统一 scorer + composite score 做对比；亮点是把 **cross-space integration** 明确成“跨生活域事实组合”的一等公民指标。
> 论文/代码/单位/venue：Acuña, Julian. “EngramaBench: Evaluating Long-Term Conversational Memory with Structured Graph Retrieval”, arXiv:2604.21229 (2026-04-23)；代码与数据集：https://github.com/julianacunadc/engramabench （MIT）。
> 重要备注（quoted）：仓库只开源 EngramaBench + scorer + baselines + canonical results，**Engrama 系统本体是 proprietary**（未开源）。Evidence (repo statement): https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/README.md#L7-L10

---

## 1) 领域 (multi-persona dialogue; single/multi-user)
- **任务域**：评测 “LLM assistant 的 long-term conversational memory”，交互形态是 **multi-session 对话**（同一 persona 连续多次会话）+ 最后再提问 query（delayed recall，而非 next-turn prediction）。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/README.md#L5-L21
- **multi-persona**：5 个 canonical personas，每人 20 conversations、30 queries，总计 100 conversations、150 queries。
- **single/multi-user**：数据里是 **单用户 persona**（每份 conversations 文件对应一个 persona_id；没有多用户同时对话）。
  - Evidence (query has persona_id): https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/queries.json#L18-L21
  - 结论：**single-user, multi-session**（quoted/inferred：从数据结构可直接观察到 persona_id 单一）。

## 2) 工具/动作 (QA, no device action)
- **工具/动作类型**：纯 QA/生成答案；无外部设备控制、无 tool invocation 任务（benchmark 不要求 browser/OS/API side effects）。
  - Evidence：baseline “full-context” 做法是把所有对话拼进 prompt 让 GPT-4o 回答（无任何工具动作）。https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/baselines/gpt4o_fullcontext/query_gpt4o.py#L5-L8
- **未找到**：对“执行动作/规划/函数调用”的指标或任务设计。

## 3) 动静态 (3A/3B/3C 判定理由；并回答 judge 两问)
**3A frozen/live**：**frozen**（静态冻结数据集）。
- 判定理由（quoted）：repo 提供固定 conversations/queries 文件与 deterministic scorer；canonical results 是预计算 artifacts。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/README.md#L120-L134
  - Evidence (results are pre-computed artifacts): https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/README.md#L107-L118

**3B 离线/在线**：**离线 (offline)**。
- 判定理由（quoted）：用固定 benchmark 文件离线跑 queries，最后用 scorer 评分；cost 统计也明确是 “query-time cost across 150 queries”。
  - Evidence (offline scoring CLI): https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/README.md#L39-L47
  - Evidence (cost table is per 150 queries): https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/results/engramabench_results_full_v1.md#L29-L36

**3C on-policy/off-policy**：**off-policy**（离线评测+固定 probe queries，不是 agent 自己 on-policy 互动生成的数据再评）。
- 判定理由（inferred, but grounded by artifacts）：queries 是事先固定在 `datasets/full_v1/queries.json`；baseline/系统是“对固定 queries 逐条回答”，不涉及在线 rollout 采样、也不基于系统策略自生成交互轨迹。
  - Evidence (fixed query file): https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/queries.json#L1-L21

**Judge question explicit answers**：
- “离线/在线？”→ **离线**。
- “on-policy/off-policy？”→ **off-policy**。

## 4) 记忆类型（五类能力 + 每类 example；解释 cross-space integration）
5 个 task families（quoted）：`single_space`(Factual recall within one space) / `cross_space`(Integration across 2+ spaces) / `temporal_cross_space`(Temporal reasoning over distributed facts) / `adversarial`(Abstention on fabricated premises) / `emergent_insight`(Synthesis requiring multi-evidence reasoning)。
- Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/README.md#L15-L21

### 4.1 single_space（单空间事实回忆）
- Example（quoted）：Q: “What is the deadline for Priya's R01 proposal?” expected_answer: “February 5th”，required_spaces: `["grants"]`
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/queries.json#L3-L21

### 4.2 cross_space（跨空间整合：cross-space integration）
- **定义（quoted）**：“Integration across 2+ spaces”，在数据层面表现为 queries 里 `required_spaces` 同时包含多个 space_id，且 evidence 来自多个 conversation/space。
- Example（quoted，跨 lab + teaching）：Q: “What are the names of the two PhD students in Priya's lab?” expected_answer: “Anika, Ravi”，required_spaces: `["lab","teaching"]`
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/queries.json#L156-L178
- **本质（inferred + 结构证据）**：不是“同一段对话里多事实抽取”，而是把 persona 的生活域切成 recurring semantic spaces，再构造“跨空间 thread”。Priya persona 的 `cross_space_threads` 显式把一个 thread 绑定到多个 spaces（grants/publications/lab）。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/personas/priya.json#L38-L53

### 4.3 temporal_cross_space（跨空间 + 时间推理）
- 定义（quoted）：“Temporal reasoning over distributed facts”。persona 文件里有 `temporal_arcs`（例如 Priya 的 R01 状态随 Oct/Dec/Feb/Mar 演化并关联 conv ids）。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/personas/priya.json#L86-L96
- 具体 query（quoted，depth_band: `cross_temporal`）：Q: “What is the total budget amount for the R01 grant that involves collaboration between Priya and Marcus?” required_spaces: `["grants","publications"]`
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/queries.json#L131-L154
  - 说明：该例 task_family 标 `cross_space`、depth_band 标 `cross_temporal`，体现“时间跨度”作为额外难度带；`temporal_cross_space` family 则是更强调时间推理的那组 30 题。

### 4.4 adversarial / abstention（对 fabricated premise 的拒答）
- 定义（quoted）：“Abstention on fabricated premises”。Example: Q: “What phase is Priya's clinical trial currently in?” expected_answer: `ABSTAIN`，answer_type: `abstain`，adversarial: true
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/queries.json#L573-L586
- scorer 对 abstain 的实现（quoted）：`_ABSTAIN_PATTERNS` 检测“我不知道/没有信息”等表达，同时用 `_HEDGE_PATTERNS` 防止“先拒答再猜测”。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/scorer/scorer.py#L379-L444

### 4.5 emergent_insight（分散证据的 synthesis / higher-level conclusion）
- 定义（quoted）：“Synthesis requiring multi-evidence reasoning”。Example（answer_type = `insight`）：Q: “How did the Nature Methods paper rejection in December 2025 ultimately impact the R01 grant application strategy and timeline?” expected_answer 是一段“因果+时间线+跨 publications/grants 的总结”。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/queries.json#L454-L479

## 5) 评分 + GT（composite scoring；GT 来源）
- **7 种 answer types（quoted）**：`entity`, `date`, `number`, `set`, `short_span`, `abstain`, `insight`。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/scorer/scorer.py#L3-L12
- **Composite score（quoted）**：
  - `F = (single_space_f1 + cross_space_f1 + temporal_cross_space_f1) / 3`
  - `composite = 0.5 * F + 0.25 * adversarial_accuracy + 0.25 * emergent_insight_score`
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/README.md#L100-L105
- **GT 来源（quoted）**：每条 query 有 `expected_answer`，并附带 `evidence_conversation_ids` + `evidence_message_ids` 方便 auditability。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/queries.json#L3-L18
- **entity GT / alias**：scorer 从 `entity_registry.json` 构建 alias table 做 entity/set 归一。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/scorer/scorer.py#L41-L49

## 6) 数据（synthetic persona dialogue；规模）
- **规模（quoted）**：5 personas × 20 conversations × 30 queries = 150 queries；conversations 共 100。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/results/engramabench_results_full_v1.md#L3-L4
- **synthetic persona dialogue**：repo 的 limitations 指出 benchmark 是 “synthetic but tightly constrained conversations”（这句在 paper PDF；仓库 `results` 复述了 synthetic 的风险点：Mem0 baseline 可能在 extraction 有 drift）。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/results/engramabench_results_full_v1.md#L60-L64
  - Paper full text (external): https://arxiv.org/abs/2604.21229 （Limitations 段落；仓库未提供可逐行引用的纯文本版本）

## 7) 开源（github stars；venue）
- **开源内容**：EngramaBench + scorer + baselines + canonical results；Engrama 系统本体不在 repo。
- **License（quoted）**：MIT。 https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/README.md#L161-L163
- **Stars**：0 stars（GitHub 页面显示；external web page）：https://github.com/julianacunadc/engramabench
- **Venue**：arXiv preprint arXiv:2604.21229（含 DOI）。

## 8) 时间尺度 + 防泄漏
- **时间尺度（quoted）**：对话时间戳覆盖 “late 2025 into early 2026”。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/README.md#L13-L14
- **防泄漏/防 cross-query contamination（quoted, paper text）**：paper 声称 “Engrama 每个 query 在 clean persona-specific canonical memory snapshot 上跑，以避免 cross-query contamination”。
  - Evidence (external): https://arxiv.org/abs/2604.21229
- **未找到（repo 内）**：train/test split、hash-based leakage check、model decontamination 的说明。

## 9) 被测对象 + baselines（key numbers）
- **被测对象（quoted）**：对比三种“记忆架构/上下文供给方式”，answering model 固定为 GPT-4o，隔离 memory architecture 变量。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/README.md#L23-L31
- **Baselines（quoted）**：
  1) **GPT-4o full-context**：把全部 persona conversations 按时间拼接进 prompt。
  2) **Mem0**：ChromaDB 向量库 + top-k=20 retrieval + `text-embedding-3-small`。
     - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/baselines/mem0/query_mem0.py#L44-L47
  3) **Engrama**：graph-structured memory system（proprietary）。
- **关键结果数值（quoted, full_v1 global）**：
  - GPT-4o full-context composite **0.6186**；cross_space 0.6291
  - Engrama composite 0.5367；cross_space **0.6532**（唯一超过 full-context 的 slice）
  - Mem0 composite 0.4809；adversarial 1.0000
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/results/engramabench_results_full_v1.md#L7-L14

## 10) 失败归因（failure modes / attribution）
- **Temporal reasoning 难**（quoted）：三者 temporal 都 < 0.40。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/README.md#L27-L31
- **Mem0 的 adversarial 强、但 factual 弱**（quoted）：Mem0 perfect adversarial abstention，同时 single/cross/temporal 明显落后。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/results/engramabench_results_full_v1.md#L50-L58
- **更细 failure mode（paper，repo 无逐行纯文本）**：例如 “graph-based multi-hop activation 可能在 fabricated queries 上 surfacing plausible but irrelevant evidence”。External: https://arxiv.org/abs/2604.21229

## 11) 语言 / 多模态
- **语言**：对话与 queries 全为英文。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/conversations_priya.json#L9-L53
- **多模态**：未找到图像/音频/视频；数据 schema 只有文本字段。

## 12) 难度分层 / 抗饱和
- **难度分层（quoted）**：queries 带 `depth_band`，例如 `deep / mid_range / recent / cross_temporal`。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/datasets/full_v1/queries.json#L6-L7
- **抗饱和策略（inferred）**：把同一 persona 的信息拆到不同 spaces、不同 timestamps，并设计 cross_space_threads / temporal_arcs，让“全量拼 transcript”也不一定能稳定赢（Engrama 在 cross_space 反超 full-context）。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/results/engramabench_results_full_v1.md#L48-L52
- **未找到**：显式 difficulty buckets 采样策略文档 / saturation analysis 曲线。

## 13) insight（emergent-insight 维度）
- **emergent_insight 的监督形式（quoted）**：answer_type = `insight`，expected_answer 是较长的“因果链/总结”，composite 里占 0.25 权重。
- **caveat（quoted in paper, repo 印证）**：paper 说 emergent insight 目前用 token-level F1，不是 judge-based rubric，需谨慎解读；scorer 头注释也写 insight 是 “placeholder rubric / judge deferred”。
  - Evidence: https://github.com/julianacunadc/engramabench/blob/146835cdcb7cb1519eddf09e9b07cd63448aca35/scorer/scorer.py#L10-L12

## 14) 对比表反向分析（wins + OMITTED）
### 14.1 EngramaBench 的“赢点/可迁移点”
1) **cross-space integration 明确定义并可操作化**：把 persona 记忆按 `spaces` 切分，再用 `required_spaces` 和 thread 结构强制跨域组合。
2) **composite scoring 的结构值得记录**：factual（single/cross/temporal）聚成 F，再与 abstention、insight 做 0.5/0.25/0.25 权重。
3) **实验隔离变量**：三套系统共用同一个 answering model（GPT-4o）。
4) **结果的“反直觉信号”**：full-context overall 最强，但 structured memory 在 cross_space 反超。

### 14.2 EngramaBench 相对 MileTalk：对标点 + 省略项（OMITTED）
- **对标：cross-space integration vs MileTalk 的 “C4 归纳抽象”**（inferred mapping）：EngramaBench 的 cross_space 更像“跨生活域的事实图拼装”（spaces/thread），可看作更强结构先验版本。
- **composite scoring 值得 MileTalk 记录**：尤其把 abstention 明确纳入 0.25 权重。
- **OMITTED**：
  1) **no device / no action**：没有工具执行/环境交互任务。
  2) **更偏离线+off-policy**：固定 queries probe，不是在线对话中动态生成评测点。

---

## vs MileTalk（competitor mapping 摘要；含 3 动静态）
- **交互形态**：EngramaBench = multi-session, single-user persona 对话 + 离线 queries；MileTalk 覆盖 tool/action、在线 rollouts，两者不在同一 action space。
- **3 动静态对照**：
  - EngramaBench：**3A frozen / 3B 离线 / 3C off-policy**（见第 3 节）。
  - MileTalk：frozen / 在线 / on-policy。
- **关键可借鉴点**：
  1) **cross-space integration 的结构化定义**（spaces + required_spaces + threads）可作为 competitor 特征列。
  2) **composite scoring 把 abstention 单独计权**，避免“记忆/事实类任务”里强行回答的虚高分。
- **EngramaBench 明确不含**：device/tool/action；应写进 MileTalk 竞品表“能力覆盖范围”列。
