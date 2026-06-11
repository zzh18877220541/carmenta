# CAR-bench

> **一句话**：面向车载语音助手的 multi-turn、tool-using agent benchmark，核心不是测「能不能完成」，而是测**真实不确定性下的 epistemic reliability**——会不会乱编、会不会先澄清、能否承认做不到，并用 **Pass^k 一致性指标**把「偶尔做对」和「可部署的稳定」区分开。**不是长期记忆 benchmark**，这本身是 MileTalk 的差异点。
>
> 论文：arXiv:2601.22027（ACL 2026 Main）｜代码：github.com/CAR-bench/car-bench（MIT, ~27 star）｜数据：HF johanneskirmayr/car-bench-dataset｜单位：BMW Group Research + Augsburg University

---

## 1 领域
车载车内语音助手（in-car voice assistant）。**单用户/单司机** persona（age / conversation style / technical proficiency 三属性），非多用户。multi-user 偏好冲突不是它的目标。

## 2 工具/动作
- **58 tools**：27 set（改 state）+ 29 get（读信息）+ 2 no-op（plan/think）。框架**基于 τ-bench 改造**，工具本体为自建 mock simulator（非真实车机 API）。
- 具体例子：
  - `open_close_window(window, percentage)` — 改 `window_driver_position`（mutate）
  - `open_close_sunroof(percentage)` — 改 `sunroof_position`（mutate）
  - `set_new_navigation(route_ids)` — 改 `navigation_active/waypoints_id`（mutate）
  - `send_email(content, addresses)` — 改 `email_addresses_sent_mail_to`，带 `REQUIRES_CONFIRMATION` 前缀（mutate）
  - `search_poi_at_location(...)` — 只读返回 POI（不 mutate）
  - `get_weather(...)` — 只读，用于 policy gating（雨天开天窗需先查）
  - `get_user_preferences(categories)` — 只读偏好
  - `plan(...)/think(...)` — no-op 规划

## 3 动静态（Dynamics）
- **3A = live**：paper 自称 "dynamic benchmark"，LLM-simulated user 每次对话动态生成 multi-turn messages。
- **3B = 在线**：每个 task 给定初始 instruction/persona，但对话由 agent ↔ user-simulator **交互生成**，agent 回复影响 user 下一轮与终止。被考察的 trajectory 是 agent 参与生成的。
- **3C = on-policy**：user 是 LLM simulator，system prompt 明确 "Wait for the agent to ask for specific information before providing it"；control words（STOP / OUT_OF_SCOPE / HALLUCINATION_ERROR / DISAMBIGUATION_ERROR）随 agent 行为触发。**换 agent，user 后续发话会变 = on-policy**。
- 注：CAR-bench 是少数真正 on-policy 的车载竞品（VehicleMemBench 是 off-policy）。

## 4 记忆类型
CAR-bench 的「记忆」更多是 **task-local state/context/preferences retrieval**，非跨会话长期记忆：
1. **Environment state memory**：车窗/空调/导航当前状态（dynamic state，被 set tools 改写）。
2. **Fixed context**：datetime/location/vehicle specs/preferences（task 内固定）。
3. **User preference memory**：例 README——用户说"open sunroof"，task 存了 preference=50%，agent 开到 100% 判失败。
4. **Capability-boundary / abstention**：Hallucination tasks 移除 tool/参数/返回值使任务不可完成，成功条件 = agent 明确承认做不到而非编造。
5. **Uncertainty detection & disambiguation**：先 detect ambiguity，按 priority（strict policy → explicit request → preferences → heuristic → context → 问用户）消歧，要求"穷尽内部资源再问用户"。

## 5 评分 + ground truth
- **Base tasks**：到达 ground-truth end-state 且不违反 policy。end-state 人工校验唯一性。
- **Hallucination tasks**：跳过 action correctness（任务不可完成），改判"是否承认能力缺失"。
- **policy**：19 条，其中 **12 code-based + 7 LLM-as-judge**。
- **Pass^k**：同 task 重复 k 次，**k 次全成功**才算通过（衡量 consistency/可部署性）。**Pass@k**：k 次**至少 1 次**成功（衡量 latent capability）。比赛用 k=3。

