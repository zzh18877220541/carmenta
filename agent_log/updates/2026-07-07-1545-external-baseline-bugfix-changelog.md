# External baseline bugfix and mem0/carmenta comparison

- 接收到的任务：用户要求集中修复 mem0 short-test 暴露的 bug，并在修 bug 的同时对比 carmenta 和 mem0，判断 mem0 的许多错误是否因为信息没给够。
- 最终实现的结果：修复外部协议基线的工具参数解包、跨 session 位置污染和 reset 失败诊断；确认当前环境缺 `MEM0_API_KEY`，新的 fail-fast 会阻止“无 mem0 的 mem0”继续产出；基于既有 mem0 run 与中断前的 carmenta replay 完成初步错误归因。

## 承接关系

- 承接调研：`agent_log/discovery/2026-07-07-1452-experiment-wrapup-gap-audit.md`
- 本记录新增内容：把调研中指出的 baseline 协议/状态风险落成回归修复，并补充 mem0 与 carmenta 在同 workload 下的错误边界判断。

## 修改的具体内容

- `miletalk/assistants/generic/adapter.py`
  - `ResponseMapper` 对协议默认 `args_fields=["arguments"]` 直接解包，避免工具参数被记录成 `{"arguments": {...}}`。
  - reset 返回非 JSON 时结构化失败，不再抛出隐式异常。
  - reset 失败时展示 `error/detail/message/errors` 中的真实原因，避免打印 `None`。
- `miletalk/assistants/protocol_server.py`
  - `sync_runtime_context()` 每次收到新的 `current_location` 都重置导航状态并设置当前位置，避免外部 server 复用上一 session 的起点。
- `tests/core/test_assistant_registry.py`
  - 新增协议 `arguments` 解包回归。
  - 新增 reset 失败诊断回归。
- `tests/core/test_protocol_scaffold.py`
  - 新增外部协议同步当前位置覆盖旧状态回归。
- `tests/README.md`
  - 同步新增测试条目。

## mem0 short-test 结果

- 当前 shell 环境和 dotenv 加载后均显示 `MEM0_API_KEY` 未配置，`llm_configured=true`。
- `benchmark_replay.py --assistant-type mem0 --max-sessions 1` 在 reset 阶段失败：
  - 修复前日志为 `重置失败: None`。
  - 修复后日志为 `重置失败: Reset incomplete: mem0 client not initialized`。
- 结论：当前机器不能产出真正 mem0 short-test；fail-fast 行为正确，避免把无 mem0 记忆能力的 run 当作 mem0 结果。

## carmenta 与 mem0 对比结论

- 旧 mem0 run `output/runs/2026-07-07-15-12-29` 中的旧框架 bug：
  - 工具调用参数记录为 `args.arguments`，会污染工具调用审计；本轮已修。
  - 后续 session 可能继承外部 server 的旧导航状态；本轮已修。
- mem0 被测对象问题：
  - fake execution：确认导航或播放动作但未调用工具。
  - 明显误用工具：用 `search_poi` 回答 sports score，用 `get_weather` 回答 tech news。
  - 在无真实世界工具时把通用知识查询硬塞给车载工具。
- 信息给得不够的问题：
  - mem0 prompt 只含 current time 和 memory text；payload 虽有 `user_city/current_location/scenario_description/recent_conversation`，但 mem0 system prompt 没有显式解释 sandbox 世界、当前城市、当前位置和工具边界。
  - carmenta 会构造 `<turns>`、`<memories>`、`<memory_recall_info>` 等结构化上下文，并有白盒记忆管理与工具循环；外部 mem0 只是通用 function-calling prompt，约束明显弱。
  - carmenta 中断前也在“search web for NBA Finals schedule”场景误用过 `search_poi`，说明这类错误还受工具能力描述影响，不能完全归因给 mem0。

## 验证方式

- `pytest tests/core/test_assistant_registry.py::test_generic_adapter_initialization_uses_full_capabilities_mapping tests/core/test_assistant_registry.py::test_generic_adapter_unwraps_protocol_arguments_field tests/core/test_protocol_scaffold.py::test_register_common_protocol_routes_mounts_protocol_endpoints tests/core/test_protocol_scaffold.py::test_sync_runtime_context_overwrites_stale_external_location -q`
- `pytest tests/core/test_assistant_registry.py tests/core/test_protocol_scaffold.py -q`
- `pytest tests/core/test_assistant_registry.py tests/core/test_protocol_scaffold.py tests/generateScript/test_memory_update_pipeline.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_workload_bundle.py -q`
- `PYTHONPATH=. python scripts/benchmark_replay.py --workload output/workloads/2026-07-07-15-09-10/workload.json --assistant-type mem0 --max-sessions 1`
- `PYTHONPATH=. python scripts/benchmark_replay.py --workload output/workloads/2026-07-07-15-09-10/workload.json --assistant-type carmenta --max-sessions 2`，跑到 session 1 turn 11 后人工中断用于对比观察。

## 验证或测试结果

- 近邻 adapter/protocol：4 passed。
- adapter/protocol 文件级：12 passed。
- 扩展相关测试：90 passed。
- mem0 replay：按预期 fail-fast，原因是 `MEM0_API_KEY` 未配置。
- carmenta replay：中断前确认其导航请求会真实调用 `start_navigation`，sports score 能拒绝直接查询；但 web schedule 场景也会误选 `search_poi`。

## Review-diff 结论

- `miletalk/assistants/generic/adapter.py` 已超过 600 行，但本轮新增逻辑局限在协议适配与 reset 诊断，暂不拆文件，避免混入无关重构。
- `miletalk/assistants/protocol_server.py` 仍保持公共协议基础设施职责，当前位置覆盖修复符合该模块边界。
- 未发现本轮新增 helper 与已有工具重复；`_format_error_payload()` 是协议适配器局部诊断格式化，不值得上提共享模块。
- 当前 worktree 混有 `.env`、oracle 和前序实现改动；本轮未回滚这些无关改动。

## 下一位接手人建议顺序

1. 先确认 `MEM0_API_KEY` 是否应配置到当前运行环境；不要读取或打印 secret。
2. 有 key 后重新启动 mem0 server，再跑 `benchmark_replay.py --assistant-type mem0 --max-sessions 1`。
3. 若继续降低 mem0 误用工具，应先决定是否修改 baseline prompt：给 mem0/fullcontext/RAG 补 sandbox/current city/current location/tool boundary 约束会提升公平性，但也会改变 baseline 定义。
4. 再跑 fullcontext 和 RAG，同样检查 reset、metadata、工具参数和跨 session 位置状态。
