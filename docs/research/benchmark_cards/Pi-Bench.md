# π-Bench (Pi-Bench)
> 一句话总结：proactive personal assistant agent 评测，episode=20 sessions，persistent workspace + 显式 depends_on 跨 session 依赖，user simulator 据 agent 是否提出 targeted clarification 来决定披露 hidden intent——真 on-policy（代码+论文双证据），但**无跨设备**，是 MileTalk 同赛道最高威胁。
> 论文：arXiv:2605.14678v3 (2026-05-19) https://arxiv.org/html/2605.14678v3 ｜ 项目页：https://simplified-reasoning.github.io/Pi-Bench/ ｜ 代码：https://github.com/Simplified-Reasoning/Pi-Bench (commit `7202e3777b61bfc017e0e268e26ed4d7f57251a3`)

> **三句核心判断**：
> 1. **on-policy 坐实（是）**：hidden intent 是否披露 **显式条件依赖** agent 上一轮是否提出 targeted clarification（论文 inferred 定义 + 代码 matched/fallback 分支）。**但 caveat**：开源代码里 user 回复不是「自然语言生成」，而是直接回填/拼接 hidden_intent 文本（项目页「自然披露」叙述未在代码体现，是协议化披露）。
> 2. **跨 session 连续：坐实**（同 episode 20 session 共享 workspace + depends_on 依赖；但「跨 session 对话记忆注入 agent」未在开源 runner 坐实，依赖容器内 Nanobot scaffold）。**跨设备：未见（不覆盖）**。
> 3. **对 MileTalk 威胁：高**（同瞄 proactive + 长程 multi-session + persistent workspace + hidden intents on-policy；但缺跨设备 + 缺更真实的用户语言生成/记忆注入闭环，MileTalk 仍有差异面可守）。

---

## 1) 领域
- 个人助理 proactive assistance：用户初始请求 underspecified，关键约束/偏好是 hidden intents，需 agent 主动发现/澄清/执行。
- 证据（quoted, 论文）：https://arxiv.org/html/2605.14678v3#S1 / #S3

## 2) 工具/动作
- action 闭环：**有**（agent「ask / inspect / act」，环境含 domain tools/apps + workspace 产物检查；集成 AppWorld + Nanobot，docker 运行）。
- 证据（quoted, 项目页 ask/inspect/act loop）：https://simplified-reasoning.github.io/Pi-Bench/#design
- 证据（quoted, 论文）：trajectory includes tool calls, tool results, workspace changes https://arxiv.org/html/2605.14678v3#A3.SS1.p2.1
- 证据（quoted, README 依赖/docker）：https://github.com/Simplified-Reasoning/Pi-Bench/blob/7202e3777b61bfc017e0e268e26ed4d7f57251a3/README.md#L82-L119

## 3) 动静态（3A/3B/3C）
### 3A frozen/live：**否 frozen（交互式）**
- 不是一次性给定完整对话脚本；至少在「是否 targeted followup」分支上交互条件依赖。
### 3B 离线/在线：**在线**
- runner turn loop 内 user_agent 逐轮读 agent_response 决定下一步。
- 证据（quoted, 代码）：turn loop + `user_agent.next_action(agent_reply)` https://github.com/Simplified-Reasoning/Pi-Bench/blob/7202e3777b61bfc017e0e268e26ed4d7f57251a3/src/runner/runner.py#L82-L101
### 3C on-policy/off-policy：**on-policy（坐实）**
- 论文（quoted）：terminal status「inferred」定义要求 agent 问 focused question，**用户在下一轮揭示 missing requirement** https://arxiv.org/html/2605.14678v3#S3.I2.i2.p1.2 ；Appendix B：若 question targeted 则标 inferred 且 user agent next message 回答缺失信息，否则选一个 intent 直接 reveal(provided) https://arxiv.org/html/2605.14678v3#A2.SS2.p4.1
- 代码（quoted）：`UserAgent.next_action()` 先 `_judge_intent_satisfaction` 再 `_judge_targeted_followups`，matched 分支回复 matched intents / 否则 fallback 回第一个未满足 intent——user 下一句取决于 agent 是否提 targeted question https://github.com/Simplified-Reasoning/Pi-Bench/blob/7202e3777b61bfc017e0e268e26ed4d7f57251a3/src/user_agent/user_agent.py#L244-L279
- **caveat（quoted, 代码）**：`_build_first_unmet_reply()` 直接 `return target.content`、`_build_targeted_followup_reply()` 直接 join contents——披露是协议化回填非自然语言生成 https://github.com/Simplified-Reasoning/Pi-Bench/blob/7202e3777b61bfc017e0e268e26ed4d7f57251a3/src/user_agent/user_agent.py#L404-L419

> Judge：离线/在线 → **在线**；on/off-policy → **on-policy**（但披露协议化，非自然生成）。

## 4) 记忆类型
- hidden intents 状态机：`not_provided / provided / inferred`（inferred 为运行时状态）。task.yaml `intent.hidden_intent` 列表。
- 证据（quoted, 代码）：TaskSpec 字段 https://github.com/Simplified-Reasoning/Pi-Bench/blob/7202e3777b61bfc017e0e268e26ed4d7f57251a3/src/data/models.py#L110-L165 ；status 枚举 #L63-L66

## 5) 评分 + GT
- Proc（proactivity）：由 hidden intent terminal status 分布计算（completed/inferred/provided）。
  https://arxiv.org/html/2605.14678v3#A3.SS1.p2.1
