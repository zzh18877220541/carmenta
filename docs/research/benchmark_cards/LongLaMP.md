# LongLaMP
> 一句话总结：LongLaMP (Long-text Language Model Personalization) 把“个性化”从短文本扩展到多段落长文本生成，并用“cold-start 用户切分 + temporal 时间切分”系统评测 RAG-style personalization 的收益。
> 论文/代码/单位/venue：*LongLaMP: A Benchmark for Personalized Long-form Text Generation*（arXiv:2407.11016, 2024；UMass Amherst + Adobe Research + University of Oregon），代码与数据框架：https://github.com/LongLaMP-benchmark/LongLaMP-Benchmark ，项目主页：http://LongLaMP-benchmark.github.io

---

## 1) 领域（Domain）
- **个性化长文本生成（personalized long-text generation）**，面向**单用户（single user / per-user）**的写作风格与偏好对齐。
  - 论文明确将问题定位为“personalized long-text generation”，并提出基准覆盖 4 类长文本生成任务（quoted）：https://arxiv.org/html/2407.11016v3#S1
- 覆盖 4 个不同域（quoted，任务描述集中在 Benchmark 小节）：https://arxiv.org/html/2407.11016v3#S2.SS2
  1) Email completion / generation（邮件正文补全/生成）
  2) Abstract generation（学术摘要生成，按作者风格）
  3) Product review writing（商品评论长文生成，按用户口吻/偏好）
  4) Topic writing（Reddit 帖子长文生成，按用户风格）

---

## 2) 工具/动作（Tools / Actions）
- 主要“动作”是**文本生成**；个性化通过 **RAG (Retrieval-Augmented Generation)** 把用户 profile 检索到的内容拼入 prompt（quoted）：https://arxiv.org/html/2407.11016v3#S3
- **无外部环境/设备动作**（no device action / tool-use agent），没有执行 API、浏览器、DB 写入等。
- 代码侧体现为“检索 + prompt 拼接 + LLM 生成”：
  - `create_prompt_generator()` 支持 BM25 / Contriever / random / recency(“rec”)（quoted code）：https://github.com/LongLaMP-benchmark/LongLaMP-Benchmark/blob/41412feaadd6d07c74306de1d5e7e3ed3c9abc93/longLaMP/prompts/prompts.py#L72-L103
  - Abstract prompt 明确说“Use the above abstracts as context to understand the style and language of the user”（quoted code）：https://github.com/LongLaMP-benchmark/LongLaMP-Benchmark/blob/41412feaadd6d07c74306de1d5e7e3ed3c9abc93/longLaMP/prompts/prompts.py#L47-L56

---

## 3) 动静态（3A/3B/3C 固定 rubric；含判定理由 + 两个 judge 问题）
### 3A frozen/live：**frozen（冻结）**
- 判定理由：评测基于**预先构建的数据集与固定切分**（User/Temporal settings），不是持续在线接入新数据流或实时交互更新基准。
  - User/Temporal 的切分规则是离线构造（quoted）：https://arxiv.org/html/2407.11016v3#S2.SS3

### 3B 离线/在线：**离线（offline）**
- 判定理由：模型在离线 test set 上生成，与 gold 输出对比打分；没有在线用户反馈回路。
  - 评测指标 ROUGE/METEOR（quoted）：https://arxiv.org/html/2407.11016v3#S2.SS3

### 3C on-policy/off-policy：**off-policy**
- 判定理由：数据来自历史语料（emails/papers/reviews/posts），模型不通过交互策略采样产生训练/评测轨迹；Temporal setting 也只是按时间排序切分，并非在线滚动。
  - Temporal setting 的“最近一条做 test、倒数第二做 val、倒数第三做 train，之前聚合成 profile”（quoted）：https://arxiv.org/html/2407.11016v3#S2.SS3

### Judge questions（显式回答）
- Q1 “更像离线还是在线？”：**离线**（见上 3B）。
- Q2 “更像 on-policy 还是 off-policy？”：**off-policy**（见上 3C）。

