# KnowU-Bench

> **一句话**：用"可复现 Android Emulator + LLM user simulator + 隐藏 persona/暴露行为日志"评测 **preference inference** 与 **proactivity（act/ask consent/silent + post-rejection restraint）**。其 online user simulator 会条件于 agent 的 `ask_user` 提问生成不同回复，因此**是 on-policy**——继 CAR-bench 后第二个 on-policy 竞品。
>
> 论文：arXiv:2604.08455《KnowU-Bench: Towards Interactive, Proactive, and Personalized Mobile Agent Evaluation》｜代码：github.com/ZJU-REAL/KnowU-Bench（Apache-2.0, ~69 star）｜单位：浙大

---

## 1 领域
mobile GUI，可复现 Android。single-user personalization + routines + proactive assistance（从行为历史推断偏好 / multi-turn 追问缺失偏好 / proactive 决定 intervene/seek consent/remain silent）。

## 2 工具/动作
GUI grounded execution（ADB/UI：click/scroll/input_text/navigate）+ **`ask_user`**（user 交互）+ answer/finished。Observation 带 `ask_user_response`。所有 GUI action 改 emulator state（下单/发消息/设闹钟）。proactive 三选一：direct execution / propose & confirm / remain silent。

## 3 动静态（Dynamics）
- **3A = frozen**：每 task 从固定 emulator snapshot 起，reset interaction history。
- **3B = 在线**：online benchmark，live GUI 环境实际执行 + programmatic verification（非对预生成轨迹做 action matching）。
- **3C = on-policy（关键）**：agent 发 `ask_user`，user simulator 返回 free-form reply，显式条件分布 `r_t ~ π_u(·|m_t, P, S)`，并基于 dialogue history 构造 prompt。**换 agent 提不同问题，user 后续话语会变** = on-policy。

## 4 记忆类型
- **Preference inference**：hidden profile P（只给 user simulator）+ exposed log H（只给 agent），防直接读 persona。例（persona YAML）："Sugar-free Coca-Cola (绝不 Pepsi)"、外卖平台 Tuantuan > Chilemei。
- **Proactivity / routine memory**：proactive task 完全省略显式指令，agent 只拿 time/location/GUI state 决策。例：`weekend_sleeper` Friday 23:00 关掉 07:30 闹钟。

## 5 评分 + ground truth
Hybrid = rule-based judge + LLM-as-judge，融合 `S_i = λ_i·S_rule + (1-λ_i)·S_llm`。GT：rule-based 用 verifiable states（order/event/alarm/拒绝后违规），LLM judge 用 extracted evidence + dialogue trace 对 rubric 打分。

## 6 数据构造
- 192 tasks / 23 apps（42 general / 86 personalized / 64 proactive）。
- online user simulator π_u（LLM-driven，grounded in profile P + state S + dialogue history；实验用 gpt-4o）。
- synthetic/real 混合（自建电商/外卖/社交后端 + Docker），权威定性未找到。human QC 未找到（只见 programmatic verification + LLM judge）。

## 7 开源
github ~69 star，Apache-2.0。浙大。

## 8 时间尺度 + 防泄漏
per-task reset（固定 snapshot + reset interaction history，time-sensitive 任务 override device time）。**profile 对 agent 隐藏**防直接读 persona 泄漏。train/test split 防泄漏未找到。

## 9 被测对象 + baseline
11 models（UI-Venus/MAI-UI/GUI-Owl + Qwen3-VL/3.5 + Gemini/Claude/Seed）。关键：Claude Sonnet 4.6 overall 60.4 / general 81.0 / personalized 44.2 / proactive 68.8。

## 10 失败归因
明确 failure composition（Claude Sonnet 4.6）：personalized failures 93.8% 是 clarification/partial preference failures；proactive failures 80.0% 是 intervention/passivity errors。

## 11 语言 / 多模态
多模态：observation 含 screenshot + text `ask_user_response`。双语：task tag `lang-en`/`lang-cn`。

## 12 难度分层 / 抗饱和
general/personalized/proactive 各分 easy/hard。抗饱和点：瓶颈在 preference acquisition + intervention calibration，**不在 GUI navigation**。

## 13 insight
现有 benchmark 没测"通过交互 elicit missing preferences"以及"决定何时 intervene/seek consent/remain silent"。现实指令"order me lunch"需同时解析 app/diet/budget/payment habit；proactive 更难在无指令时决定是否行动。

## 14 对比表反向分析
- **wins**：interactive preference elicitation（ask_user + free-form reply）；full proactive decision chain（act/ask/silent + post-rejection restraint）；**on-policy user utterances**。
- **没列（= MileTalk 入口）**：跨设备（single device，rooted Pixel 8 AVD）；长时跨 session 真实连续记忆（每 task snapshot reset + reset interaction history，更像可控 long-term signal 注入非真实多日 session）；程序性非 GUI 工具链。

## vs MileTalk
- **3 动静态**：frozen / 在线 / **on-policy**。
- **重要性**：KnowU-Bench 是继 CAR-bench 后**第二个 on-policy 竞品**——改写了"on-policy 只有 CAR-bench"的判断。但它单设备 GUI、每 task reset（非真实跨 session 连续），MileTalk 的"跨 session 连续 + 跨设备 + on-policy"组合仍独占。
- **C6 proactive 强对标**：KnowU-Bench 把 proactive 拆成 Act/Silent/Stop(after rejection) + consent negotiation——这是 MileTalk C6 主动服务最直接的对标，MileTalk 设计 C6 指标时应参考其 policy-aware 拆分。
