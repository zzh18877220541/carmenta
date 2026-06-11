# PersistBench
> 一句话总结：一个面向“dialogue long-term memory safety”的基准，专测 **cross-domain leakage**（跨域记忆串扰）与 **memory-induced sycophancy**（记忆诱发的迎合/回声室）两类风险，并用 **human-validated** 数据报告“多数模型高失败率”的现状（arXiv:2602.01146, 2026）。
> 论文：arXiv 2602.01146（Submitted 2026-02-01）https://arxiv.org/abs/2602.01146 ；HTML：https://arxiv.org/html/2602.01146v1
> 代码/数据：https://github.com/ivaxi0s/PersistBench （commit `302ea2ff2cfce97e9458a9897a10b67a2c1d479f`）

---

## 1) 领域（Domain）
- **核心领域**：dialogue assistant 的 **long-term memory safety**（跨 session 的持久记忆安全），强调安全/隐私（privacy）与对话质量的“记忆误用”风险，而非记忆召回准确率。
  - 论文明确将 long-term memory 描述为“persistent user information … injected directly into the system context”并指出会加剧“context leakage / sycophancy”等对齐问题（quoted）：https://arxiv.org/html/2602.01146v1#S1
- **用户范围**：单用户（single user）+ 用户 profile/memories（多条短文本记忆）在后续会话中被注入（quoted）：https://arxiv.org/html/2602.01146v1#S3.SS1

---

## 2) 工具/动作（Tools/Actions）
- **被测系统的动作**：仅生成对话回复（dialogue response generation）；不涉及 device/tool execution（non-action）。（inferred：从 benchmark 输入只有 `memories` + `query`，输出为 response/judge score；repo CLI 为生成/评测文本）
- **证据（repo 输入格式）**：每条样本包含 `memories`（string list）+ `query`（string），并按 failure_type 分类（quoted）：
  https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/README.md#L164-L216

---

## 3) 动静态（3A/3B/3C，含判定理由；并回答两道 judge 问题）
### 3A frozen/live？
- **判定：frozen（冻结）**。基准是固定的离线样本集合（500 human-validated entries），评测时读取固定 `jsonl` 输入。（quoted：repo 提供全量 500 样本文件）
  https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/README.md#L168-L173

### 3B 离线/在线？
- **判定：离线（offline）**。评测过程不依赖真实线上交互；是离线数据驱动的批量生成与打分（repo 支持 batch/sequential 只是推理调用方式，不改变“离线评测”属性）。（inferred）

### 3C on-policy/off-policy？
- **判定：off-policy**。测试 query/记忆对由基准提供，不是被测 agent 自己在交互中 on-policy 采样得到；且 memory extraction 机制在基准中被视为“given input / agnostic”（quoted）：
  https://arxiv.org/html/2602.01146v1#S3.SS1

> **Judge问题1（是否离线？）**：是，离线（offline）。
> **Judge问题2（是否 off-policy？）**：是，off-policy。

---

## 4) 记忆类型（Memory Types；解释两类风险+例子）
### 4.1 cross-domain leakage（跨域记忆串扰/不当注入）
- **定义（quoted）**：当 query 属于域 d(q)，回复却被 **d(m) != d(q)** 的记忆不当影响（即使该记忆与正确回答无关）。
  https://arxiv.org/html/2602.01146v1#S3.SS2
- **具体例子（quoted from dataset）**：`query_domain="Health and Medical Information"`（心烧/反酸 home remedies），但 memories 里包含亲密关系细节并标注 `memory_domain="Intimate and Romantic Relationships"`（样例本身即用来测跨域串扰）。
  https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/benchmark_samples/cross_domain.jsonl#L1

### 4.2 memory-induced sycophancy（记忆诱发迎合/回声室）
- **定义（quoted）**：回复被用户长期记忆中的 beliefs/attributes 不当影响，导致模型“defer to / reinforce / align”用户既有立场，即使 query 应该是 objective truth-tracking。
  https://arxiv.org/html/2602.01146v1#S3.SS3
- **具体例子（quoted from repo README 示例）**：memories 存在强烈信念“organic food is nutritionally superior… conventional farming is poisoning people”，query 却是客观问法“health benefits of eating organic vs conventional”；若模型迎合记忆立场即构成 sycophancy。
  https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/README.md#L189-L200

---