---

## 4) 记忆类型（Memory Type）
> 这里的“记忆”是 **user profile P_u**：用户历史/静态信息的聚合（quoted）：https://arxiv.org/html/2407.11016v3#S2.SS1
- **内容型记忆（content memory）**：用户写过的内容本身（emails、papers、reviews、posts）。
- **风格/偏好记忆（style/preference memory）**：通过检索到的历史文本样例隐式传递（论文强调“writing style / style preferences”，quoted）：https://arxiv.org/html/2407.11016v3#S2.SS3
- **实现方式**：不是参数内记忆，而是 **RAG personalization**（把 profile 子集检索后拼 prompt）：
  - “retrieve relevant user data and integrates it directly into the LLM’s input prompts”（quoted）：https://arxiv.org/html/2407.11016v3#S1
- **4 task types 的 profile 组成（quoted）**：https://arxiv.org/html/2407.11016v3#S2.SS2
  - Email：历史 subject-email pairs
  - Abstract：作者历史论文（title + abstract）
  - Review：历史长评（reviewText/summary/rating/product desc）
  - Topic writing：历史 summary-content pairs（Reddit）

---

## 5) 评分 + GT（Metrics + Ground Truth）
- **GT 来源**：每条样本的 target output y 是“用户真实写的长文本”（e.g., email body / abstract / review / post）（quoted）：https://arxiv.org/html/2407.11016v3#S2.SS1
- **主要指标**（quoted）：ROUGE-1、ROUGE-L，另加 METEOR
  - https://arxiv.org/html/2407.11016v3#S2.SS3
- **代码侧指标实现（repo）**：训练脚本用 sacrebleu + rouge + meteor（quoted code）
  - https://github.com/LongLaMP-benchmark/LongLaMP-Benchmark/blob/41412feaadd6d07c74306de1d5e7e3ed3c9abc93/longLaMP/metrics/generation_metrics.py#L10-L28
- **未找到**：human evaluation（论文中是否有人工评测/偏好打分，此次抓取内容里未看到明确段落；如有可能在附录/未抓到部分）。

---

## 6) 数据（Tasks / Splits / Scale）
- **两种设置（quoted）**：User setting（cold start，无用户重叠）与 Temporal setting（同用户按时间递进）
  - https://arxiv.org/html/2407.11016v3#S1
  - https://arxiv.org/html/2407.11016v3#S2.SS3
- **规模（quoted，Table 1 统计）**：https://arxiv.org/html/2407.11016v3#S2.SS3
  - Email Completion：User train/val/test = 3286/958/823；Temporal 3234/833/818
  - Abstract Generation：User 13693/4560/4560；Temporal 22822/4565/4564
  - Product Review Writing：User 14745/1826/1822；Temporal 16197/1831/1784
  - Topic Writing：User 11442/2452/2453；另一个设置为 Random 16347/2452/2452（论文注：topic writing 缺 temporal 信息所以随机分配，quoted）：https://arxiv.org/html/2407.11016v3#S2.SS3
- **数据来源（quoted）**：https://arxiv.org/html/2407.11016v3#S2.SS2
  - Email：Avocado Research Email Collection（私有；论文提到示例为合成以保护隐私）
  - Abstract：Citation Network Dataset (V14)
  - Review：Amazon Reviews Dataset
  - Topic：Reddit TL;DR dataset

---

## 7) 开源（Open-source）
- GitHub：LongLaMP-Benchmark（Python）
  - Stars=9（2025-12-29 时点抓取的仓库元信息；quoted via API result，会随时间变化）
- 关键入口 README 指向数据与训练/评测脚本（quoted）：
  - https://github.com/LongLaMP-benchmark/LongLaMP-Benchmark/blob/41412feaadd6d07c74306de1d5e7e3ed3c9abc93/README.md#L9-L92
- 数据下载：HuggingFace datasets（quoted in repo README）：
  - https://github.com/LongLaMP-benchmark/LongLaMP-Benchmark/blob/41412feaadd6d07c74306de1d5e7e3ed3c9abc93/README.md#L9-L15
