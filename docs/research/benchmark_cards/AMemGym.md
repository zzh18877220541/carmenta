# AMemGym
> 一句话总结：用“离线结构化蓝图 + LLM user simulator 交互生成对话”的记忆评测环境，核心卖点是用模拟用户做 **on-policy 交互式评测**并实证对比 off-policy 静态评测的 reuse bias（ICLR 2026；HKUST + 美团）。
> 论文：https://arxiv.org/abs/2603.01966v1 （HTML：https://arxiv.org/html/2603.01966v1） ｜ 代码：https://github.com/AGI-Eval-Official/amemgym （commit `ffcd18857a3e2b2c61f00730ebdec676e27d3e87`）

> **on/off-policy 核实结论（本卡最重要交付）**：AMemGym **不是纯粹「每个 token 都由真实 user policy 驱动」的无限制 on-policy**。准确说是 **「首句 off-policy 锚点 + 后续回合 on-policy」混合**：每个 session 首句 user query 是离线预生成的固定 state-bearing utterance；从第 2 轮开始，user simulator 的下一句会读取并条件化在「最新 assistant 回复」上生成。按本项目 3C 严格口径（user 下一句是否条件依赖 agent 输出），**整体应判为 on-policy**，但须保留两个 caveat（首句固定锚点 + user sim 被 schema-hiding prompt 约束）。

---

## 1) 领域
- 记忆 / 长程对话个性化 assistant benchmark/gym（**interactive environment**）。
- 论文明确把既有记忆 benchmark 归为“static, off-policy”，把 AMemGym 定位为“interactive / on-policy”。
  - Evidence (quoted, paper)：引言 “Current benchmarks typically rely on static, off-policy data… rather than on-policy interactions.” https://arxiv.org/html/2603.01966v1#S1

## 2) 工具/动作
- 被测 assistant 的“动作”主要是**语言回复**；内部可含 write/read/utilization 记忆机制（RAG、in-context、external index 等），benchmark 环境层面不强制工具调用。
- 环境侧提供：LLM 用户模拟器 + 结构化 state 演化轨迹 + 固定评测问题/选项。
  - Evidence (quoted, paper)：assistant 形式化为输入 observation(user input) 输出 action(response tokens) 并更新 internal memory：https://arxiv.org/html/2603.01966v1#S3

## 3) 动静态（3A/3B/3C，每条带判定理由 + 显式回答 judge 问题）
### 3A frozen/live：**混合（结构化 env_data 可冻结 + 交互对话默认 live 生成）**
- 蓝图/环境数据（profiles/schema/state evolution/queries/answers）可冻结成 `env_data` JSON（HF dataset + 本地生成脚本），属 frozen-able。
  - Evidence (code)：README “Prepare Environment Data… use the provided v1.base dataset… or create your own” https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/README.md#L60-L83
  - Evidence (code)：`amemgym.env.gen` + `configs/env/v1.base.json`（一次性采样，温度可控）https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/src/amemgym/env/gen.py#L21-L205
- 交互对话默认评测时由 user LLM 现生成（temp 0.2，非确定性）→ live；结果会缓存到 `interactions_path` 可回放。
  - Evidence (code)：on-policy 分支 `sample_session_given_query(...)` 生成 + `save_json(interactions_path, ...)` https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/src/amemgym/eval/overall.py#L96-L108

### 3B 离线/在线：**在线（online）**
- 被考察的对话历史 `τ` 通过 user simulator 与 target assistant 交互生成，assistant 回复进入历史并影响后续对话。
  - Evidence (paper)：3.2 “our user simulator interacts with the target assistant … outputs a dialogue history τ” https://arxiv.org/html/2603.01966v1#S3.SS2
  - Evidence (code)：每轮 `agent.act(current_user_input)` 并把回复 append 到 `session_messages` https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/src/amemgym/env/sample_interactions.py#L102-L118

### 3C on-policy/off-policy：**on-policy（带「首句固定」caveat）**
- **决定性证据（后续回合 on-policy）**：`_generate_user_followup()` 把含「latest assistant response」的 conversation history 拼进 prompt 再让 LLM 生成下一句 user input；主循环每轮先 `agent.act()` 再生成 followup。
  - Evidence (code)：https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/src/amemgym/env/sample_interactions.py#L21-L64 （recent context 含 assistant：#L34-L36）
  - Evidence (code 主循环)：https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/src/amemgym/env/sample_interactions.py#L102-L118
- **首句固定脚本（off-policy 锚点）**：`hist is None` 时 `current_user_input = query`，首句 = 离线给定 query。
  - Evidence (code)：https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/src/amemgym/env/sample_interactions.py#L87-L101
  - Evidence (paper)：3.2 “we use these fixed initial state-bearing utterances to begin each conversational session” https://arxiv.org/html/2603.01966v1#S3.SS2
- **内建 on/off-policy 对照开关**：`if off_policy:` 分支加载已有 interactions 回放喂给 agent，否则走 on-policy 采样——正是论文 4.2 reuse-bias 对照实验的装置。
  - Evidence (code)：https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/src/amemgym/eval/overall.py#L80-L108

