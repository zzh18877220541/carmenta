# MemoryAgentBench

> **一句话**：用"chunked + incremental multi-turn"统一评测框架，把长文/长对话改造成"逐块注入记忆→多次提问"，系统评测 memory agents 四项核心能力（**Accurate Retrieval / Test-Time Learning / Long-Range Understanding / Selective Forgetting**），并在表格里按被测系统类型（**LCA/RAG/AM**）对齐比较。"统一框架"叙事代表，评记忆系统非 action agent。
>
> 论文：arXiv:2507.05257（ICLR 2026）｜代码：github.com/HUST-AI-HYZ/MemoryAgentBench（MIT, ~347 star）｜单位：UCSD

---

## 1 领域
general memory agents / LLM agent 长期记忆。关注 memorize/update/retrieve long-term information。

## 2 工具/动作
被测对象是 memory mechanisms，非 action agent。三类：**LCA**（Long-Context Agents，历史当 context buffer，超窗 FIFO eviction）/ **RAG**（Simple BM25/TF-IDF、Embedding dense、Structure-Augmented GraphRAG/RAPTOR/HippoRAG-v2/Cognee/Zep/Mem0）/ **AM**（Agentic Memory，有 agentic loops，如 MemGPT/Self-RAG/MIRIX）。动作 = 接收 chunk → 更新 memory → 回答 questions。

## 3 动静态（Dynamics）
- **3A = frozen**：datasets 统一转成固定 chunk 序列 + 固定问题集。
- **3B = 离线**：chunks `c1..cn` 来自重构/curated 数据集，评测前已确定，只是按序"incrementally feed"——模拟在线形态但内容非 agent 生成。
- **3C = off-policy**：chunk + questions 固定，答错不触发后续自适应。TTL 用 two-stage protocol 避免 fully dynamic loop confounds。

## 4 记忆类型（4 能力，每类带例）
1. **Accurate Retrieval (AR)**：Doc QA / LongMemEval(~355K tokens, 300 Q) / EventQA（读 novel 选正确事件）。
2. **Test-Time Learning (TTL)**：MCC（BANKING77/CLINC150/TREC 据先前 labeled examples 分类）/ Recommendation（数千 movie 对话后推荐 20 部）。限"test-time 归纳，不 fine-tune"。
3. **Long-Range Understanding (LRU)**：Novel Summarization（∞-Bench 写 1000-1200 词）/ DetectiveQA（10 novels 71 问跨长叙事）。
4. **Selective Forgetting (SF)**：FactConsolidation（基于 MQUAKE counterfactual edit pairs，新 fact 在后）。例 Single-Hop "Which country was tool A created in?"、Multi-Hop "location of death of spouse of B"。guardrail 显式告知"newer facts have larger serial numbers"。

## 5 评分 + ground truth
metric-to-dataset 映射：**substring_exact_match**（event_qa/ruler/fact）/ **exact_match**（detectiveQA/ICL）/ **Recall@5**（recsys）/ **LLM-as-judge**（longmemeval/summarization，summarization 用 F1 with judge，follows HELMET）。GT 来自重构数据集标签 + 新数据集标准答案（逐子集人工校验比例未找到）。

## 6 数据构造
- 规模：#Q=2071，Context Depth 103k-1.44M tokens。
- 重构既有（RULER/LongMemEval/∞-Bench/DetectiveQA）+ 新构造（EventQA fully automated / FactConsolidation）。human QC 比例未找到。

## 7 开源
github ~347 star MIT。UCSD。ICLR 2026。

## 8 时间尺度 + 防泄漏
incremental chunked 模拟长期交互，context 到 1.44M。TTL 附录有 zero-shot baseline（无 history 接近随机，full memory 显著提升）做 sanity check 证明确实测 test-time learning 非先验。训练集去污染严格声明未找到。

## 9 被测对象 + baseline
LCA/RAG/AM 三类。Table 3 Overall：GPT-4o-mini 42.2、Claude-3.7-Sonnet 49.6（LCA）；BM25 41.5；HippoRAG-v2 41.6、Mem0 21.1、Cognee 20.6、Zep 24.0（RAG）；MemGPT 28.3、MIRIX 26.2、MIRIX(4.1-mini) 37.7（AM）。

## 10 失败归因
核心 = 四能力分解（AR/TTL/LRU/SF）。注：repo README 用 CR（Conflict Resolution）映射 factconsolidation，论文正文用 SF（Selective Forgetting），命名不一致。

## 11 语言 / 多模态
text-only（"sequences of textual inputs"）。多模态未找到。

## 12 难度分层 / 抗饱和
context length 103k-1.44M 分层；FactConsolidation 显式 6K/32K/64K/262K 阶梯。抗饱和设计：inject once query multiple times（一长输入对应多问题，避免浪费且提高 probing）。

## 13 insight
"no unified benchmark for systematically evaluating memory quality in agents"；"long-context benchmarks 不反映 memory agents 的 incremental multi-turn 本质"。

## 14 对比表反向分析
- **Table 1 列**（核心）：把 tested-system-type **LCA/RAG/AM 当对比列**——统一协议对齐不同 memory system families（而非对齐 agent action/task execution）。
- **没列（= MileTalk 入口）**：无 device/tool actions；不测 proactive/procedural action execution；无 on-policy。这些是 benchmark scope 缺口，非低分维度。

## vs MileTalk
- **3 动静态**：frozen/离线（增量喂入模拟在线）/off-policy。
- **它是"统一框架"叙事代表**：统一协议 + 跨 LCA/RAG/AM 对齐 + memory competencies。
- **MileTalk 占位方式**：① 复用 AR/TTL/LRU/SF 语言定义自己的 memory competencies；② 给出覆盖但对方不覆盖的维度（on-policy user adaptation / proactive / procedural / tool-mediated actions），说明这些超出 MemoryAgentBench scope（是"未覆盖维度"非"低分维度"）。
