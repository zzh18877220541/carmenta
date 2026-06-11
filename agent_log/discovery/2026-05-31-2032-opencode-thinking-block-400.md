# opencode thinking block 400 调研

- 接收到的调研任务：排查 opencode 报错 `thinking or redacted thinking blocks in the latest assistant message cannot be modified`。
- 任务目的：判断该错误是否来自本仓库代码，给出可执行的恢复与规避建议。
- 最终给到的结果：该错误高度符合 Claude/Anthropic extended thinking 的多轮会话历史校验失败；本仓库未发现 opencode 专用配置或主动改写该类 block 的链路。

## 调研范围

- 阅读 `AGENTS.md`、`docs/README.md`、`docs/AGENT_WORKFLOW.md` 与 `agent_log/discovery.md`。
- 检索仓库内 `opencode`、`thinking`、`redacted`、`anthropic`、`claude`、`messages` 等关键词。
- 检查仓库根目录附近是否存在 opencode 配置文件。
- 查阅 Anthropic extended thinking 说明与 opencode / Claude Code 相关公开 issue。

## 关键信息与依据

- Anthropic Help Center 说明 extended thinking 会在 Claude 4 和 Claude 3.7 Sonnet 上启用独立 thinking 展示区，并且开启/关闭会启动新对话；这说明 thinking 是会话形态的一部分，不能混用旧会话状态。
- openclaw issue `#24612` 记录了同类 400：多轮会话中，带 signature 的 thinking 文本被清洗函数改写后，上游 API 拒绝请求。issue 说明 thinking 文本和 signature 必须与原始响应一致。
- anthropics/claude-code issue `#63335`、`#63250` 在 2026-05-28 附近集中报告同类错误，场景包括 extended/interleaved thinking、工具调用、会话 replay/compaction。
- anomalyco/opencode issue `#18254` 直接描述 opencode 中 assistant message 的 thinking blocks 被修改或丢弃，导致多轮对话失败。
- 本仓库检索未发现 `.opencode` 配置或业务代码里主动构造 Anthropic `thinking` / `redacted_thinking` content block 的逻辑；命中项主要是项目内“偏好推理 reasoning”术语和终端展示逻辑。

## 结论

该报错的直接含义是：上游 Anthropic 兼容接口认为最近一条 assistant message 里的 signed thinking/redacted_thinking block 在下一轮请求中发生了变化。常见触发点包括：

- 客户端保存历史时删除 thinking block。
- 历史压缩、resume、replay、session compaction 时重排 content blocks。
- 代理网关或 SDK 对 thinking 文本做 Unicode 清洗、转义、截断或 JSON 结构归一化。
- 从一个启用了 extended thinking 的旧会话继续，但当前请求参数、模型或客户端版本改变了历史序列化方式。

这更像 opencode/模型网关/Anthropic 兼容层的问题，不像 MileTalk 仓库内业务逻辑导致。

## 可借鉴点

- 立即恢复：新开 opencode session，或清掉当前会话历史后重试；如果有 resume 功能，回退到出错前最后一个 user message。
- 规避：临时关闭 extended thinking / reasoning blocks，或切到不返回 thinking block 的模型与 provider。
- 升级：更新 opencode 与相关 provider SDK；优先关注 release notes 是否包含 preserve thinking block、redacted_thinking、compaction、session replay 修复。
- 如果必须保留多轮历史：确保网关原样保存并回传 assistant content blocks，尤其是 `type: "thinking"`、`type: "redacted_thinking"`、signature 与 block 顺序。
- 如果使用 OpenAI-compatible 中转 Anthropic：检查中转是否把 Claude thinking 映射成 reasoning 字段后又重新序列化；这类适配最容易破坏签名。

## 风险或不确定项

- 用户未提供 opencode 版本、模型名、provider、中转服务与配置文件，因此无法确认具体是哪一层改写了 block。
- 当前仓库存在大量与任务无关的本地文档迁移改动，本次未改业务代码，也未清理这些改动。
- 如果报错来自某个自建代理，需要查看代理请求日志才能定位确切字段差异。