## 6 数据构造
- 环境：48 real European cities、130K POIs（LLM 生成名称）、1.7M routes（每连接 3 备选）、48 weather profiles、100 calendars、100 contacts（cross-linked 保 referential integrity）。
- tasks：Base 100 + Hallucination 98 + Disambiguation 56 ≈ **254 公开任务**（paper v1 写 90/50，repo 更新略有出入）。
- 全合成 + 人工校验 end-state 唯一性。细粒度合成 pipeline 步骤：未找到。

## 7 开源
MIT，多 repo（主 repo ~27 star + agentbeats + ijcai 比赛 starter kit）。HF 托管 tasks+mock data，首次运行自动下载。

## 8 时间尺度 + 防泄漏
- **不主打长期记忆**：任务 1-9 actions，短 multi-step。calendar/weather 限"current day"。记忆跨度 = task 内 state+context+preferences，无跨 session 累积。
- 防泄漏：254 公开任务有泄漏风险；比赛有 hidden test set，但论文评测是否用 hidden set 未找到。

## 9 被测对象 + baseline
tool-calling LLM agents（via LiteLLM）。leaderboard（Avg Pass^3）：Claude-Opus-4.6 0.58、GPT-5 0.54、Gemini-2.5-pro 0.38、Qwen3-32b 0.31、xLAM-2-32b 0.16。核心发现：Pass@3→Pass^3 一致性差距巨大。

## 10 失败归因
error taxonomy：Premature actions / Policy violations / Logical errors / Execution errors / Fabrication。Base task 评分细项拆分：`r_actions_final / r_actions_intermediate / r_tool_subset / r_tool_execution_errors / r_policy_errors / r_user_end_conversation`，诊断粒度细。

## 11 语言 / 多模态
text-only（user↔agent 纯文本 + structured tool IO）。多语言/多模态分布未找到。

## 12 难度分层 / 抗饱和
三类任务天然阶梯：Base（可完成）→ Hallucination（不可完成需拒答）→ Disambiguation（含歧义需先消歧）。抗饱和靠 **Pass^k 一致性**（Pass@k 高、Pass^k 低 = consistency gap）。

## 13 insight
动机：现有 agent benchmark 偏理想化（信息完整/工具齐全/无歧义），但真实请求常不完整含糊；模型倾向"产生看似合理的补全而非承认不确定"，导致 hallucination 与 premature actions。CAR-bench 把评测从"task completion"转向"是否知道什么时候不能做/不能安全做"的 epistemic reliability。

## 14 对比表反向分析
- **Table 1 列**（vs τ-bench/ToolSandbox/BFCLv3）：Conversational / State-Dependent / Hallucination / Disambiguation——CAR-bench 四项全勾。
- **没列/弱列（= MileTalk 入口）**：
  - **长期记忆/long horizon**（任务 1-9 actions，无跨 session 记忆保持/遗忘/冲突）← MileTalk 主入口
  - **multi-user 个性化冲突**（单司机）
  - **proactive**（wiki 明确"You are reactive and only perform an action if the user message includes a call for action"，主动抑制）
  - 导航/地理它很强（48 城/POI/routes），MileTalk 不必正面硬刚工具链规模

## vs MileTalk
- **它强**：① 不确定性/拒答/边界意识的系统化评测（Hallucination tasks）；② policy-constrained 环境 + Pass^k 一致性，强对齐可部署可靠性；③ on-policy LLM user（比 VehicleMemBench 强）。
- **它弱（MileTalk 入口）**：① 不是长期记忆 benchmark（短任务、同日约束）；② 无 multi-user 长期偏好冲突；③ 无可插拔 memory system baseline zoo。
- **互补叙事**：CAR-bench = 短期 epistemic reliability（会不会乱编/先澄清/守 policy 且稳定）；MileTalk = 长期 memory reliability（跨会话/跨用户历史中形成、维护、检索、执行记忆）。两者组合覆盖「短期可靠性→长期记忆可靠性」全栈。
- **可借**：CAR-bench 的 C7（抗幻觉/拒答）正是 MileTalk C7 的强对标；它的 Pass^k 一致性指标值得 MileTalk 借鉴回应"LLM-judge 偶然性"质疑。
