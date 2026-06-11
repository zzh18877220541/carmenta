# STATE-Bench
> 一句话总结：Microsoft 企业多步工作流 benchmark（travel/customer support/shopping，450 tasks），stateful DB + domain tools + simulated user，user-sim 每轮据被测 agent 输出生成下一句（真对话 on-policy，代码级实锤）；但**主体是 workflow/tool-use/state-tracking 评测，记忆只在 Agent Learning Track 以「可复用 procedural learnings 检索钩子」形式出现，非长期个性化记忆本体**。
> 代码：https://github.com/microsoft/STATE-Bench (commit `0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892`，MIT) ｜ 博客：https://opensource.microsoft.com/blog/2026/05/19/introducing-state-bench-a-benchmark-for-ai-agent-memory/

> **两句结论**：① on-policy 坐实（强证据）：`UserSimulator.respond(conversation)` 把含 assistant text + tool_calls 摘要的完整对话历史喂给 simulator LLM 生成 user 下一句。② 是否算记忆评测：**记忆度弱**——Main Track 是企业 workflow + state tracking + procedural compliance；「记忆」主要是 Agent Learning Track 的可复用 procedural learnings 检索，非「跨会话长期个性化记忆」。**归类：on-policy user-sim + BYO memory(procedural) 旁证标杆，非长期个性化记忆专项。**

---

## 0) 定位
- 企业多步工作流，3 域 450 tasks，每 task 自带 task-local sandbox DB + domain tools + simulated user。
- 证据（quoted, README）：https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/README.md#L18-L41
- 两赛道：Main Track（直接评 agent）+ Agent Learning Track（评「从历史轨迹提炼可复用改进」含 memory/skills/prompt opt）https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/docs/AGENT_LEARNING_TRACK.md#L1-L18

## 1) 领域
- Travel / Customer Support / Shopping Assistant；强调 procedural（流程）、stateful（写 DB）、UX（对话体验）。
- 证据（quoted, 博客）：https://opensource.microsoft.com/blog/2026/05/19/introducing-state-bench-a-benchmark-for-ai-agent-memory/

## 2) 工具/动作
- **有 action 闭环**：agent 请求 tool calls → harness 执行 domain tool handlers → 结果写回对话 → 环境状态可改 → before/after snapshot 计算 StateDiff。
- 证据（quoted, 代码）：tool 执行 https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/orchestrator.py#L67-L123 ；snapshot+StateDiff https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/orchestrator.py#L218-L283
- 工具区分 READ/WRITE（travel: 17 tools = 10 READ + 7 WRITE）https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/domains/travel/tools.py#L1-L4

## 3) 动静态（3A/3B/3C）
### 3C on-policy（坐实，强证据）
- 主循环每轮 `user_response = simulator.respond(conversation_full)` 并写回 https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/orchestrator.py#L235-L275
- `UserSimulator.respond(conversation)` 遍历 conversation 把每条 role/content/tool_calls 组装成 `CONVERSATION SO FAR` 喂 simulator LLM https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/simulator.py#L20-L59 ；assistant tool_calls 格式化成 `[Called tool(args...)]` 确保 user-sim 看到 agent 工具行为 #L31-L45
- **判定**：满足 3C（对话 on-policy）——user 下一句显式条件依赖 agent 当轮输出与工具行为。
### 3A/3B
- 3A：动态（每 run deep copy env 生成；对话随工具执行演化）https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/orchestrator.py#L161-L166 ；但官方 run **协议锁定** locked simulator+judge(GPT-5.4)+prompt hash 校验 https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/protocol.py#L82-L96
- 3B：在线（评测时生成对话轨迹）。
> Judge：在线 / on-policy。

## 4) 记忆类型
- Main Track **非长期个性化记忆**：user identity/attributes 是 task-local env_data 一部分（per-run deep copy），非随交互累积的长期 profile。
  - 证据（quoted, 代码）：travel simulator 从 `env_data.users` 取 user 注入 Identity https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/domains/travel/simulator.py#L34-L88
- Agent Learning Track 的「记忆」= 可复用 procedural learnings 检索钩子 `retrieve_learnings(query, top_k)`（“procedural learnings from past user interactions”），强制 top_k=配置值。
  - 证据（quoted, 代码）：https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/agents/state_bench.py#L17-L41

## 5) 评分 + GT
- Task completion = `state_requirements`（deterministic state diff 校验）+ `task_requirements`（LLM judge）。
  https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/scoring.py#L1-L39