> **Judge 问题**：是否离线？**否**（历史与 agent 交互生成）。是否 off-policy？**否（交互 rollout on-policy）**，但首句 query 离线固定（非「每句都 on-policy」极端形态）。

## 4) 记忆类型
- 评测目标覆盖多种记忆实现；AMemGym 自身提供可诊断的 memory 操作分解 **write / read / utilization**。
  - Evidence (paper)：Figure 3 + “Diagnostic Evaluation” https://arxiv.org/html/2603.01966v1#S3.SS3
- 注：每类记忆的细粒度论文案例当前抓取窗口未完整展开到实验段落（仅给方法学层 quoted）。

## 5) 评分 + Ground Truth
- overall：让 agent 从多选项选最合适答案，按 state 相似度/accuracy 计分；定义 normalized memory score（random baseline 与 upper bound 归一化）。
  - Evidence (paper)：https://arxiv.org/html/2603.01966v1#S3.SS3
- GT 来自结构化 state 演化 + 每个 question 的 answer choices（与 required states 对齐），生成时有 reflection/validation。
  - Evidence (code)：`gen.py` 生成 personalized answers + `check_personalized_answer` 失败 refine 重试 https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/src/amemgym/env/gen.py#L99-L136
  - Evidence (paper)：3.1 “reflection step verifies that the answer is unambiguous … accepted only if … can recover the variant” https://arxiv.org/html/2603.01966v1#S3.SS1

## 6) 数据（规模/合成方式/pipeline/质检）
- 规模（base）：20 user profiles × 10 questions = 200 questions；在 Np+1 个时间点测试（Np=10 periods），交互对话产生长历史（128K+ context 目标）。
  - Evidence (paper)：4.1 “Both variants use 20 randomly sampled user profiles with 10 evaluation questions each…” https://arxiv.org/html/2603.01966v1#S4.SS1
- 合成 pipeline：persona(Nemotron-Personas) → questions/schema → state evolution(periodic updates + events) → query generation(state exposure) → personalized answers + reflection →（评测时）user LLM role-play 交互生成对话。
  - Evidence (paper)：3.1 + 3.2 https://arxiv.org/html/2603.01966v1#S3.SS1 / https://arxiv.org/html/2603.01966v1#S3.SS2
  - Evidence (code)：`sample_env_data_given_profile` 串起全流程 https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/src/amemgym/env/gen.py#L21-L205
- 质检：meta-evaluation（state exposure、state integrity、GT judgment reliability）有人类标注对齐，报告 99%+ 一致性。
  - Evidence (paper)：3.4 Meta-Evaluation https://arxiv.org/html/2603.01966v1#S3.SS4

## 7) 开源（repo/stars/license/venue）
- repo：AGI-Eval-Official/amemgym（README https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/README.md#L1-L155）
- license：MIT（inferred：根目录含 LICENSE，未逐行引用）
- venue：**ICLR 2026**（arXiv abs “Comments: Accepted to ICLR 2026” https://arxiv.org/abs/2603.01966v1）
- stars：**未找到**可引用证据（检索见过 35，但非论文/repo 内可复现源，不编造）。

## 8) 时间尺度 + 防泄漏
- 时间尺度：按 period 推进（base: 10 periods × 3 months/period；init 1 轮、update 2 轮）。
  - Evidence (code)：`num_periods:10, num_months_per_period:3, num_rounds_init:1, num_rounds_update:2` https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/configs/env/v1.base.json#L1-L29
- 防泄漏：**未找到**明确 anti-contamination / train-test leak 机制（HTML 片段与代码均未检索到专门逻辑）。

## 9) 被测对象 + baseline（含关键数值）
- 被测：原生 LLM（无外部记忆）、RAG、agentic memory（AWI/AWE 等配置）。
  - Evidence (code)：README agent config 表 https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/README.md#L85-L93
- 关键数值（主表）：**未找到**（HTML 在 4.1 后截断，未抓到 4.3/4.4 数表；不编造）。

## 10) 失败归因
- 提供 write/read/utilization 三分解，对应 diagnostic failure rates。
  - Evidence (paper)：Diagnostic Evaluation https://arxiv.org/html/2603.01966v1#S3.SS3

## 11) 语言 / 多模态
- 语言：config `"lang":"en"`（base 英文）https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/configs/env/v1.base.json#L1-L4
- 多模态：**未找到**（纯文本对话设定）。

## 12) 难度分层 / 抗饱和
- base vs extra 两档（base 需 128K+ context，extra 需 512K+），可调 Np/Ns/Ni。
  - Evidence (paper)：4.1 “base (10,2,4)… extra (20,3,10)…” https://arxiv.org/html/2603.01966v1#S4.SS1

## 13) Insight（动机原话，尤其「为什么要 on-policy」）
- **off-policy 三大根本缺陷（可直接当 MileTalk 理论背书引用）**：引言列出 off-policy 评测不反映 assistant 交互选择后果、导致优化偏差、人工构造成本高且不 scale。
  - Evidence (quoted, paper)：https://arxiv.org/html/2603.01966v1#S1
