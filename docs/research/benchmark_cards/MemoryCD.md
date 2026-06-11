# MemoryCD
> 一句话总结：用 **Amazon Reviews 2023** 的真实多年跨品类用户行为，构建 **12 domains** 的超长上下文（最高 ~387K tokens）“用户记忆”基准，评测 LLM agents 在 **single-domain / cross-domain（cold-start）** 个性化任务上是否能逼近真实用户反馈。
> 论文/代码/单位/venue：arXiv:2603.25973 (Lifelong Agent @ ICLR 2026 workshop)；GitHub `AgentMemoryWorld/MemoryCD`（MIT）；作者单位含 Roblox / U. Illinois Chicago / U. Cambridge（quoted from paper header: https://arxiv.org/html/2603.25973v1）

---

## 1 领域 (Domain)
- **结论**：Cross-domain personalization in e-commerce（Amazon），同一 user 跨多个 product domains 的长期偏好迁移与冷启动。
- **证据（quoted）**：论文摘要明确是 “cross-domain memory benchmark derived from lifelong real-world behaviors in the Amazon Review dataset… across years and multiple domains… 12 diverse domains”。
  - https://arxiv.org/html/2603.25973v1#abstract1
- **12 domains 完整名单**：**未找到**（论文多处写 “12 domains”，Appendix C/Table 6 给 domain-level stats；需从 PDF/附录逐行确认，当前未逐行摘出）。

---

## 2 工具/动作 (Tools/Actions)
- **结论**：是 “memory-to-decision” 的推荐/生成评测，不涉及真实设备/网页操作；agent 的“动作”是输出预测（rating / ranking / summary / review text）。
- **证据（quoted）**：论文将任务形式化为 `f_theta: (M_u, X) -> Y`，Y 是 task-specific output space（动作输出）。
  - https://arxiv.org/html/2603.25973v1#S2 (Task Settings and Problem Formulation)
- **代码侧（quoted）**：开源 harness 的 4 个任务是 `rating_prediction, review_summarization, review_generation, item_ranking`。
  - https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/evaluation_all_4task_cross_domain.py#L12-L14
  - README tasks 表：https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/README.md#L154-L162

---

## 3 动静态（3A/3B/3C，含判定理由）
### 3A frozen/live：**frozen**
- **判定**：数据集与评测输入是固定的 JSONL “logged behavior”，不是在线与真实用户交互的 live stream。
- **证据（quoted）**：仓库直接读取 `cross_domain.jsonl` 做评测；没有在线环境或交互循环。
  - https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/README.md#L132-L143

### 3B 离线/在线：**离线 (offline)**
- **判定**：离线批量 evaluation；ground truth 来自历史 Amazon review/rating，不是线上 A/B。
- **证据（quoted）**：cross-domain loader 明确 “Test set: last --num-test interactions … Memory: interactions from source domains”。
  - https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/evaluation_all_4task_cross_domain.py#L5-L10
  - 实现（取 target domain 的最后 N 条作为 test，timestamp 排序）：https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/eval_core.py#L730-L774

### 3C on-policy/off-policy：**off-policy**
- **判定**：模型输出不会影响后续数据分布（没有交互采样/环境反馈回流）；评测完全基于 logged dataset 的既有用户行为作为 GT。
- **证据（quoted）**：loader 从文件读取固定记录；且 test 是固定的 “last N interactions”。
  - https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/eval_core.py#L730-L778

> 两个 judge 问题明确回答：**3B=离线**；**3C=off-policy**。

---

## 4 记忆类型 (Memory type)
- **结论**：以单个 user 的长期行为轨迹构成 “user memory” `M_u`，内容含 `(item, metadata, rating, timestamp, text)`；支持 **single-domain** 与 **cross-domain** memory source；cross-domain 用其他域的历史作为 target 域冷启动记忆。
- **证据（quoted）**：`M_u = {(i, m_i, r_{u,i}, t_{u,i}, x_{u,i})}`，其中 `x` 包含 title 与 full review text。
  - https://arxiv.org/html/2603.25973v1#S2
- **cross-domain cold-start（quoted）**：target domain evaluation + memory from other domains，“reflects realistic cold-start user scenarios”。
  - https://arxiv.org/html/2603.25973v1#S2.SS5.SSS0.Px2

---

## 5 评分 + Ground Truth (Metrics + GT)
### 5.1 Metrics
- **MAE (Mean Absolute Error)** / **RMSE (Root Mean Square Error)**：评分预测误差。
  - https://arxiv.org/html/2603.25973v1#S2.SS1
