# Mem2ActBench

> **一句话**：把"长期记忆"从"能不能答出记忆里的事实（recall）"推进到"能不能把分散在长期对话历史里的约束**落到可执行 tool call 的参数上（memory-to-action / parameter grounding）**"，用 **parameter-level F1 + Tool Accuracy (TA)** 配合 **blinded discriminator 防泄漏**保证任务"非看题就会"。memory-to-action 评分方法学对 MileTalk 直接相关。
>
> 论文：arXiv:2601.19935（ACL ARR 2026 January）｜代码：anonymous.4open.science（本次 403 不可达）｜单位：中科院信工所 + 国科大

---

## 1 领域
persistent assistants 长期、被打断的交互：用户不重复约束，系统须 store + retrieve + apply 长期记忆，尤其把缺失参数补全到 tool invocation。

## 2 工具/动作
输出 tool invocation `C=(t*, P)`：选工具 + 参数集，参数值须从 memory chain 显式抽取或推理。**不真执行**——形式化为"给定 memory sequence M + query q 生成 tool call ĉ"的生成/匹配评测。参数例：机票 `city="Seattle"/price=500/time="09:00"`；账户 `id="AX-9920"`（"ends in 9920"算 partial leakage 会被拒）。

## 3 动静态（Dynamics）
- **3A = frozen**：固定 `(M, q)` 输入，输出预测 tool call，无在线环境状态闭环。
- **3B = 离线**：多源合成长历史 → Fact Evolution Chain → reverse-generate queries → 固定 benchmark instances。
- **3C = off-policy**：数据从 ToolACE/BFCL/OASST1 合成并规范化到英文，固定分布。

## 4 记忆类型
- **Fact Evolution Chain / memory evolution chain**：把对话抽取的 facts 组织为"topics 随时间更新"的序列，做冲突消解（local resolution + global topological sort）。
- 抽取结构：fact triple `(attribute, fact, source ID)`，entity-bound attributes 减少跨实体误合并。
- 定位：inference-driven memory utilization（对比 retrieval benchmarks）。

## 5 评分 + ground truth
- **F1**（parameter-level precision/recall）+ **BLEU-1** + **Tool Accuracy (TA)**（tool 正确且所有参数完全匹配才 True）。
- 主结果 provide ground-truth tool 以隔离 tool-selection 错误，聚焦 memory-based parameter grounding。
- GT：从 memory chain 构 fully specified gold tool call，参数值须来自 chain 显式抽取/推理，fuzzy match + LLM verifier 校验 memory-anchoring。

## 6 数据构造
- 多源合成：ToolACE（8000 samples 重写成多轮对话）+ BFCL_v3（静态 query+GT 扩成多轮）+ OASST1（conversational noise，翻译到英文）。
- 规模：2,029 long-context sessions，平均 12-13 turns，400 memory-dependent tool-use queries（实验用 429 sessions）。
- 人工：5 expert annotators，每项≥2 人复核。抽样验证率：Fact Extraction 96.5% / Conflict Resolution 86.7% / Memory Dependency 91.3%。

## 7 开源
匿名 4open.science（本次 403）。中科院信工所+国科大。ACL ARR 2026 January。

## 8 时间尺度 + 防泄漏
多 session、interruption-heavy（Session 数 2029 作为 temporal span）。**防泄漏（STAR）**：reverse generation 强制 parameter omission + reference dependency；lexical leakage filter（精确匹配/数字/token overlap/结构化 ID）；**blinded LLM discriminator**——只给 query + tool docs **不给 memory**，让它尝试重构 C，若能推出参数则判 "Solvable Without Memory" 拒绝。

## 9 被测对象 + baseline
7 memory frameworks：Long-term Memory(RAG)/Generative Agents/SCM/LangMem/MemTree/Mem0/A-Mem。backbone Qwen2.5-7B/32B/72B，BGE-m3 embedding。关键（平均 F1/BLEU/TA）：LTMemory 31.97/66.57/89.82、MemTree 29.90/66.59/92.42、Mem0 22.56/62.73/95.91、LangMem 19.93/60.09/96.67（注意 TA 高但 F1 低 = 工具选对但参数 grounding 差）。

## 10 失败归因
有 Error Mode Diagnosis（§5.5），但具体类别/比例本次未抓到正文（未找到）。另有 Memory Distance / Parameter Grounding Complexity / Tool Selection Robustness 分析章节。

## 11 语言 / 多模态
英文（OASST1 非英文翻译成英文）。无多模态。

## 12 难度分层 / 抗饱和
有 Memory Distance / Complexity / Tool Selection Robustness 分析，但具体分层数值本次未抓到。

## 13 insight
现有 memory benchmark 多为显式问答检索（"what is the user's budget?"），真实挑战是"given underspecified instruction，infer what constraints to retrieve，ground them into executable tool invocation"。

## 14 对比表反向分析
- **wins**：Reasoning=Inference（非 retrieval）；Memory Evolution=✓；Tool use=✓；Leakage control 强（reverse gen + lexical filter + blinded discriminator）。
- **没列（= MileTalk 入口）**：device-form unification（只关注 tool schema/参数）；离线最终 tool call 匹配（非 trajectory 逐步审计）；off-policy；proactive 仅能力定义非在线自驱动评测。

## vs MileTalk
- **3 动静态**：frozen/离线/off-policy。
- **可直接借（方法学）**：① **parameter-level F1 + Tool Accuracy 二级指标**（TA strict + F1 细粒度，适合 error attribution/回归）；② **blinded discriminator 防泄漏**（给 query+tool docs 禁看 memory，能推出就剔除）——MileTalk 做 memory-to-action 最怕"看题猜出来"，这是通用强组件；③ **memory-anchoring 约束**（参数值须 trace 回 memory chain + fuzzy match + LLM verifier，减少 GT 自身幻觉）。
- **差异**：无 device-form unification；评最终 tool call 匹配非逐步审计；无 on-policy user。