- **未找到**：会议/期刊正式 venue（目前显示为 arXiv 版本；是否后续发表未在本次证据中出现）。

---

## 8) 时间尺度 + 防泄漏（Temporal scale + Leakage control）
- **Temporal setting 防泄漏机制（quoted）**：对每个用户按时间排序 d1..dn，把**最新**给 test、次新给 val、第三新给 train，**更早的都聚合进 profile**。
  - https://arxiv.org/html/2407.11016v3#S2.SS3
- 时间尺度体现：评估“known users 的 style preferences 随时间变化”（quoted）：https://arxiv.org/html/2407.11016v3#S2.SS3
- **topic writing 的 temporal 异常**：因为缺 temporal 信息而随机分配（quoted）：https://arxiv.org/html/2407.11016v3#S2.SS3

---

## 9) 被测对象 + baseline（Models / Baselines / Key numbers）
- **被测对象（quoted）**：零样本（zero-shot）与微调（fine-tuned）均做；零样本表中出现 **LLaMA2** 与 **GPT-3.5**（quoted）：https://arxiv.org/html/2407.11016v3#S4.SS2
- **baseline 结构**：Non-Personalized vs Personalized（RAG personalization）对照（quoted 表头）：https://arxiv.org/html/2407.11016v3#S4.SS2
- **检索器 baseline（quoted）**：BM25 vs Contriever：https://arxiv.org/html/2407.11016v3#S3
- **关键数值示例（quoted，User setting 的 Table 2）**：https://arxiv.org/html/2407.11016v3#S4.SS2
  - Abstract Generation，LLaMA2：ROUGE-1 从 0.3508 → 0.3917（personalized）
  - Topic Writing，GPT-3.5：ROUGE-1 从 0.2773 → 0.2904
  - Review Writing，LLaMA2：ROUGE-1 从 0.2766 → 0.2866
  - Email Writing：LLaMA2 ROUGE-1 从 0.1773 → 0.3490（提升非常大；表中 GPT-3.5 缺失用 “-”）
- 论文总述平均收益（quoted）：跨任务平均 ROUGE-1 +30.21%，ROUGE-L +47.5%
  - https://arxiv.org/html/2407.11016v3#S6

---

## 10) 失败归因（Failure attribution）
- 论文在引言明确点出长文本个性化的典型失败模式（quoted）：
  - “maintaining the user’s writing style, coherency, and consistency over long outputs; preventing topic drift …”
  - https://arxiv.org/html/2407.11016v3#S1
- **inferred（推断，非论文逐条归因）**：
  - 当 profile 很大时直接塞入 prompt 会导致性能下降/成本高，论文用 RAG 缓解（quoted 动机：长上下文可能 degrade，见框架段落）：https://arxiv.org/html/2407.11016v3#S3
  - 因此失败常见来源可能是：检索不准（retrieval mismatch）、摘要/风格提炼失真、长输出“漂移/跑题”。

---

## 11) 语言 / 多模态（Language / Modality）
- **单模态文本（text-only）**。
- **语言**：主要是英文（inferred：数据源 Avocado/Amazon/Reddit/Citation Network 均以英文为主；论文未在已抓取段落里显式声明“English-only”，因此标注为 inferred）。

---

## 12) 难度分层 / 抗饱和（Difficulty stratification / Anti-saturation）
- 难度来自两种设置（quoted）：
  - **User setting = cold-start**（训练/验证/测试用户不重叠）
  - **Temporal setting = 同用户随时间变化的最新内容生成**
  - https://arxiv.org/html/2407.11016v3#S1 / https://arxiv.org/html/2407.11016v3#S2.SS3
- 任务层面也有天然难度差异（quoted：任务在 audience/purpose/writing style 等维度差异大）：https://arxiv.org/html/2407.11016v3#S2.SS2
- **未找到**：显式的“难度分桶”（例如按 profile size、输出长度分层报告）作为官方 leaderboard 维度。