- **NDCG@K (Normalized Discounted Cumulative Gain at K)**：top-K 排序质量。
  - https://arxiv.org/html/2603.25973v1#S2.SS2
  - 代码实现（single relevant item 的 NDCG）：https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/eval_core.py#L394-L415
- **ROUGE（主用 ROUGE-L）**：文本生成与参考文本的重叠。
  - https://arxiv.org/html/2603.25973v1#S2.SS3
  - 代码实际算 `rouge1` 与 `rougeL`：https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/eval_core.py#L312-L336
- 备注：README 还列 BLEU-1/4、BERTScore、Recall@K，但 competitor mapping 关注 MAE/RMSE/NDCG@K/ROUGE 四个主维度即可。

### 5.2 Ground Truth (GT) 来源
- **结论**：GT 来自真实 Amazon 用户的 rating、review title、review text、以及候选集中的真实选择/偏好信号（通过 logged data 构造）。
- **证据（quoted）**：“real-world behaviors in the Amazon Review dataset” 且对比 synthetic persona；Table 1 的 “Real User / Real Feedback” 维度。
  - https://arxiv.org/html/2603.25973v1#abstract1

---

## 6 数据 (Data)
- **数据源（quoted）**：Amazon Reviews 2023。 https://arxiv.org/html/2603.25973v1#S3
- **数据形态（quoted, repo README）**：统一 cross-domain JSONL，每行一个 user，按 domain 分组 interactions；interaction 字段含 `parent_asin, rating, title, text, timestamp`（ranking 还需 `negative_parent_asins`）。
  - https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/README.md#L132-L152
- **规模（quoted）**：context length 从 ~11K 到 >314K tokens；cross-domain aggregated 最大 context length ~387K tokens，cross-domain 有 323 users / 969 samples。
  - 证据（Appendix C/Table 6 描述片段）：https://arxiv.org/abs/2603.25973
  - **未找到**：Table 6 逐行完整重建（需 PDF/HTML Appendix C 逐行摘录）。

---

## 7 开源 (Open-source)
- **代码仓库**：https://github.com/AgentMemoryWorld/MemoryCD
- **许可证（quoted）**：MIT。 https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/LICENSE
- **数据集发布（quoted）**：HuggingFace `WZDavid/MemoryCD`。
  - https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/README.md#L9-L16
- **Stars / venue**：Stars **未找到**（websearch 截图显示过 2 stars 但不作为严格证据）；单位/venue 见卡片顶部。

---

## 8 时间尺度 + 防泄漏 (Timescale + Leakage control)
- **时间尺度（quoted）**：“lifelong real user behaviors spanning years”。 https://arxiv.org/html/2603.25973v1#abstract1
- **防泄漏 split（quoted, code-level）**：按 timestamp 排序，**target domain 的最后 `num_test` 条作为 test**，其余作为 memory（single-domain）；cross-domain 则 memory 来自 source domains，test 仍取 target 最后 N。
  - cross-domain：https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/eval_core.py#L730-L774
  - single-domain split helper：https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/eval_core.py#L275-L286

---

## 9 被测对象 + baselines（models/memory systems；含关键数值）
### 9.1 被测对象（quoted）
- **论文评测对象**：14 个 long-context LLM backbones × 6 个 memory methods baselines。
- **证据（quoted）**：论文 4.1 写 “We evaluate 14… LLM backbones… in combination with 6… memory methods… include direct long-context prompting… LoCoMo, Mem0, ReadAgent, MemoryBank, and A-Mem”。
  - https://arxiv.org/html/2603.25973v1#S4.SS1

### 9.2 仓库实现的 baseline（quoted）
- repo 是 “minimal evaluation harness”，只内置两种 memory-selection 方法：`long_context`（按 recency）与 `rag`（BM25 retrieval）。
  - README methods 表：https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/README.md#L163-L170
  - `build_method()` 只支持这两种：https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/eval_core.py#L677-L694
- 说明（inferred）：论文中的 6 个 memory methods 不一定全在该 repo 完整复现；repo 更像统一评测入口 + 一个轻量 baseline。

### 9.3 关键数值（quoted，来自论文 Table 3 的可见片段）
- 论文在 single-domain long-context prompting 下给出具体分数（例如 Home & Kitchen / GPT-5 的 ranking N@3 = 0.610 等）。
  - https://arxiv.org/html/2603.25973v1#S3
- **未找到**：所有任务/所有模型/所有方法的完整 SOTA 数字（表很长，需逐表抓取）。

---

