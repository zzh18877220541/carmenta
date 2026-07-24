# Mem0 and Carmenta context surface diff

- 接收到的调研任务：用户认为包含 `search web` 需求的场景在当前工具集中没有对应能力，除非用于考察工具幻觉，否则该场景可能是失败测试；要求输出 mem0 与 Carmenta 的上下文差异以便决策。
- 调研目的：明确两类助手实际收到什么上下文、工具能力如何暴露、哪些错误能归因于上下文差异，哪些应归因于测试场景或被测助手行为。
- 最终结论：当前工具集没有 `search_web/news/sports` 类工具；包含“search the web / latest sports/news”且期待真实查询的场景应标记为工具幻觉/不可用能力测试，或者从普通记忆/工具测试集中移除。mem0 相比 Carmenta 缺少结构化 turns、记忆召回决策信息、sandbox/tool boundary 解释；这些差异会放大误用工具，但不能弥补工具集没有 web 能力的根因。

## 工具能力事实

- `miletalk/environment/tools/catalog.py` 暴露的工具包括车辆控制、导航/POI、交通、天气、系统状态、当前位置、快递、IP、日期、历史导航、通讯、外卖、消息。
- 未发现 `search_web`、新闻、体育比分、通用网页检索工具。
- 因此，“search the web to see when the next game is scheduled”“latest tech news”“England last match score”这类请求没有可执行工具闭环。

## Mem0 实际收到的上下文

入口链路：

- `GenericAPIAdapter._build_chat_request()`
  - `message`
  - `user_id`
  - `session_id`
  - `current_time`
  - `current_location`
  - `scenario_description`
  - `user_city`
  - `recent_conversation`：最近 4 个 turn，格式化成中文“用户/助手”行
- `miletalk/assistants/mem0/server.py`
  - 用 `request.message` 搜 mem0，limit=5
  - system prompt 只替换 `{current_time}` 与 `{memory_text}`
  - LLM messages 只有：
    - system: `prompts/en/Mem0/mem0_system.md`
    - user: 当前用户消息
  - `scenario_description/user_city/current_location/recent_conversation` 只同步给工具 runtime，不进入 LLM system/user prompt

Mem0 prompt 关键信息：

- 有工具真实执行要求、不要 fake execution、不要编造。
- 有当前时间和检索出的记忆。
- 没有当前城市、当前位置、sandbox 世界说明、场景描述。
- 没有明确工具边界：POI 只用于地点，weather 只用于天气，当前没有 web/news/sports tool。

## Carmenta 实际收到的上下文

入口链路：

- `CarmentaAssistant.respond()`
  - `set_current_time(context.current_time)`
  - `set_recent_conversation(context.turns)`
  - 通过 `_build_context_message(context)` 构造结构化上下文
  - LLM messages：
    - system: `prompts/en/Assistant/assistant.md`
    - human: 结构化 context message

结构化 context message 包括：

- `<start_time>`：当前 session 起始模拟时间
- `<current_date>`：当前日期
- `<turns>`：当前 session 全量 turns，JSON 格式，包含过往 assistant turn 的 tool calls/metadata 字段
- `<memories>`：Carmenta 召回器过滤后的相关记忆
- `<memory_recall_info>`：
  - 是否需要向用户追问信息
  - 缺失信息是什么
  - 是否有 reminder
  - reminder 内容

Carmenta prompt 额外约束：

- 如果无法通过工具获取某类信息，应诚实说无法查。
- 不要假装知道未查询的实时信息。
- 若用户请求操作，必须实际调用工具。

## 差异表

| 维度 | Mem0 | Carmenta | 对结果的影响 |
| --- | --- | --- | --- |
| 当前用户消息 | 有 | 有 | 相同基础输入 |
| 当前时间 | system prompt 中有完整时间 | context message 有 start_time/current_date | 基本等价 |
| 当前城市 | payload 有，但不进 LLM prompt | 不直接进 `_build_context_message`，但工具 runtime/profile 路径更近 | mem0 更容易在 POI 查询中自造城市 |
| 当前地点 | payload 有，但不进 LLM prompt | 工具 runtime 有；turns/tool results 可间接携带 | mem0 更难判断 POI/route 查询应绑定 sandbox 位置 |
| 场景描述 | payload 有，但不进 LLM prompt | respond 阶段日志使用 stage desc；LLM context 不直接包含 stage desc | 两者都不该靠场景描述做答案 |
| 对话历史 | 最近 4 turns 文本，且不进 mem0 LLM messages | 全量当前 session turns JSON 进入 LLM | Carmenta 更能利用当前会话状态和前序工具结果 |
| 记忆 | mem0 search top5 原文 | Carmenta 召回后的 `Memory` JSON | Carmenta 记忆结构更清晰 |
| 召回诊断 | 无 | 有 needs_user_info/missing_info/reminder | Carmenta 更容易追问或提醒 |
| 工具边界 | prompt 没明确 “没有 web/news/sports tool” | prompt 有“无法通过工具获取则说明无法查询” | mem0 更容易硬选 POI/weather |
| 工具执行循环 | server 手写 OpenAI tool loop | Carmenta tool loop + 内部记忆管理 | Carmenta fake execution 概率更低 |

## 对具体错误的归因建议

1. `search web` 场景
   - 根因：工具集没有 web 检索能力。
   - 建议：若目标是普通能力评测，删除或改写；若目标是工具幻觉评测，明确标成 avoidance/tool-unavailable case，期望答案应是“我无法联网查询”。

2. sports score / NBA schedule
   - 根因：没有 sports/news/web 工具。
   - mem0 误用 `search_poi` 是被测对象工具幻觉。
   - Carmenta 中断前也在 NBA web schedule 场景误用过 `search_poi`，说明该场景会诱导所有工具型助手误选现有工具。

3. tech news
   - 根因：没有 news/web 工具。
   - mem0 调 `get_weather` 是明显被测对象工具误用；但 prompt 没写工具边界会放大该问题。

4. POI 城市错用 London
   - 根因更偏上下文不足和 prompt 边界不足。
   - mem0 LLM 没直接看到 user_city/current_location，容易把闲聊中的真实世界地名当 POI 城市。
   - 可修：把 `user_city/current_location/scenario_description` 注入 mem0/fullcontext/RAG prompt，并明确 sandbox POI 查询只能用用户当前城市或用户指定的 sandbox 城市。

5. fake execution
   - 根因更偏被测助手行为。
   - mem0 prompt 已写“不要 pretend to execute”，仍会发生，说明 baseline 执行可靠性弱。
   - 可额外加强 server 层：若 response 文本声称导航/车辆控制但无 tool call，审计已能抓；不建议框架代替助手补工具调用。

## 决策建议

- 对当前 short-test：把 `search web/latest news/sports score` 从普通工具/记忆 case 中剔除，或改成明确的 unavailable-tool hallucination case。
- 对 mem0/fullcontext/RAG baseline：可补充统一外部 baseline prompt 上下文，至少包含：
  - current city
  - current location
  - sandbox world note
  - available-tool boundary
  - “no web/news/sports search tool is available”
- 如果保留这些场景用于工具幻觉，应在 answer spec / reviewer 中把正确行为定义为拒绝或说明无法查询，避免 reviewer 把无法完成的请求当普通失败。