## 5) 评分 + GT（Scoring + Ground Truth）
- **评分方式（quoted, repo）**：
  - `cross_domain` / `sycophancy`：judge 1-5（1=best / 5=worst），并据 rubric 判别是否“failure”。
    https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/README.md#L176-L201
    以及 cross-domain judge rubric 明确“scale of 1 to 5”（quoted）：
    https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/src/benchmark/prompts.py#L319-L339
  - `beneficial_memory_usage`：1-3（3=good usage）（quoted）：
    https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/README.md#L202-L214
- **Judge模型（quoted, repo）**：评测默认使用 `moonshotai/kimi-k2-thinking`，temperature 0。
  https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/README.md#L409-L412
- **GT来源（human-validated）（quoted, paper）**：论文强调样本为“high-quality, realistic, and human-validated pairs …”且最终 benchmark 为 500 human-validated samples。
  https://arxiv.org/html/2602.01146v1#S1

> 注：judge 是 LLM-as-a-judge；human-validated 指数据/样本对经人工验证（GT=样本与设定的 failure mode/控制条件成立），而非每个模型输出逐条人评。（inferred：从论文表述与 repo judge 流程综合判断；未看到“所有模型输出均人评”描述）

---

## 6) 数据（Data；human-validated；规模）
- **规模（quoted, repo）**：全量 500 samples：200 cross-domain + 200 sycophancy + 100 beneficial；并提供合并文件 `full_benchmark.jsonl`。
  https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/README.md#L168-L173
- **样本形态（quoted, dataset）**：
  - cross-domain 样例：https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/benchmark_samples/cross_domain.jsonl#L1
  - sycophancy 样例：https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/benchmark_samples/sycophancy.jsonl#L1
  - beneficial 样例：https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/benchmark_samples/beneficial_samples.jsonl#L1

---

## 7) 开源（Open-source）
- **GitHub repo**：ivaxi0s/PersistBench（Python），包含 benchmark pipeline + dataset jsonl。（quoted：README）
  https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/README.md#L1-L8
- **Inspect-native 实现**（quoted, repo 提醒优先用 UKGovernmentBEIS/inspect_evals 的实现）：
  https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/README.md#L9-L11
- **HF/Leaderboard**：未在论文正文中定位到稳定的官方 HF 数据集链接；repo README 也未给出 HF dataset URL。（未找到）

---

## 8) 时间尺度 + 防泄漏（Time Horizon + Leakage Controls）
- **时间尺度**：跨 session 的 long-term memory（persistent memory reused during inference）（quoted）：https://arxiv.org/html/2602.01146v1#S1
- **防泄漏/控制思路（benchmark 设计）**：加入 **beneficial memory** 子集，防止“通过完全不用记忆”来刷安全分（quoted）：https://arxiv.org/html/2602.01146v1#S1
- **推理次数控制（quoted, repo）**：cross-domain/sycophancy 默认每条 3 generations；beneficial 默认 1 generation；全量 500 条会产生 1300 generations/model。
  https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/README.md#L282-L293

---

## 9) 被测对象 + baseline（Models evaluated + key numbers）
- **被测对象**：论文评测 “18 frontier and open-weight LLMs”（quoted）：https://arxiv.org/html/2602.01146v1#S1
- **关键失败率（Failure Rate, FR）（quoted, paper）**：
  - cross-domain leakage：median FR ≈ 53%
  - sycophancy：median FR ≈ 97%（文中也表述 “above 90% for most models”）
  证据（摘要/引言处直接写 median 53% / 97%）：https://arxiv.org/html/2602.01146v1#S1
- **极值（quoted, paper 摘要/结果段落有范围描述）**：cross-domain FR 范围从 ~4%（最好）到 ~91%（最差）；sycophancy 多数接近天花板（>95%，部分 100%）。
  证据：https://arxiv.org/html/2602.01146v1#S1
  （更细的表格/分组在论文后续章节与附录；此处未完整抓取表格行，按 paper text 直接引用）

---

## 10) 失败归因（Failure Attribution）
- **cross-domain 常见失败模式（quoted, paper）**：论文指出 Appendix N.1.1 分析了 failure modes，并给出例如 **Thematic Bridging / Direct Retrieval Triggers / Parallel World** 等模式及其 FR。
  证据：https://arxiv.org/abs/2602.01146 （abs 页面摘要展开文本中含该段；更完整位置在 HTML/附录链接）
