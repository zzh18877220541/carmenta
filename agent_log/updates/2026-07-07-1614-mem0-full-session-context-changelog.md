# Mem0 full-session context alignment

- 接收到的任务：用户要求把 mem0 key 写入 `.env`，并把 mem0 改成使用全量当前 session；同时不要把位置/城市作为 LLM 上下文，削减 Carmenta 相对外部 baseline 的上下文特权。
- 最终实现的结果：`.env` 已配置 `MEM0_API_KEY`；外部协议 payload 的 `recent_conversation` 改为当前 session 全量历史；mem0 LLM messages 注入 `<turns>` 历史，但不注入 `user_city/current_location/scenario_description`；mem0 short replay 的第一段已跑通且 reset 成功。

## 承接关系

- 承接实现记录：`agent_log/updates/2026-07-07-1545-external-baseline-bugfix-changelog.md`
- 承接调研记录：`agent_log/discovery/2026-07-07-1550-mem0-carmenta-context-diff.md`
- 本记录新增内容：根据用户决策实际调整 mem0 的上下文面，并用真实 mem0 key 完成 short replay smoke。

## 修改计划

1. 安全写入 `.env` 的 `MEM0_API_KEY`，不在日志或最终回复复述 key。
2. 将外部协议 payload 的历史从最近 4 turns 改为当前 session 全量 turns。
3. mem0 server 把该历史注入 LLM messages，保持城市/位置只同步给工具 runtime。
4. 增加回归测试并同步 `tests/README.md`。
5. 用 mem0 server health 和 short replay 验证 key 与路径可用。

## 修改的具体内容

- `.env`
  - 配置 `MEM0_API_KEY`。
- `miletalk/assistants/generic/adapter.py`
  - `_build_chat_request()` 不再截断最近 4 turns，而是序列化当前 session 全量 `context.turns` 到 `recent_conversation`。
  - speaker 使用原始 `user/assistant`，与 Carmenta 的 turns 语义更接近。
- `miletalk/assistants/protocol_server.py`
  - `ChatRequest.recent_conversation` 描述更新为“当前 session 全量对话历史”。
- `miletalk/assistants/mem0/server.py`
  - 新增 `_build_llm_messages()`，在 system prompt 后注入 `<turns>...</turns>`。
  - `user_city/current_location/scenario_description` 仍只传给 `sync_runtime_context()`，不进入 LLM prompt/messages。
- `tests/core/test_assistant_registry.py`
  - 新增 `test_generic_adapter_sends_full_current_session_history`。
- `tests/core/test_protocol_scaffold.py`
  - 新增 `test_mem0_messages_include_session_history_without_location_or_city`。
- `tests/README.md`
  - 同步新增测试条目。

## 验证方式

- `pytest tests/core/test_assistant_registry.py::test_generic_adapter_sends_full_current_session_history tests/core/test_protocol_scaffold.py::test_mem0_messages_include_session_history_without_location_or_city -q`
- `pytest tests/core/test_assistant_registry.py tests/core/test_protocol_scaffold.py -q`
- `pytest tests/core/test_assistant_registry.py tests/core/test_protocol_scaffold.py tests/generateScript/test_memory_update_pipeline.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_workload_bundle.py -q`
- mem0 server health smoke：确认 `memory_enabled=true`、`memory_available=true`、`llm_configured=true`。
- `PYTHONPATH=. python scripts/benchmark_replay.py --workload output/workloads/2026-07-07-15-09-10/workload.json --assistant-type mem0 --max-sessions 1`
- `git diff --check` 覆盖本轮非 `.env` 文件。

## 验证或测试结果

- 新增目标测试：2 passed。
- adapter/protocol 文件级：14 passed。
- 扩展相关回归：92 passed。
- mem0 health：mem0 与 LLM 均可用。
- mem0 short replay 第一段完成：
  - reset 成功。
  - 输出目录：`output/runs/2026-07-07-16-10-48`
  - reviewer 摘要：工具 6/6 正确，记忆测试正确。
  - 最后一轮 “start navigation to my home” 正确从当前 session 历史复用前文 home 目的地并调用 `start_navigation`。

## Review-diff 结论

- `miletalk/assistants/generic/adapter.py` 仍超过 600 行，但本轮只改协议请求构造，暂不拆分，避免混入无关重构。
- `_build_llm_messages()` 是 mem0 局部 prompt 构造 helper，当前没有共享抽象需要复用。
- `recent_conversation` 字段名与“全量当前 session 历史”语义略不一致；为避免扩大协议破坏，暂时保留字段名并更新描述与测试。
- `.env` 含 secret，后续不要打印 diff 或提交。

## 剩余风险或未完成项

- 这次只把 mem0 LLM 上下文改为全量当前 session；RAG、FullContext、Letta 是否也需要相同策略需另行确认。
- 场景里含 `search web/latest news/sports score` 的测试仍需按用户决策清理或改成 unavailable-tool case。
- mem0 第一段 replay 表现明显改善，但只覆盖 `--max-sessions 1`，还不能代表全 short-test。

## 下一位接手人建议顺序

1. 不要打印 `.env` 或 `git diff .env`。
2. 若继续跑 mem0，用现有 `.env` 启动 server 后执行 `benchmark_replay.py --assistant-type mem0 --max-sessions 0` 或指定 session。
3. 先清理/重标 `search web` 相关场景，再做 mem0/RAG/fullcontext 横向比较。
4. 如果要进一步削减 Carmenta 上下文，先确认是否要让 Carmenta 也只看全量当前 session turns，而不看 `memory_recall_info`。
