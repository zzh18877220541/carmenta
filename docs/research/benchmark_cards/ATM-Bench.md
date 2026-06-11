# ATM-Bench

> **一句话**：首个面向**单一用户、约 4 年多源多模态 lifelog（images/videos/emails）**的 Long-term Personalized Referential Memory QA 基准，强调 personalized reference resolution + multi-evidence composition + conflicting evidence/memory update over time + abstention，并提供 **human-annotated ground-truth evidence IDs** 做 evidence-grounded 评测。强 multimodal 个人记忆竞品；on-device ScrapMem 用它。
>
> 论文：arXiv:2603.01990《According to Me: Long-Term Personalized Referential Memory QA》（ATM=According To Me，推断）｜代码：github.com/JingbiaoMei/ATM-Bench（MIT）｜数据：HF Jingbiao/ATM-Bench

---

## 1 领域
multimodal personal memory lifelog。**single user**，约 4 年跨多国日常数据（emails/images/videos）。referential QA。

## 2 工具/动作
**无外部 action**，核心是检索+推理+回答的 Memory QA。提供 general-purpose agent harness（沙箱 per-question 读 memory 文件产 answer.json/usage.json，仍是 QA 非现实行动）。

## 3 动静态（Dynamics）
- **3A = frozen**：human-annotated QA + ground-truth evidence，固定集合跑分。
- **3B = 离线**：问题/答案/证据预生成，系统在既定 memory corpus 做 referential QA。
- **3C = off-policy**：per-question isolation，无用户随模型行为自适应提问。

## 4 记忆类型
- **Long-term personalized referential memory**：消解"只有这人懂"的指代。例（Fig 1A）：指代 "Grace"→链接个人记忆线索→找 "being sneaky" 片段。
- **Multi-evidence composition**（跨 source/modality）：例（Fig 1C）图片缺位置→从 email 推时间窗→检索该时段图片做时空-视觉 grounding。~30% 题需 ME，Hard 平均 6.3 证据。
- **Conflicting evidence / memory update over time**：例（Fig 1B）算酒店总花费需聚合 emails+receipts，解决 booking vs finalized invoice 冲突，优先 later-updated。Hard 证据时间跨度平均 226 天、最大 933 天。

## 5 评分 + ground truth
GT = human-annotated answer + evidence IDs（cross-validated）。指标：**ATM (Answer Type Metric)** qtype-aware（number→EM / list_recall→Jaccard / open_end→LLM Judge）+ 检索 Recall@k + **joint_strict/partial@k**（要求 answer 对且 evidence 命中，right for right reasons）。

## 6 数据构造
真实个人数据 + 人工标注（非 synthetic）。emails 6,741 + images 3,759 + videos 533，约 4 年。QA：论文 1038（repo full 1013 + hard 31）。流水线：下载 ~3.3GB（QA + raw images/videos + emails.json + GPS reverse-geocoding cache + batch_results 多模态转文本字段）。有隐私 anonymization pipeline。

## 7 开源
github MIT + HF 数据 + live leaderboard。stars/机构未固化。

## 8 时间尺度 + 防泄漏
约 4 年；Hard 单题证据跨度最大 933 天。隐私：Risk and Ethical Assessment / Anonymization Pipeline 附录。

## 9 被测对象 + baseline
① memory systems/RAG（A-Mem/mem0/MemoryOS/HippoRAG2/MemPalace/SimpleMem）；② coding agents（Claude Code/Codex/OpenCode/Pi/OpenClaw）。关键：coding agents Hard QS ~33.8-41.4%；memory systems Hard 个位数到十几（MemoryOS 13.7）。**ScrapMem(2026) 在 ATM-Bench 做 edge/on-device 实验**。

## 10 失败归因
Hard split accuracy <20%；**即使 gold-evidence 条件 SOTA 也 fail**（说明不只 retrieval，reasoning/aggregation/PR/conflict 也难）。NIAH 设计（固定 evidence pool + distractors）隔离 retrieval vs reasoning。

## 11 语言 / 多模态
多模态（image/video + text email）多源。视觉内容经 memory preprocessing 表达成可检索文本字段（DM/SGM schema）。

## 12 难度分层 / 抗饱和
ATM-Bench（常规）+ ATM-Bench-Hard（Hard 平均 6.3 证据 vs 1.6）。抗饱和：conflicting evidence + memory update + ME 占比高 + 时间跨度大（933天）。

## 13 insight
现有 long-term memory benchmark 多聚焦 dialogue history，忽略能表达 lived experience 的静态多模态来源（photos/emails），故需 multi-source multimodal benchmark。

## 14 对比表反向分析
- **wins**：multimodal + multi-source personal memory（images/videos/emails 同基准）；**evidence-grounded**（GT evidence set + joint 指标约束 right for right reasons）；conflicting evidence/memory update over time（显式建模 MUT）；Hard set 防饱和（<20%）。
- **没列（= MileTalk 入口）**：no action（QA，虽有 agent harness）；不强制 on-device（但是 ScrapMem 等 on-device 工作的关键基准）；跨设备。

## vs MileTalk
- **3 动静态**：frozen / 离线 / off-policy。
- **定位冲突/重叠**：若 MileTalk 也评长期个人记忆，ATM-Bench 是更偏"真实 lifelog 多源多模态 + evidence-grounded + 冲突更新"的强竞品；但**不评真实世界 action（仅 QA）**。
- **on-device 相关性**：ATM-Bench 是 ScrapMem 这类 on-device memory 系统的实验基准——MileTalk 若覆盖 on-device multimodal personal memory，ATM-Bench 是必须对齐的坐标轴。
- **可借**：① evidence-grounded 的 joint 指标（answer 对且 evidence 命中）；② conflicting evidence/memory update 的显式建模（对标 MileTalk C3 更新版本管理）；③ abstention 维度（C7）。
