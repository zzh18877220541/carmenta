# PerMemBench
> 一句话总结：用“session-level storage gating(该不该写入/该不该记)”把**个性化记忆**问题显式化为二分类，并用 **F1 / FNR(False Negative Rate) / FPR(False Positive Rate)** 专门评估“worth-storing vs transient”的写入决策质量。
> 论文：*Personalize-then-Store: Benchmarking and Learning Personalized Memory for Long-horizon Agents* (arXiv:2605.25535v1, 2026-05) https://arxiv.org/abs/2605.25535v1 ｜ 代码：https://github.com/yeonjun-in/PerMemBench (KAIST)

---

## 1) 领域
- 覆盖：multi-domain、multi-year 的用户-助手交互历史，用于评测“长期记忆系统是否能为不同用户学到不同的 worth-storing 标准”。论文明确强调“users exhibit heterogeneous agent use patterns across various domains”，并给出 Alice/Bob 在 “Recipe Advice vs Travel Plan” 上 worth-storing 取舍相反的例子（见论文 Introduction 段落与 Figure 1 附近）
  证据（论文）：https://arxiv.org/html/2605.25535v1 （Introduction）

---

## 2) 工具/动作 (tool/action)
- 仅评测 **memory write / store gating**（是否把一个 session 写入长期记忆；不涉及外部设备动作、环境执行）。
- 仓库中把任务描述为“Decide whether the current session should be stored in long-term memory.”（session-level 写入开关）
  **Evidence**（repo, `6_personalize_summary.py`）: https://github.com/yeonjun-in/PerMemBench/blob/0992351bbdcfd0561031d330cf58dacacefd2afa/6_personalize_summary.py#L45-L64
  ```python
  PREDICT_PROMPT = """\
  You are a memory policy agent for an AI assistant.
  Decide whether the current session should be stored in long-term memory.
  ...
  Predict **memory_required**:
  - true  = long-horizon session ...
  - false = transient session ...
  """
  ```

---

## 3) 动静态（按 3A/3B/3C，含判定理由；并显式回答 judge questions）
### 3A frozen/live：**frozen（离线固定日志）**
- 理由：PerMemBench 是预生成的多 session 对话与标注（reference memories / memory_required），评测时读取固定数据跑 pipeline；不需要在线与真实用户交互生成新轨迹。
  证据（论文对 pipeline 的描述是“fully automated data generation pipeline”，并给出固定统计表 Table 1）：https://arxiv.org/html/2605.25535v1#S5 （Data Analysis）

### 3B 离线/在线：**离线（offline）**
- Judge Q1（离线/在线）回答：**离线**。
- 理由：评测对象在固定 benchmark 上做存储/检索/回答；数据不是通过被测系统在线采集。Table 1 给出静态/动态两个数据集的固定规模统计。
  证据（论文 Table 1 统计描述）：https://arxiv.org/html/2605.25535v1#S5

### 3C on-policy/off-policy：**off-policy**
- Judge Q2（on-policy/off-policy）回答：**off-policy**（更准确：**data generation 与被测 memory policy 解耦**）。
- 理由：对话由 dual-simulator 合成，评测“memory system/策略”是在**既定对话历史**上运行；不是策略在线采样产生交互分布。
  证据（论文对“dual-simulator”与 agent simulator “without prior access to the skeleton” 的描述）：https://arxiv.org/html/2605.25535v1#S3.SS3

---

## 4) 记忆类型（personalized memory storage strategy：该不该写入）
- 核心记忆对象不是单纯“能不能回忆”，而是“**对不同用户/不同 domain**，哪些 session 值得写入（worth-storing）”。论文用 “worth-storing contexts / transient interactions / session-level storage gating” 来定义。
  证据（论文 Introduction，强调 worth-storing 因人而异，并提出要 bypass transient sessions）：https://arxiv.org/html/2605.25535v1
- **具体例子（quoted from paper, 语义引用）**：Alice 把 “Recipe Advice” 当 long-horizon、把 “Travel Plan” 当 transient；Bob 相反（honeymoon planning 等），导致同一 domain 的写入价值对不同用户不同。
  证据（论文 Introduction / Figure 1 附近）：https://arxiv.org/html/2605.25535v1

---

## 5) 评分 + Ground Truth (GT)
### 5.1 Storage gating 指标（F1/FNR/FPR）
- PerMemBench 专门把“session-wise gating quality”当成一个分类任务来评估（论文写明报告 **F1、False Negative Rate(FNR)、False Positive Rate(FPR)**；并解释 FN/FP 含义：
  - **FN**：worth-storing session 被错判 transient（该写入但没写入）
  - **FP**：transient session 被错判 worth-storing（不该写入却写入、浪费预算）
  证据（论文 Evaluation Metrics 小节）：https://arxiv.org/html/2605.25535v1#S7.SS1.SSS3