- UX Score：LLM judge 对全对话 5 维（user_control/friction/...）打分取均值。
  https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/schemas.py#L303-L336

## 6) 数据
- LLM 合成（README Disclosures 声明合成数据局限）https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/README.md#L70-L72
- Agent Learning Track train trajectories：`datasets/train_task_trajectories/<domain>/<task_id>.json`

## 7) 开源
- MIT License https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/README.md#L62-L65
- 协议锁定：simulator/judge/prompts hash 校验，run_batch/score 都 `validate_prompt_hashes()` 不匹配报错。

## 8) 时间尺度 + 防泄漏
- 官方协议 split=test（`gpt54.json` `"split":"test"`, `"split_version":"train_test"`）。
- 明确禁止用 held-out test task definitions/env 作 learnings oracle https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/docs/AGENT_LEARNING_TRACK.md#L33-L34
- **跨 session 长期用户演化：未找到**（per-run env 自包含）。

## 9) 被测对象 + baseline
- 默认 baseline `StateBenchAgent`(no memory)；自定义 agent via `BaseAgent`，memory retrieval tools 必须 read-only（“Memory tools must not mutate benchmark state.”）https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/docs/memory/custom-hook.md#L63-L64
- 关键数值：**未找到**（本次未抓主表）。

## 10) 失败归因
- StateDiff 作 judge evidence；task_requirements failure 结构化存储（kind/requirement/evidence）；deterministic 效率指标（turns/tool_calls/tool_errors/redundant_calls）。
  https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/orchestrator.py#L280-L304

## 11) 语言 / 多模态
- 多模态：**未找到**。多语言：**未找到**。

## 12) 难度分层
- `TaskDefinition.task_type` 字段存在但无统一难度标签体系；split 是 train/test 列表非难度分桶。task_id 命名(adversarial/challenge/strategy)是隐式分层（inferred）。

## 13) Insight
- 核心 insight：memory-agnostic benchmark 把记忆当可插拔组件，用任务完成/稳定性/效率/UX 四维量化「记忆是否 improve with experience」；TokenUsage 显式区分 `memory_retrieval_cost_usd` / `memory_ingestion_cost_usd`。
  https://github.com/microsoft/STATE-Bench/blob/0ffbd737f4ae62b16bb5e9dd42e5ecf09b923892/state_bench/schemas.py#L241-L273

## 14) 对比表反向分析（与 MileTalk 相关度：中等）
- **强相关（可进 related work「on-policy user-sim + memory 插拔评测方法学」分组）**：
  - 对话 on-policy user-sim 代码证据非常干净（simulator 每轮读含 assistant/tool_calls 全对话历史）——MileTalk 证明「user 输入依赖 agent 输出」可直接引为标杆。
  - memory 接口化 + 成本核算 + 读写隔离（memory tools read-only）= 评测工程范式参考。
- **弱相关（不宜当长期个性化记忆同类）**：
  - 缺跨 session 长期用户画像演化（per-run deep copy env，identity 来自 task env 非累积 profile）。
  - 记忆=procedural learnings retrieval，非偏好/历史事件/跨设备。
- **OMITTED**：跨 session 长期记忆（未找到）、跨设备（未找到）、多模态（未找到）。

## vs MileTalk（含 3A/3B/3C，MileTalk=frozen/在线/on-policy/跨设备/action）
| 维度 | STATE-Bench | MileTalk | 结论 |
|---|---|---|---|
| 3C 用户语言 on-policy | **是(强证据)** | on-policy | on-policy 机制旁证标杆 |
| 环境状态 | 强 stateful DB + tool-use | 车载亦 stateful 但核心在长期记忆 | STATE-Bench 偏 workflow/state tracking |
| 记忆定义 | procedural learnings retrieval | 长期个性化/偏好/历史/跨设备 | 记忆形态差异大 |
| 跨 session | 未见协议化跨 session 演化(未找到) | MileTalk 关键 | 不同类 |
| 跨设备 | 未找到 | **是** | MileTalk 独占 |
| 评测目标 | 任务成功/一致性/效率/UX | + 记忆正确性/稳定性/副作用 | 可借指标框架,需补记忆专属指标 |

**归档建议**：放 related work，分类标「Enterprise workflow benchmark with on-policy user simulator + BYO memory(procedural learnings)」，**不是长期个性化记忆 benchmark**。价值=坐实 on-policy user-sim 代码证据 + 「记忆是否改善 agent」outcome-based 评测范式对照。
