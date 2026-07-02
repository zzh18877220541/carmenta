# Codex stream 断连根因排查

## 接收到的调研任务

用户反馈在 Codex session `019f174d-9610-78d2-bce7-8112121299c1`（标题：开始 runtime 开发）里频繁遇到 `stream disconnected before completion: stream closed before response.completed`。用户使用 LLM Center 中转 API，且其他项目里同步大规模调用没有同类问题，希望定位原因。

## 任务目的

区分问题来自当前仓库 runtime 代码、Codex 本地配置、LLM Center 中转层、Responses SSE 协议，还是当前 session 的上下文/工具输出/自动续跑形态。

## 最终给到的结果

最可能根因是 Codex 当前配置走 `gpt-5.5` + LLM Center + Responses HTTP SSE，而该 session 后半段出现超大上下文和自动目标续跑；当上游流没有正常送达 `response.completed` 时，Codex 将其报告为 `stream closed before response.completed`。本机旧日志还保留同类事件的原始上游错误，显示 LLM Center 背后的 provisioned deployment 曾返回 throughput limit。短请求探测能收到 `response.completed`，说明端点不是整体不可用。

## 调研范围

- 本仓库工作区状态、`.env` 中与 LLM Center 相关的非 secret 配置。
- Codex 本地配置：`/Users/zhouzihao/.codex/config.toml`。
- Codex rollout：`/Users/zhouzihao/.codex/sessions/2026/06/30/rollout-2026-06-30T14-53-08-019f174d-9610-78d2-bce7-8112121299c1.jsonl`。
- Codex SQLite log：`/Users/zhouzihao/.codex/logs_2.sqlite`。
- 用户本机 opencode LLM Center 配置，用于比较其他项目调用链路。
- OpenAI Codex manual 中关于 custom providers、Responses stream telemetry、subagents、worktrees 和 AGENTS.md 的说明。

## 关键信息与依据

1. 当前 Codex 用户级配置：
   - `model_provider = "llm-center"`
   - `model = "gpt-5.5"`
   - `model_reasoning_effort = "xhigh"`
   - provider `wire_api = "responses"`
   - `supports_websockets = false`
   - `stream_max_retries = 5`
   - `stream_idle_timeout_ms = 600000`

2. `codex doctor --summary` 通过：
   - config loaded
   - auth 不需要 OpenAI 官方登录
   - active provider HTTP endpoint reachable
   - Responses WebSocket 未启用
   - 0 fail

3. 直接对 LLM Center `/llm/v1/responses` 发极小 SSE 请求成功收到：
   - `response.created`
   - `response.in_progress`
   - `response.output_text.delta`
   - `response.completed`

4. 当前 session rollout 异常特征：
   - 文件约 15MB，5878 行。
   - 后半段累计 token 记录到 `147,471,789`。
   - 多轮 `last_token_usage.input_tokens` 达到 `180k` 以上，曾达到 `244,245`，接近 `258,400` context window。
   - 13:30 之后出现 5 次 `task_complete`，但 `last_agent_message = null`。
   - 13:27 之后自动目标续跑只记录 token count，缺少正常 assistant final message。

5. 当前 session 内至少 4 次大工具输出进入上下文：
   - `46,163` token：长时间运行命令回读。
   - `32,997` token：`rg` 扫 scripts/runtime/presentation/tests。
   - `42,382` token：`rg` 扫 scripts/miletalk/docs/tests。
   - `262,144` token：`rg` 扫 `output/runs/2026-06-30-17-19-45` JSON/Markdown 产物。

6. Codex SQLite 旧日志中同类事件的原始上游错误：
   - `response.failed`
   - `stream disconnected before completion`
   - 错误文本包含 `Requests have exceeded the throughput limit on your Provisioned-Managed deployment...`

7. 其他项目调用链路不同：
   - opencode 常用 agent 配置为 `llmcenter-cc/claude-sonnet-4-6`。
   - provider 走 `@ai-sdk/anthropic` 或 `@ai-sdk/openai-compatible`。
   - 当前 Codex session 走 Responses API SSE，并依赖 `response.completed` 事件作为完成条件。

## 结论

当前错误更像 LLM Center Responses SSE 链路在长流下提前结束，Codex 没收到 `response.completed` 后报错。它不是本仓库 runtime Python 代码直接抛出的错误，也不是 LLM Center 端点整体不可达。

触发概率被本 session 的三件事放大：

- 超大工具输出污染主线程上下文，尤其是扫 `output/runs` JSON 时单次输出达到 `262k` token。
- `xhigh` 推理和接近窗口上限的 `180k-244k` 单轮输入，让每次采样耗时和吞吐压力显著上升。
- 用户设定的长目标会自动续跑，并计划 3 个 subagent + 多份 workload/replay，进一步增加并发和长流概率。

其他项目大规模调用没复现，主要不能排除这个原因：它们可能走不同 provider adapter、不同模型、不同 wire API，且不一定要求 Responses stream 正常发出 `response.completed`。

## 可借鉴点

1. 避免把 `output/runs/`、`output/workloads/` 这类大 JSON/HTML 直接 `rg` 回主线程；先用 `jq`、`head`、定向字段提取或脚本产出摘要。
2. 在这个仓库的 runtime 迭代里，优先用 `--max-sessions`、`--session-ids`、`benchmark_rescore.py` 缩小真实 replay 和 review 范围。
3. 开 subagent 时让 subagent 返回摘要，不要把完整工具输出、完整 review JSON、完整 conversation JSON 汇回主线程。
4. 对 Codex 主线程，把 `model_reasoning_effort` 从 `xhigh` 降到 `high` 或 `medium`，特别是做机械扫描、日志归纳和子任务协调时。
5. 对 LLM Center / Responses 链路，可以继续保留 `stream_max_retries = 5`；若仍频繁断，尝试官方 OpenAI provider、支持 WebSocket 的 provider，或把 Codex 侧模型切到更小/更快的配置。
6. 若要复现给 LLM Center 维护方，构造三组最小 case：
   - 小输入 Responses SSE：应稳定收到 `response.completed`。
   - 180k 左右输入 Responses SSE：观察是否出现 stream close。
   - 多并发 Responses SSE：观察是否触发 throughput limit 或 `response.failed`。

## 风险或不确定项

- 当前 Codex SQLite log 只保留到 2026-06-24，未捕获 2026-06-30 这次断流的原始 transport 错误；本次对 2026-06-30 的判断主要来自 rollout 结构、token 统计和历史同类错误。
- LLM Center 内部限流策略、模型部署方式和 Responses SSE 兼容实现不可见，因此无法在仓库内证明具体是哪一层关闭了连接。
- 本次未修改 Codex 全局配置，避免影响用户其他项目。

## 验证

- `codex doctor --summary`：通过，0 fail。
- LLM Center `/llm/v1/responses` 极小 SSE 探测：收到 `response.completed`。
- 本次未运行仓库 pytest 或 runtime replay；调研目标是定位 Codex stream 断连原因，不涉及业务代码行为修改。