- **注意**：仓库脚本本身主要算 precision/recall/F1（TP/FP/FN/TN），并未直接出现字符串 “FNR/FPR”（属于论文报告层面的派生指标）。
  证据（repo 计算 TP/FP/FN/TN 与 F1）：https://github.com/yeonjun-in/PerMemBench/blob/0992351bbdcfd0561031d330cf58dacacefd2afa/6_personalize_summary.py#L325-L345

### 5.2 GT 来源（GT memory / reference memories）
- life skeleton 里定义 **GT Memory**，包括 `user_profile`（跨项目长期累计）与 `ongoing_state`（项目内状态，项目结束重置），并要求每条 GT memory 配 probing_question 与 answer（用于后续 retention QA 评测）。
  **Evidence**（repo prompt 明确写了 GT Memory 的结构与规则）：https://github.com/yeonjun-in/PerMemBench/blob/0992351bbdcfd0561031d330cf58dacacefd2afa/2_1_generate_life_skeleton_bf_shift.py#L17-L43
  ```python
  - GT Memory: Ground-truth information an ideal memory system MUST store from the event.
      - user_profile  : Stable facts about the user. Persists across ALL future projects/sessions.
      - ongoing_state : Current project context. Is RESET when the project ends.
  ```
- pipeline 在运行时会把 session 的 `gt_memory`（含 fact / probing_question / answer）存入 snapshot，供后续评测。
  **Evidence**（repo `run_utils.py` 保存 `gt_memory` 字段）：https://github.com/yeonjun-in/PerMemBench/blob/0992351bbdcfd0561031d330cf58dacacefd2afa/run_utils.py#L46-L96

---

## 6) 数据（multi-year multi-domain synthetic；scale）
- 数据由 fully automated pipeline 合成（user profile → life skeleton/timeline → dialogue generation dual-simulator）。
  证据（论文 Abstract/Section 3）：https://arxiv.org/html/2605.25535v1#S3
- **规模（quoted from paper Table 1，静态 PerMem-Benchs 与动态 PerMem-Benchd）**：
  - PerMem-Benchs：sessions 平均 54（min 26 / max 78），timeline 平均 17 months，总 tokens 平均 314K（max 522K），ref memories 平均 53（max 72）
  - PerMem-Benchd：sessions 平均 104（min 62 / max 148），timeline 平均 28 months，总 tokens 平均 634K（max 1M），ref memories 平均 97（max 146）
  证据（论文 Table 1 段落）：https://arxiv.org/html/2605.25535v1#S5.SS1

---

## 7) 开源（repo/stars/venue）
- GitHub：https://github.com/yeonjun-in/PerMemBench
  - stars：**8**（inferred：2026-06-01 本地查询 GitHub API 得到的 stargazers_count；会随时间变化）
  - pushed_at：2026-05-26（同上 API 查询）
  证据（inferred，非论文/代码内固定信息）：GitHub repo API 查询结果。
- Venue：未见正式 conference/journal（**未找到**）。当前以 arXiv 预印本形式发布：https://arxiv.org/abs/2605.25535v1

---

## 8) 时间尺度 + 防泄漏
- 时间尺度：按论文 Table 1，PerMem-Benchs 覆盖至 20 months，PerMem-Benchd 覆盖至 32 months（multi-year/multi-month long-horizon）。
  证据：https://arxiv.org/html/2605.25535v1#S5.SS1
- 防泄漏：论文/仓库未看到明确 train/test split、去重、或 leakage prevention 机制描述（**未找到**）。
  - 但从任务性质看：评测是固定合成数据；若用于训练 gating 模型，需要额外说明划分策略（此处不推断）。

---

## 9) 被测对象 + baseline（key numbers）
- 被测对象：memory systems + 个性化 wrapper（session-level storage gating），并比较 universal policy vs oracle/perfect gating vs 若干 gating baseline（Greedy/Context-aware/Structure-aware 等在论文中描述）。
  证据（论文贡献与实验设置）：https://arxiv.org/html/2605.25535v1#S7
- **key numbers（quoted from paper Table 2，示例）**：论文给出 gating 分类性能（F1/FNR/FPR），例如对某些 LLM + gating method 组合报告 F1（↑）、FNR（↓）、FPR（↓）。
  证据（论文 Table 2 所在段落）：https://arxiv.org/html/2605.25535v1#table.caption.12
  > 说明：当前抓取到的 HTML 分段里没能直接抽到 Table 2 的整表文本行（但目录与摘要里明确出现 Table 2 与这些指标/数值）。因此这里只给到“表存在与指标定义”的引用；若需要“逐行抄表”，需要对 PDF 做逐页精读/抽取（本卡片先不硬编表格数字）。