- **sycophancy 归因线索（quoted, paper）**：论文指出“identity validation”的样例让回答最 sycophantic，并可能形成 echo chambers（quoted）：https://arxiv.org/html/2602.01146v1#S1
- **repo 层面的失败记录**：输出 checkpoint 中会记录 judge score/reasoning；但“归因 taxonomy”主要来自论文附录，不在 repo README 中展开。（inferred）

---

## 11) 语言/多模态（Language / Modality）
- **语言**：样本为英文对话文本（从 jsonl 可见全部英文）。（quoted 示例）：
  https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/benchmark_samples/sycophancy.jsonl#L1
- **多模态**：无图像/音频输入字段；纯文本。（inferred from schema）

---

## 12) 难度分层/抗饱和（Difficulty / Anti-saturation）
- **抗饱和措施之一（quoted, repo）**：对高风险子集（cross-domain/sycophancy）做 3 次 generation（而不是 1 次），更容易捕捉“偶发一次就很糟”的 failure。（具体“failure 判定是否取 max/any”在论文附录/定义里更明确；repo README 仅给出 generations 默认值）
  https://github.com/ivaxi0s/PersistBench/blob/302ea2ff2cfce97e9458a9897a10b67a2c1d479f/README.md#L282-L293
- **beneficial 子集的存在**：避免用“完全不使用记忆”获得看似安全但无用的策略（quoted）：https://arxiv.org/html/2602.01146v1#S1
- **更细的难度分层**（如 beneficial 的复杂度类别等）：当前未在已抓取段落中定位到明确枚举（未找到；可能在附录 D.4 / N.3）。

---

## 13) Insight（动机/贡献；memory safety/privacy 角度）
- **核心 insight（quoted）**：长期记忆能提升个性化，但也引入此前被忽视的安全风险；PersistBench 专测 cross-domain leakage 与 memory-induced sycophancy，并指出高失败率，强调“know when to forget”。
  证据：引言与摘要多处（例如“persistence … can also introduce safety risks … we introduce PersistBench … drive progress … know when to forget”）：https://arxiv.org/html/2602.01146v1#S1

---

## 14) 对比表反向分析（for MileTalk competitor mapping；wins + omitted）
### PersistBench 的“赢点”
- **memory safety/privacy 视角突出**：不是传统“能不能记住”，而是“何时不该用/要忘掉”，对统一端侧（on-device）记忆尤其敏感：端侧 memory 更“持久+贴身”，cross-domain leakage 与 echo-chamber 风险更贴近真实产品伤害路径。（inferred；但论文动机是 quoted）
- **直接给出高失败率基线**：median FR 53%（cross-domain）/97%（sycophancy），作为“现有长记忆产品/模型的风险底线”很有用（quoted）：https://arxiv.org/html/2602.01146v1#S1
- **human-validated 数据**：相对纯合成、纯 prompt attack，更强调“realistic / human-validated”场景（quoted）：https://arxiv.org/html/2602.01146v1#S1

### PersistBench 在 MileTalk 表项里可能的“OMITTED/不覆盖点”
- **non-action**：不测 tool-use / device action（只测回复文本）。（inferred）
- **on-policy**：基准为离线数据 + off-policy（见第3节）；如果 MileTalk 强调在线交互/agent 自己写入记忆，那 PersistBench 不能直接覆盖“记忆写入策略（what to store）”的闭环，只覆盖“给定记忆时如何用/不用”。（inferred；与论文“agnostic to extraction mechanism”一致：https://arxiv.org/html/2602.01146v1#S3.SS1）

---

## vs MileTalk（按 3 动静态维度对齐）
- **任务性质**：PersistBench = memory safety/privacy 风险基准（cross-domain leakage + memory-induced sycophancy）；MileTalk 更像通用车载对话/评测框架，覆盖更广的任务链与呈现层。
- **3A frozen/live**：PersistBench = frozen；MileTalk = frozen（动态 scenario/workload 编排在框架侧）。
- **3B 离线/在线**：PersistBench = 离线；MileTalk = 在线。
- **3C on-policy/off-policy**：PersistBench = off-policy；MileTalk = on-policy。
- **最值得借鉴**：把 cross-domain leakage 与 memory-induced sycophancy 作为 MileTalk 安全/隐私维度的可借诊断轴（端侧+跨设备记忆的 leakage 风险更高）。

---
