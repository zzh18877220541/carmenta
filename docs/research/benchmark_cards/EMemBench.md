# EMemBench

> **一句话**：把 agent 在游戏里跑出的 trajectory **程序化转成可验证 GT 的 QA**，用 **Query Horizon Control (QHC)** 控制查询窗口防长度偏置，对 episodic memory 做强客观评分（text Jericho + visual Crafter，覆盖 single/multi-hop recall/induction/temporal/spatial/logical/adversarial）。轨迹→可验证问题→客观评分范式极强，对 MileTalk 直接可借。
>
> 论文：arXiv:2601.16690（ACL ARR 2026 January）｜代码：github.com/InternLM/EMemBench（Apache-2.0/数据 CC BY-NC 4.0, ~10 star）｜单位：NTU/Fudan/Shanghai AI Lab

---

## 1 领域
interactive games 作 controllable environments：text-only Jericho（交互小说）+ visual Crafter（开放世界生存，64x64 RGB + HUD）。

## 2 工具/动作
- Text(Jericho)：自然语言 parser command（"take lantern"/"go north"）。
- Visual(Crafter)：64x64 RGB + HUD，移动/交互/采集/制作。
- **评分动作**：非主观 judge 打分，而是 trajectory → programmatic QA → deterministic/verifiable GT → exact scoring。

## 3 动静态（Dynamics）
- **3A**：Play 阶段 live，QA 阶段 frozen（基于日志/状态重建静态提问）。
- **3B = 在线（为主）**：被测 agent 先跑一局生成 trajectory，再从该 trajectory 生成 QA 并让同一 agent 回答（experience-conditioned）。另有 fixed context 对照（非默认）。
- **3C**：QA 阶段 off-policy（不再改 env state，回溯 QA）；trajectory 采集是 on-policy-ish（agent action-driven）。

## 4 记忆类型（7 类，每类带 Table 2 例）
- **Single-Hop recall**："How many wood_sword did you have at step 120?"
- **Multi-Hop recall**："What was the action 4 steps before the first SLEEP step?"
- **Induction**："What was the longest consecutive run of MOVE_UP?"
- **Spatial**："At step 103, in which direction was the nearest lake?"
- **Temporal**："Did food value first fall below 7 before you first collect wood?"
- **Logical**："What was the cause of your death?"
- **Adversarial**："At which step did you first collect diamond?"（未发生→GT="not answerable"）

## 5 评分 + ground truth（客观范式核心）
- **范式**：每个 template 是小程序——选 evidence steps → 生成 NL 问题 → 用底层 game signals 算 deterministic GT → 生成 metadata。
- GT 来源：Jericho（score/moves/location/inventory/candidate actions）+ Crafter（health/inventory/entities/position/map/achievements）。
- **Answerability controls + adversarial negatives**：template 定义可回答 preconditions，故意 fail preconditions 生成 adversarial（GT="not answerable"），使 answerability 成可控变量。
- **QHC (Query Horizon Control)**：把 evidence selection + GT 限制在 step 1..N prefix window，问题文本明确 scope（"From step 1 to 50…"），防"强记忆 agent 活更久被问更长跨度"的不公平。

## 6 数据构造
**generator 非固定 dataset**。Text：15 Jericho games（seed 42）；Visual：Crafter 5 固定 seeds {1,42,43,100,123}。step budget：text 200 / visual 500。产物 logs.jsonl + frames + map + qa.jsonl（含 GT）。

## 7 开源
github ~10 star（code Apache-2.0, data CC BY-NC 4.0）。NTU/Fudan/上海AI Lab。ACL ARR 2026 January。

## 8 时间尺度 + 防泄漏
step-indexed trajectory（t=1..T，可问 step 120/事件间隔/first-last）。**QHC 防长度偏置**。trajectory-conditioned 生成减少 test-set leakage（但不能完全消除模板记忆）。

## 9 被测对象 + baseline
in-context prompting vs persistent memory（Mem0/LangMem/A-MEM）。backbone：GPT-5.1/Qwen2.5-32B/Qwen3-32B；VLM：Qwen3-VL-32B/InternVL3.5-38B。关键：text-only best Qwen3-32B+A-MEM Overall 51.9；GPT-5.1 in-context text 49.7/visual 43.8。bottleneck：Induction 34.2(text)/20.2(visual)，Visual Spatial best 24.3。"far from saturated"。

## 10 失败归因
7 类错误：evidence localization error / long-horizon aggregation failures / visual grounding mistakes / reasoning confusion / answer-explanation inconsistency；最难：global object counting under partial observability + target-reaching with obstacles。

## 11 语言 / 多模态
multimodal：text Jericho + visual Crafter（64x64 RGB）。

## 12 难度分层 / 抗饱和
"far from saturated"，Induction/Spatial bottlenecks。QHC 是 controlled exposure constraint（reshapes error types 非单纯变易）。生成时按 ability category 平衡分布。

## 13 insight
把 memory evaluation 从"给定固定 history 的 QA"改成 **experience-conditioned**：每 agent 先 interact 生成自己的 episode，再从中程序化生成 QA + deterministic GT，使记忆"形成过程"进入评测闭环。QHC 把"对齐 query horizon"变可控实验条件，打掉长跑 agent 不公平 confound。

## 14 对比表反向分析
- **wins**：**trajectory→verifiable questions→objective scoring**（非 LLM-judge，template 算 GT + "not answerable" adversarial）；**QHC 防长度偏置**；细粒度诊断（ability taxonomy + failure modes）。
- **没列（= MileTalk 入口）**：非机器人/设备（game env）；on-policy（QA 阶段 off-policy 回溯）；真实 action execution。

## vs MileTalk
- **3 动静态**：Play live/QA frozen｜在线（trajectory-conditioned）｜QA off-policy。
- **最值得借（强相关 judge 客观性）**：① **"trajectory→可验证问题→deterministic GT" 客观评分范式**——把 MileTalk 对话/任务轨迹转成可程序验证的问题（尤适合可验证事实/状态变化/工具调用日志）；② **QHC**——统一曝光窗口（只允许问 step/turn 1..N）减少"强系统跑更久→更难问题"confound；③ **adversarial GT="not answerable"**——把未发生/不可证伪问题变强约束测试，避免靠常识瞎猜混分（对标 MileTalk C7 抗幻觉）。
