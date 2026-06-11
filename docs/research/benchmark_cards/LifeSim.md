# LifeSim / LifeSim-Eval
> 一句话总结：中文为主的个性化助手长程交互评测，用 user model + assistant model 双 LLM 做多轮交互仿真，user 下一句直接以上一轮 assistant_response 为输入生成——真 on-policy（代码级实锤；论文 anchor 待补页码）。
> 论文：arXiv:2603.12152 https://arxiv.org/pdf/2603.12152 ｜ 代码：https://github.com/dfy37/lifesim (commit `8880227ee3ed37036eae8607775ebb3eba5165ac`)

> **on-policy 坐实结论：真 on-policy（证据强度：代码级实锤；论文 quoted 但 anchor/页码待补）**。`ConversationSimulator` 仿真循环里 `result = self.user_agent.respond(assistant_response, **user_config)`——user 下一句由 user_agent 在看到上一轮 assistant_response 条件下生成，硬连线无固定脚本回放空间，满足 3C。

---

## 1) 领域
- 个性化助手长程/多场景交互（long-horizon / multi-scenario long-term interactions），中文为主。

## 2) 工具/动作
- 对话交互为主；event 序列驱动（`run_simulation(n_events=...)`）。是否含 device action 闭环待全文核实。

## 3) 动静态（3A/3B/3C）
### 3C on-policy（坐实，代码级实锤）
- 代码（quoted）：`ConversationSimulator` 循环 `result = self.user_agent.respond(assistant_response, **user_config)` → `pre_intent, assistant_response = self.assistant_agent.respond(input=user_response, event=event, ...)` https://github.com/dfy37/lifesim/blob/8880227ee3ed37036eae8607775ebb3eba5165ac/src/simulation/conversation_simulator.py#L146-L173
- README（quoted）：明确 user model（simulates the user）+ assistant model（system under eval）双后端 https://github.com/dfy37/lifesim/blob/8880227ee3ed37036eae8607775ebb3eba5165ac/README.md#L61-L62
- 论文（quoted，anchor 待补）：“Whenever an assistant response r contains an informational value …” 等描述每个 user turn 以 assistant response 为输入（ar5iv HTML 转换失败，暂指 PDF https://arxiv.org/pdf/2603.12152，页码待核实）
### 3A/3B
- 3B 在线（评测时双 LLM 交替生成轨迹）；3A 倾向 live。
> Judge：在线 / on-policy。

## 4) 记忆类型
- 长程多场景用户交互历史（事件序列）构成记忆；细分待全文核实。

## 5) 评分 + GT
- multi-turn interactive 评测；具体指标待全文核实。

## 6) 数据
- 事件/场景序列驱动仿真（`run_simulation(n_events=...)`）https://github.com/dfy37/lifesim/blob/8880227ee3ed37036eae8607775ebb3eba5165ac/src/simulation/conversation_simulator.py#L94-L109 ；规模/pipeline 待全文核实。

## 7) 开源
- 代码：https://github.com/dfy37/lifesim ｜ stars/license/venue 未核实。

## 8) 时间尺度 + 跨 session + 防泄漏
- 跨 session：**部分/取决于口径**——最强表述是 long-horizon/multi-scenario，按 event/scenario 连续跑，不一定等价于显式 multi-session 日志切分（入库卡片建议标「跨多场景长程交互（事件序列），不等价于显式 multi-session 切分」）。
- 跨设备：**未找到**。
- 防泄漏：待全文核实。

## 9) 被测对象 + baseline
- assistant model = system under eval；待全文核实关键数值。

## 10) 失败归因
- 待全文核实。

## 11) 语言 / 多模态
- 语言：**中文为主**。
- 多模态：未找到。

## 12) 难度分层
- 长程 + 多场景（多 event）构成难度；细节待全文核实。

## 13) Insight
- 中文长程个性化交互仿真评测；双 LLM（user/assistant）on-policy 交互范式。

## 14) 对比表反向分析（对 MileTalk 的意义）
- 中文 on-policy 个性化评测，与 MileTalk 同语言圈，可作对照。
- **OMITTED**：跨设备（未找到）；车载（通用个性化非车载）；显式 multi-session（弱，更偏 event 序列）。

## vs MileTalk（含 3A/3B/3C，MileTalk=frozen/在线/on-policy/跨设备/action）
| 维度 | LifeSim | MileTalk | 结论 |
|---|---|---|---|
| 3A | 倾向 live | frozen | MileTalk 更可复现 |
| 3B 在线 | 是 | 是 | 对齐 |
| 3C on-policy | **是(代码实锤)** | on-policy | 对齐;中文圈对照 |
| 跨 session | 部分(event序列) | 是(显式 session) | MileTalk 更明确跨 session |
| 跨设备 | 未找到 | **是** | MileTalk 独占 |
| 语言 | 中文 | 中文 | 同圈 |

> 证据强度说明：3C on-policy 由代码硬连线坐实（`user_agent.respond(assistant_response)`）；论文 quoted 因 ar5iv HTML 损坏暂缺可 anchor 引用，标「论文页码/锚点待补」。其余维度（data 规模/pipeline/指标/baseline/是否 action/是否显式 multi-session）待全文核实，未臆断。
