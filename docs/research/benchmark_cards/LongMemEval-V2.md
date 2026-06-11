# LongMemEval-V2

> **一句话**：LongMemEval V1 的继任者，把评测对象从"user chat history"转到 **web/enterprise agent 的环境经验记忆（experience memory）**，统一成可落地的 **Insert/Query memory module 接口**，用固定轨迹 haystack 做 context-gathering，同时报 **answer accuracy + query latency**，并用 **LAFS（log-latency integrated frontier score）** 做 accuracy-latency frontier leaderboard。统一 memory 服务接口 + latency 指标对 MileTalk 端侧约束直接可借。
>
> 论文：arXiv:2605.12493（UCLA）｜代码：github.com/xiaowu0162/LongMemEval-V2（Apache-2.0, ~30 star）

---

## 1 领域
web agent "experienced colleague"式的环境经验记忆（非 user chat history）。两域：web + enterprise（customized ServiceNow/Magento/Postmill，来自 WebArena/WorkArena）。是否 single user 在 schema 层未找到。

## 2 工具/动作
- **统一 memory 接口**：backend 须实现 `insert(trajectory)` + `query(query, query_image=None)`，query 返回 multimodal context items（`{"type":"text"|"image","value":...}`）。
- 轨迹来自 WebArena/WorkArena++ 经 AgentLab harness（统一 state repr + action space + ReAct base agent）。
- **评测时 agent 不在真实网页执行**——被测对象是 memory module，消费已存在 trajectories（离线回放），输出 evidence 给固定 reader LLM。

## 3 动静态（Dynamics）
- **3A = frozen**：haystack 是预构造的"question→trajectory ids"映射文件，固定 tiers（small 100 trajectories 共享 / medium ~500/question）。
- **3B = 离线**："curate from multimodal web agent trajectories"，评测把预收集 trajectories sequentially insert 进 memory，非 agent 在线生成。
- **3C = off-policy**：harness 从 questions 文件加载构造 prompts，无交互式用户随 agent 改后续输入。

## 4 记忆类型（5 类）
1. **Static state recall**：记 landmark/page layout/module affordance/细微 state 差异（true/false、MCQ、short answer）。
2. **Dynamic state tracking**：像 world model，给 states+actions 理解环境如何变（需跨多 states 综合证据）。
3. **Workflow knowledge**：定制环境里完成 recurring task 的步骤（很多只能从失败轨迹答出）。
4. **Environment gotchas**：识别本环境反复出现的本地失败模式。题目框成"经验不足的同事发 message+screenshot"场景，LLM judge 要求命中≥1 reference insight 且不矛盾。
5. **Premise awareness**：识别"别处成立但当前 deployment 不成立"的假设。构造 wrong-premise abstention 题，须在 `\boxed{}` 解释 flaw（只说 UNKNOWN 不指出 flaw 算 0）。

## 5 评分 + ground truth
- 两核心指标：**accuracy + query latency**（harness 测 `memory_query_duration_seconds`）。
- accuracy：structured 用 normalized string matching，free-form 用 LLM judge。gotchas/premise 用专门 judge prompt。
- **LAFS**：`average_T best_accuracy_under_budget(T)`，T 在 log-latency 上均匀分布——制度化 accuracy-latency frontier 比较。

## 6 数据构造
- 451 手工标注问题；每题配长 haystack，最大 500 trajectories / 115M tokens（small ~25M / medium ~115M）。
- 轨迹池：WebArena 599 + WorkArena/++ 941，成功率 52%（用 Codex + GPT-5.2/5-mini rejection sampling 收集）。
- 多模态：context/question 都可 MM（含 screenshot）。
- 人工：questions manual annotation + human experts 验证 core haystack 轨迹-答案对应。

## 7 开源
github ~30 star Apache-2.0。UCLA。

## 8 时间尺度 + 防泄漏
- history 深到 25M/115M tokens，但每题平均仅需 1.4 条 answer-bearing trajectory（min 1 max 5）——needle 极稀疏。
- 防泄漏：手工筛题确保强 proprietary LLM 不能仅靠 parametric knowledge 答对（≥2/4 模型答错才保留）。按时间切分细节未找到。

## 9 被测对象 + baseline
memory systems（非端到端 web agent），Query 输出喂固定 reader。baseline：no_retrieval / rag_query_to_slice(+notes) / agentrunbook_r / codex / agentrunbook_c。关键：AgentRunbook-C 72.5% avg（最强 RAG 48.5%、coding agent 69.3%，但 latency 高）。frontier 参考点（small）：RAG+notes 51.0@0.2s、Codex 69.9@177s、AgentRunbook-C 74.9@108s——清晰的 accuracy-latency 权衡。

## 10 失败归因
有 error analysis（Figure 7）但具体归因正文未抓到。代码 category map 到 static/dynamic/procedure/gotchas + abstention variants。更细 retrieval vs reading vs premise error 未找到。

## 11 语言 / 多模态
**多模态明确支持**：query 接 query_image，memory context 允许 image items，harness 把 image 计入 token。语言主要英文（inferred）。

## 12 难度分层 / 抗饱和
两档 tier（Small 25M / Medium 115M tokens）。抗饱和靠 **haystack 深度 + needle 稀疏**（非更难题文本），逼 memory module 做更强索引/筛选/evidence 组织。

## 13 insight
相对 V1 核心转向：从 user-assistant chat 的 long-term memory → agent trajectory 的 environment experience memory，宣称首个把 history 扩到 100M+ tokens。接口 insight：context-gathering formulation 把 memory 做成可插拔模块（Insert/Query + 固定 reader），直接测 memory quality 而非间接用 downstream task success。

## 14 对比表反向分析
- **wins**：统一 memory service interface（Insert/Query + multimodal）；**latency 一等公民 + LAFS frontier 制度化**；环境经验 taxonomy（static/dynamic/workflow/gotchas/premise + premise-aware abstention）。
- **没列（= MileTalk 入口）**：偏 QA over trajectories（off-policy + 离线），不测"在线探索-写入-再用记忆提升未来策略"闭环；有 latency 但无 device-form（端侧功耗/存储/断连）约束建模。

## vs MileTalk
- **3 动静态**：frozen/离线/off-policy。
- **可直接借**：① **统一 memory module API（Insert/Query）** 作为被测对象边界（把 memory 从 policy 剥离，便于可重复评测）；② **query latency 指标 + LAFS frontier scoring**——车载端/边缘端尤其看重时延，可抄评测协议形态；③ **premise awareness/abstention judge**（须指出 premise flaw 非简单 UNKNOWN）——车载错误前提致危险决策同理。
- **差异**：无 device-form unification；off-policy 离线回放（MileTalk 的 on-policy 是差异化优势，但也意味着难做成 LAFS 那种固定 frontier）。
