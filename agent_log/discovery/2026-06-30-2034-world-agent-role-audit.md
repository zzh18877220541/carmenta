# WorldAgent 当前职责边界调研

## 任务

用户提出 traffic jam 相关问题，并希望先确认 `WorldKnowledgeAgent` 当前有哪些作用，再决定如何取缔它。

## 目的

梳理 WorldAgent 在 runtime、工具、workload fixture、提示词和真实 run 产物中的实际职责，区分必须替换的事实生成路径、可以规则化的渲染路径，以及现有但未真正发挥作用的 replay 机制。

## 最终结果

WorldAgent 当前有三类实际职责：

1. 为 6 个工具生成 LLM 模拟返回值：`query_traffic`、`get_weather`、`ip_location`、`express_tracking`、`read_latest_message`、`take_picture`。
2. 为 `take_picture`、`car_control`、`control_seat` 工具调用后生成用户可感知的环境描述。
3. 支撑 `world_fixtures` 的 record/replay 接线，但 build 侧当前固定写 `world_fixtures=[]`，所以 benchmark replay 基本仍会在缺 fixture 时回退到 LLM。

`get_system_status` 仍在 WorldAgent prompt map 中，但当前工具实现已经读取 `VehicleState`，不再经 WorldAgent 生成。

## 调研范围

- `miletalk/environment/external_world.py`
- `miletalk/environment/tools/context.py`
- `miletalk/environment/tools/navigation.py`
- `miletalk/environment/tools/communication.py`
- `miletalk/evaluation/runtime/session_runner.py`
- `miletalk/evaluation/runtime/orchestrator.py`
- `miletalk/evaluation/workload.py`
- `miletalk/evaluation/workload_build/builder.py`
- `prompts/en/WorldKnowledge/*.md`
- `output/runs/2026-06-30-17-19-45/conversation.json`

## 关键信息与依据

- `external_world.py` 的 `TOOL_PROMPT_FILES` 包含 `get_weather`、`get_system_status`、`express_tracking`、`ip_location`、`read_latest_message`、`take_picture`、`query_traffic`。实际工具调用点只有除 `get_system_status` 外的 6 个。
- `generate_result()` 会先按 `session_id + tool_name + tool_args` 精确 replay fixture，缺失时调用对应 prompt 的 LLM chain，并在 record 模式下记录结果。
- `orchestrator.run()` 会先 `reset_record_mode()`，若 workload 里有 `world_fixtures` 再 `set_replay_fixtures()`。
- `builder.py` 当前构造 workload 时传入 `world_fixtures=[]`，所以 build 没有冻结 WorldAgent 结果。
- `session_runner.py` 每个 session 调 `set_current_session_id()`，并在 `take_picture`、`car_control`、`control_seat` 后调用 `generate_environment_description()`。
- `query_traffic` 已有前序补丁：当前 route roads 存在且未显式按 `road_name` 查询时，先返回 deterministic sandbox route traffic。最小测试 `tests/core/test_shared_tools_validation.py::test_query_traffic_uses_current_sandbox_route_roads` 通过。
- Prompt 风险仍存在：`query_traffic.md` 要求生成“matching the user's city”的 2-4 条道路；`ip_location.md` 要求真实中国省市和 ISP；`express_tracking.md` 要求真实中国城市；`environment_description.md` 允许根据场景和时间自由描述外部环境。
- 真实 run `2026-06-30-17-19-45` 中，`read_latest_message` 对 single/no children 档案生成了 `Wife` 和 `Mom`；`query_traffic`、`get_weather`、`take_picture`、`express_tracking` 都出现了 LLM 即兴世界事实。

## 结论

WorldAgent 的核心问题不在“是否让对话更自然”，而在 benchmark 运行期间仍能即兴写事实。当前 score 关心 user-simulator 和 reviewer 是否可靠，WorldAgent 即兴事实会增加不可复现性，也会把真实世界先验或档案冲突带进对话。

建议迁移顺序：

1. `query_traffic`：继续收敛到 sandbox route roads / deterministic congestion field；当前已有短路雏形。
2. `read_latest_message`：改成 profile-compatible deterministic fixture/rule，避免配偶、子女、父母关系冲突。
3. `get_weather`：按 city/date/time 规则生成，可用 seed 固定。
4. `ip_location`、`express_tracking`：改为虚构网络与虚构物流路线，避免真实中国地名先验。
5. `take_picture`：改成场景模板或由 sandbox state 渲染，重点保证 parking lock / road sign 等可评分事实可审计。
6. `environment_description`：降级为 deterministic renderer；如果保留 LLM，只允许做 style rewrite，输入事实必须已冻结。

## 风险或不确定项

- `world_fixtures` 契约已经进 workload schema、HTML 报告和 round-trip 测试；删除 WorldAgent 时要决定保留字段作为通用 `environment_fixtures`，还是迁移后废弃。
- 直接删 WorldAgent 会影响 `take_picture` 和环境描述这类“可感知世界”文本，短期建议先替换工具事实，再处理文本渲染。
- 真实 run 里的旧问题不能全部归因于 WorldAgent；例如 POI 坐标和工具调用错误仍属于 assistant/tool adapter 或 map state 问题。

## 验证

- 代码检索：`rg "generate_result\\(|generate_environment_description\\(|get_world_knowledge_agent\\(" miletalk tests scripts`
- 最小测试：`PYTHONPATH=. pytest -q tests/core/test_shared_tools_validation.py::test_query_traffic_uses_current_sandbox_route_roads`，结果 `1 passed`
- 产物抽样：`jq` 抽取 `output/runs/2026-06-30-17-19-45/conversation.json` 中的 WorldAgent 工具结果

## 下一位接手人建议顺序

1. 先读 `miletalk/environment/external_world.py` 和本调研。
2. 再读 `miletalk/environment/tools/navigation.py` 的 route traffic 短路，确认是否继续完成 deterministic traffic。
3. 首个实现建议从 `read_latest_message` 或 `query_traffic` 下手，测试放在 `tests/core/test_shared_tools_validation.py` 和 `tests/evaluation/test_static_data_contracts.py`。
4. 不要直接相信 `world_fixtures` 已冻结事实；当前 build 侧固定为空。