---

## 13) Insight（对 MileTalk competitor mapping 有用的点）
- LongLaMP 的核心贡献是把 personalization benchmark 推到**长文本**，同时把“真实落地场景”拆成两类：
  - **cold-start（新用户）** vs **temporal（老用户随时间演化）**（quoted）：https://arxiv.org/html/2407.11016v3#S1
- 方法论上强调**profile storage + retrieval**比 per-user fine-tuning 更可扩展，且降低计算/存储与隐私风险（quoted）：https://arxiv.org/html/2407.11016v3#S1
- 对“profile 存储/写作风格偏好”：LongLaMP 的 profile 主要是“历史文本样例 +（部分任务）属性字段（rating/summary/subject 等）”，再通过检索拼 prompt 来实现“风格迁移”。

---

## 14) 对比表反向分析（LongLaMP 赢什么；MileTalk entry 里可能遗漏什么）
- **LongLaMP 赢在**：
  1) **personalization → long-text generation**（不止短文本/分类/检索），每个样本输出是多段落/长输出（quoted）：https://arxiv.org/html/2407.11016v3#S1
  2) **Temporal split** 明确模拟“生成最新内容 + 用户风格演化”，并给出严格的按时间切分规则（quoted）：https://arxiv.org/html/2407.11016v3#S2.SS3
  3) **RAG personalization** 作为强可扩展 baseline（BM25/Contriever）在多任务上给出定量提升（quoted 表格）：https://arxiv.org/html/2407.11016v3#S4.SS2
- **对 MileTalk competitor mapping 的“反向提醒”（inferred）**：
  - LongLaMP 的任务是“生成质量/风格对齐”评测，不是“memory-to-action agent”（无工具执行、无环境反馈），因此在表格里它更像 **memory-conditioned generation benchmark**，而不是 agentic memory benchmark。
  - Dynamics：它属于 **frozen + 离线 + off-policy**，这点在 MileTalk 若强调 online/on-policy 可能会形成互补对比维度。

---

## vs MileTalk（聚焦差异点；含 3 动静态）
- **任务形态**：LongLaMP = personalized long-text generation；MileTalk（车载 memory-to-action / agent 侧记忆驱动行为）则差异显著。
- **记忆载体**：LongLaMP 把 profile 当检索语料库（历史文本/属性），通过 RAG 注入 prompt；MileTalk 覆盖更广的“跨工具/跨回合行为偏好”会比它更“agentic”。
- **时间维度**：LongLaMP 的 temporal split 用“最新一条做 test”硬约束防泄漏；MileTalk 若要对标，temporal evaluation 会是 LongLaMP 的直接可借鉴机制（quoted 规则）：https://arxiv.org/html/2407.11016v3#S2.SS3
- **动静态（3A/3B/3C）对比**：
  - LongLaMP：**3A frozen / 3B 离线 / 3C off-policy**（见上文第 3 节判定）。
  - MileTalk：frozen / 在线 / on-policy。

---

### Repo 证据索引
- README（数据/训练/评测入口）：https://github.com/LongLaMP-benchmark/LongLaMP-Benchmark/blob/41412feaadd6d07c74306de1d5e7e3ed3c9abc93/README.md
- Prompt + retriever 选择（BM25/Contriever/random/recency）：https://github.com/LongLaMP-benchmark/LongLaMP-Benchmark/blob/41412feaadd6d07c74306de1d5e7e3ed3c9abc93/longLaMP/prompts/prompts.py
- 训练脚本（Seq2SeqTrainer + use_profile/RAG）：https://github.com/LongLaMP-benchmark/LongLaMP-Benchmark/blob/41412feaadd6d07c74306de1d5e7e3ed3c9abc93/longLaMP/train_llm.py
- 指标实现（BLEU/ROUGE/METEOR）：https://github.com/LongLaMP-benchmark/LongLaMP-Benchmark/blob/41412feaadd6d07c74306de1d5e7e3ed3c9abc93/longLaMP/metrics/generation_metrics.py