- **4.2 reuse bias 实证（已补抓，核心背书弹药）**：
  - off-policy 在 AMemGym 里的定义（quoted, TeX `sections/04evaluation.tex` L48-49）：“off-policy evaluation uses on-policy interaction traces **from gpt-4.1** for memory updates and **omits the interaction process**.”——即复用别人(gpt-4.1)的轨迹 + 省略交互。
  - 小节结论句（quoted, L47）：“**Off-policy evaluation introduces reuse bias, undermining memory optimization and configuration selection, particularly for agents.**”
  - 偏差机制（quoted, L50-52）：“agents' memory operations are tightly coupled with their own unique interaction patterns and conversational choices, making off-policy traces a **sub-optimal proxy** for their actual behavior.”
  - **关键数值（quoted, `tables/on-vs-off.tex`，Table on-vs-off，含 ΔRank 排名翻转）**：
    - Memory Agents：AWE-(2,4,30) on .291 / off .253 (Δ.038) **▼3**；AWE-(4,4,30) on .262 / off .229 (Δ.033) **▼3**；RAG-(2,4,30) on .227 / off .241 (Δ.014) **▲2**；AWI on .172 / off .199 (Δ.027) **▲1**——**off-policy 下 memory 系统排名发生实质翻转**。
    - LLMs：偏差较弱（多数 ΔRank “—”），但有例外 gemini-2.5-flash-lite on .269 / off .204 (Δ.065) **▼2**（quoted L52 “but with exceptions”）。
  - 立场句（quoted, L52）：“**These findings underscore the necessity of on-policy evaluation to accurately capture memory dynamics in long-horizon interactions. We use on-policy results throughout the remainder of this paper.**”
  - 注：4.2 未报告 Spearman/Kendall 等排名一致性相关系数（**未找到**），只给 per-system 分数 + ΔRank + 定性 “substantial differences in rankings”。
  - 代码侧对照机制（quoted）：`--off_policy_dir` 加载固定 interactions 回放（off-policy），否则走 user-sim on-policy 采样：https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/src/amemgym/eval/overall.py#L189-L236
  - 仓库内未见 Table on-vs-off 的原始结果 CSV/绘图数据（**未找到**；只有 `eval-output/.placeholder`）。

## 14) 对比表反向分析（AMemGym 赢在哪 + 对 MileTalk 的 OMITTED/借鉴点）
### AMemGym 赢在哪
1) **把「用户语言输入的 policy」引入评测闭环**：后续 user utterance 条件化 agent response（3C on-policy）。
2) **结构化 state blueprint + 自由对话 role-play**：既控 GT 又保留对话自然性与可扩展生成。
3) **可诊断**：write/read/utilization 定位 memory 失败环节。

### 对 MileTalk 的借鉴 / OMITTED
- **可借鉴**：「首句固定 state-bearing utterance 作锚点 + 后续 on-policy role-play」的混合设计（可控性 + on-policy realism 平衡）；「内建 off-policy 回放接口做对照」是很好的论证结构。
- **OMITTED**：无车载多模态/传感器/屏幕状态输入；无明确 anti-contamination；user sim 被 prompt 约束「DO NOT reveal schema values」，其 on-policy 更偏「澄清/追问/延展」而非「根据 agent 行为改变关键 state disclosure 策略」的复杂博弈。
  - Evidence (code)：followup prompt “Full Schema (DO NOT reveal values…)” + “If assistant asked for clarification…” https://github.com/AGI-Eval-Official/amemgym/blob/ffcd18857a3e2b2c61f00730ebdec676e27d3e87/src/amemgym/env/sample_interactions.py#L24-L60

## vs MileTalk（含 3A/3B/3C 对照；MileTalk 自标 frozen/在线/on-policy）

| 维度 | AMemGym | MileTalk | 关键差异点 |
|---|---|---|---|
| 3A frozen/live | **混合**：env_data 可冻结；交互对话默认 live(temp 0.2)，也可缓存回放 | frozen | AMemGym 对话轨迹更 live；支持固化 interactions 做回放对照 |
| 3B 离线/在线 | **在线** | 在线 | 一致 |
| 3C on/off-policy | **on-policy（首句固定锚点）** | on-policy | AMemGym on-policy 有「首句固定 + schema-hiding」工程化折中 |

### on-policy 理论背书强度评估：**强**
- 支撑（quoted）：引言对 static off-policy 三大根本问题的论证 + 4.2 reuse-bias 实证（off-policy 复用 gpt-4.1 轨迹导致 memory 系统排名翻转 ▼3/▲2，结论句 “underscore the necessity of on-policy evaluation … We use on-policy results throughout”）可直接作 related work 背书。https://arxiv.org/html/2603.01966v1#S1 + 4.2（见第13节）
- Caveat：① 首句 fixed initial state-bearing utterances（非「第 1 token 起完全 on-policy」）；② user sim followup 受 schema-hiding prompt 强约束，on-policy 偏「响应澄清/延展」；③ 4.2 未报告排名一致性相关系数（仅 ΔRank + 定性），引用时用「排名实质翻转」而非「相关系数」表述。