## 10 失败归因 (Failure analysis)
- **归因 1：cross-domain memory 引入噪声，需抑制无关域信息（quoted）**：论文在 cross-domain setting 定义里强调 “transfer consistent/core preference signals… while suppressing irrelevant domain-specific noise”。
  - https://arxiv.org/html/2603.25973v1#S2.SS5.SSS0.Px2
- **归因 2：source-target semantic alignment 关键（部分证据 quoted）**：“usefulness of a memory source is highly domain-dependent… Electronics -> Home & Kitchen improves MAE… Books weaker transfer, introduces noise”。
  - https://arxiv.org/abs/2603.25973

---

## 11 语言/多模态 (Language / Modality)
- **结论**：纯文本（text-only），无图像/音频/视频；内容是英文 Amazon reviews（inferred）。
- **证据（code-level）**：prompt 直接拼接 `Title/Rating/Review/Product/Description` 等文本字段；无多模态接口。
  - https://github.com/AgentMemoryWorld/MemoryCD/blob/4cee5ebbf8a1ac4c933bde147006217e04678370/eval_core.py#L460-L488

---

## 12 难度分层/抗饱和 (Difficulty / anti-saturation)
- **核心难点（quoted）**：cross-domain setting 明确是 “realistic cold-start user scenarios”，memory 是异构跨域长上下文（容易分心）。
  - https://arxiv.org/html/2603.25973v1#S2.SS5.SSS0.Px2
- **抗饱和机制（inferred）**：1) 超长上下文（万到几十万 tokens）压 long-context 理解与 memory routing；2) cross-domain 的 domain mismatch 增加噪声与 negative transfer 风险。

---

## 13 Insight（动机/贡献的可引用表述）
- **quoted（动机句）**：“Real users express consistent personal tastes across various scenarios, and cross-domain memory can largely increase the cold-start user experiences.”
  - https://arxiv.org/html/2603.25973v1#S1
- **quoted（贡献定位）**：“the first benchmark that assesses long-context user-centric memory across domains with real user feedback.”
  - https://arxiv.org/html/2603.25973v1#abstract1

---

## 14 对比表反向分析（killer columns；MileTalk 该怎么对齐/补位）
### 14.1 MemoryCD 用来“秒杀”现有 benchmark 的三列（quoted）
论文 Table 1 强调的 killer columns：
- **Synthetic vs Real User**：MemoryCD 属于 Real User（不是 persona/LLM-simulated）。
- **Cross-domain**：MemoryCD 是跨域（✓）。
- **Real feedback**：有真实用户反馈信号（rating/review）。
- **证据（quoted, Table 1 字段与 MemoryCD 行）**：Table 1 列含 “Data Source… User Level… Cross-Domain… Real Feedback”，“MemoryCD (Ours)” 均为 ✓。
  - https://arxiv.org/html/2603.25973v1#S1

### 14.2 与 MileTalk competitor mapping 的“反向补位”
- **MemoryCD 的强项**：1) Real User + Real feedback（Amazon logged behavior）；2) Cross-domain cold-start；3) 长时间跨度/超长上下文（years + 10K~300K+ tokens）；4) 用 rating/ranking/text 的 GT 指标衡量 user satisfaction proxy，而不仅是“检索到事实没”。
- **MemoryCD 弱覆盖（= MileTalk 可差异化）**：
  - **真实动作/设备/网页操作闭环**：MemoryCD 动作空间是文本预测/生成，不是 device-form unification 或 tool-use trajectory（inferred）。
  - **on-policy 在线交互**：MemoryCD 是 offline + off-policy，不含在线更新导致的行为分布变化评测。

---

## vs MileTalk
- **共同点（inferred）**：都落在 “memory for personalization / user modeling” 大类。
- **MemoryCD 的 killer dim（quoted）**：Table 1 把 “Real User / Cross-domain / Real feedback” 作为区分维度。 https://arxiv.org/html/2603.25973v1#S1
- **关键差异**：
  - MemoryCD：**3A frozen，3B 离线，3C off-policy**，动作=预测/生成；不做 device-form unification。
  - MileTalk：frozen / 在线 / on-policy，含跨设备动作执行。
  - 因此在 competitor mapping 上，MemoryCD 更像“真实用户跨域个性化记忆评测基准”，而不是“有工具链/设备操作的在线 agent”。
- **可借鉴**：MemoryCD 的 “Real User + Real feedback” 维度可作为 MileTalk 对比表中“数据真实性”一列的强对照（MileTalk 若为合成/沙盒，需明确标注差异与理由）。