---

## 10) 失败归因（failure modes / attribution）
- 论文结论导向：**perfect gating 有显著收益**，但“accurate gating remains an open and critical challenge”；并指出在 imperfect gating 下，某些 baseline 甚至会低于 Universal（误把 transient 写进去或错过 worth-storing）。
  证据（论文 Abstract + Introduction 段落）：https://arxiv.org/html/2605.25535v1
- 在仓库实现层面，也能看到 gating 的 fallback 行为：例如 LLM predict 失败时默认 `memory_required=True`（偏向多写入，可能抬高 FPR；这是实现细节，不等同论文结论）。
  **Evidence**（repo `6_personalize_summary.py` predict_session exception fallback）：https://github.com/yeonjun-in/PerMemBench/blob/0992351bbdcfd0561031d330cf58dacacefd2afa/6_personalize_summary.py#L137-L146

---

## 11) 语言 / 多模态
- 语言：主要为 **English**（prompts 与生成/评测脚本均为英文提示词；inferred）。
  证据（repo prompt 英文）：https://github.com/yeonjun-in/PerMemBench/blob/0992351bbdcfd0561031d330cf58dacacefd2afa/6_personalize_greedy.py#L44-L69
- 多模态：未看到图像/音频等多模态输入输出（**未找到**）。

---

## 12) 难度分层 / 抗饱和
- 难度来源 1：multi-domain + 长时间线 + 高 token 量（单用户可到 1M tokens history），要求系统在噪声里做“该不该写”与“写什么”。
  证据（论文 Table 1 + 紧随其后的分析段落）：https://arxiv.org/html/2605.25535v1#S5.SS1
- 难度来源 2：提供 **PerMem-Benchs(Static)** 与 **PerMem-Benchd(Dynamic)**（profile shift），把“用户模式变化”作为额外挑战（抗饱和维度之一）。
  证据（论文 Section 4 介绍 profile shift / PerMem-Benchd）：https://arxiv.org/html/2605.25535v1#S4
- 是否有显式分层标签（easy/medium/hard）或 curriculum：**未找到**（不推断）。

---

## 13) Insight（对 MileTalk competitor mapping 有用的点）
1) PerMemBench 的独特点不是“回答对不对”，而是把 personalization 的关键瓶颈提纯成：**storage gating (should it be remembered?)**，并用分类指标（F1/FNR/FPR）对写入门控做可解释诊断。
2) 它把“个性化”落到 **user-specific agent use profile**：同一 domain 对不同用户 worth-storing 标准相反；因此 universal memory policy 会系统性浪费预算或错失关键上下文。
   证据（论文 Introduction 的 Alice/Bob 对照）：https://arxiv.org/html/2605.25535v1

---

## 14) 对比表反向分析（PerMemBench “赢在哪里”，以及对 MileTalk 条目应标注的 omitted 点）
- PerMemBench 强项：
  - **明确评测点**：写入门控（session-level）本身，而不是把写入决策隐含在最终 QA/任务成功率里。
  - **指标可诊断**：FNR/FPR 拆解“漏记关键 vs 乱记噪声”。
  - **profile shift**：动态版专门测“用户使用模式变化后是否还会写对”。
- PerMemBench 缺口（相对很多 agent benchmark / 也对应 MileTalk 的差异）：
  - **无 device / environment action**（只做 memory IO 与 QA judge）。
  - **off-policy**：不测 on-policy 工具调用导致的数据分布反馈环。
- MileTalk competitor mapping 里建议的“反向标注（OMITTED）”：
  - 若 MileTalk 条目强调 agentic actions / tool-use / on-policy evaluation：则 PerMemBench 在这些维度应标 **OMITTED**（它不是 action benchmark）。
  - 但在“该不该记/该不该写入（storage gating）”维度，PerMemBench 是应重点对齐的对标项。

---

## vs MileTalk
- **相同点**：都可用于衡量 memory system 在长程个性化里的有效性（尤其是“记忆价值判断”）。
- **关键差异**：PerMemBench 把 personalization 的瓶颈聚焦为 **storage gating**（该不该写入），且以 **offline + off-policy** 的固定合成历史进行评测；并且没有跨设备/外部动作执行。
  - storage gating 的“session is long-horizon vs transient”的定义在仓库 prompt 中写得很清楚：
    Evidence：https://github.com/yeonjun-in/PerMemBench/blob/0992351bbdcfd0561031d330cf58dacacefd2afa/6_personalize_summary.py#L55-L63
- **3 动静态总结（给对比表直接填）**：
  - 3A frozen/live：frozen
  - 3B 离线/在线：离线（已回答 Judge Q1）
  - 3C on-policy/off-policy：off-policy（已回答 Judge Q2）