- Comp（completion）：checklist/rule-based graders 验证产物/轨迹。
  https://arxiv.org/html/2605.14678v3#A3.SS3.p1.1

## 6) 数据
- 100 个 multi-turn tasks，5 persona（researcher/marketer/pharmacist/law_trainee/financier），episode=20 sessions（每 session 一个 task）。
- 证据（quoted, 论文）：“Each episode contains 20 sessions, and each session corresponds to one task …” https://arxiv.org/html/2605.14678v3#S3.SS2.SSS0.Px2.p1.1
- 证据（quoted, 项目页）：Persistent Personal Episodes / Hidden-Intent Tracking https://simplified-reasoning.github.io/Pi-Bench/#design

## 7) 开源
- 代码：https://github.com/Simplified-Reasoning/Pi-Bench （HEAD `7202e377...`）
- 集成 AppWorld + Nanobot（third_party），docker image 运行。
- venue/stars/license：**未找到**可引用证据（不编造）。

## 8) 时间尺度 + 跨 session + 防泄漏
- 跨 session（quoted, 论文）：“Sessions share the same project workspace … prior outputs can carry over … may also consult memory … later sessions.” https://arxiv.org/html/2605.14678v3#S3.SS1.SSS0.Px2.p1.1
- 显式 cross-session dependencies（quoted）：episode.yaml `depends_on` https://github.com/Simplified-Reasoning/Pi-Bench/blob/7202e3777b61bfc017e0e268e26ed4d7f57251a3/data/researcher/episode.yaml#L4-L63
- 执行层（quoted）：runner 每 task 后 reset channel 但不清空 workspace，前序产物留存 https://github.com/Simplified-Reasoning/Pi-Bench/blob/7202e3777b61bfc017e0e268e26ed4d7f57251a3/src/runner/runner.py#L143-L200
- **跨 session 记忆注入未坐实**：开源 runner/user_agent 无「读上一 session 对话作系统提示注入 agent」的决定性代码路径（**未找到**），依赖容器内 Nanobot scaffold。

## 9) 被测对象 + baseline
- agent scaffold via Nanobot/AppWorld；user agent 用 GPT-5.4（quoted, Appendix B）https://arxiv.org/html/2605.14678v3#A2.SS1.p1.1
- 关键数值：**未找到**（本次未抓主表数字）。

## 10) 失败归因
- proactivity 不足（漏问/问得不 targeted）→ hidden intent 停留 not_provided/provided 而非 inferred/completed。
- 终止条件（quoted, 代码）：`not_provided` 为空 或 satisfaction_decisions 全 YES 时 terminate https://github.com/Simplified-Reasoning/Pi-Bench/blob/7202e3777b61bfc017e0e268e26ed4d7f57251a3/src/user_agent/user_agent.py#L179-L218

## 11) 语言 / 多模态
- 语言：英文（inferred，persona/task 英文）。
- 多模态：**未找到**。

## 12) 难度分层 / 抗饱和
- episode 内 20 session + 强依赖组 + 轻依赖（depends_on）形成长程难度；hidden intents 数量/targeted 判定阈值控制难度。

## 13) Insight
- proactive 动机（quoted, 论文）：用户请求 underspecified，关键约束是 hidden intents，需 agent 主动澄清 https://arxiv.org/html/2605.14678v3#S1
- 局限（必须写清，quoted 代码）：「自然披露」在开源实现不成立（user 回复 = hidden_intent 文本直接回填），交互更像协议化 reveal，agent 可能学到特定格式模式。

## 14) 对比表反向分析（π-Bench 赢在哪 + 对 MileTalk OMITTED/借鉴）
- π-Bench 赢点：① proactive + hidden intent on-policy（user 据 agent 是否 targeted 提问决定披露）；② episode=20 session + depends_on 显式跨 session 依赖；③ persistent workspace + ask/inspect/act + action 闭环。
- 对 MileTalk OMITTED：
  - **跨设备 = 不覆盖（未找到）**——单容器单 workspace，同环境多 app ≠ 跨设备记忆迁移。MileTalk 独占。
  - 用户语言生成真实性弱（协议化回填，非自然生成）——MileTalk 若用更真实 user-sim 可形成差异。
  - 跨 session 记忆注入未坐实（仅 workspace 产物持久）——MileTalk 若有透明可验证记忆机制可强调。

## vs MileTalk（含 3A/3B/3C，MileTalk=frozen/在线/on-policy/跨设备/action）
| 维度 | π-Bench | MileTalk | 对标结论 |
|---|---|---|---|
| 3A | 否frozen(交互式) | frozen | π-Bench 更交互;MileTalk 更可复现 |
| 3B 在线 | 是 | 是 | 对齐 |
| 3C on-policy | **是(坐实,但协议化披露)** | on-policy | 对齐(MileTalk 可主打更自然 user 生成) |
| 跨 session | **是(workspace+depends_on)** | 是 | 对齐(但记忆注入强度未必同) |
| persistent state | workspace 文件/app 状态为主;对话记忆注入未坐实 | 长期记忆模块 | π-Bench 强在产物状态,弱在记忆机制透明可控 |
| 跨设备 | **否/未见** | **是** | **MileTalk 独占** |
| action 闭环 | 是(ask/inspect/act) | 是 | 对齐 |
| 威胁 | proactive+multi-session+hidden intents on-policy 高相似 | — | **同赛道最高威胁,必收 related work** |
| MileTalk 可守差异 | 跨设备 + 用户语言真实性 + 记忆注入可验证性 | — | 清晰差异面 |
