# LLM Center Quota Fallback

## 任务摘要

接收到的任务：用户提供 LLM Center OpenAI 协议接入信息，要求代码优先调用该 API；如果该 API 限额，则禁用到北京时间第二天。

最终实现的结果：`miletalk/llm.py` 保持薄 LLM factory，`miletalk/llm_center.py` 承载 LLM Center 优先通道和北京时间次日 00:00 的配额熔断；配额错误后自动回退到既有 `API_KEY` / `BASE_URL` 配置。用户提供的实际 key 没有写入代码、文档或 git。

## 前续实现工作

- `docs/agent_updates/2026-05-07-1118-agent-task-log-indexing-changelog.md`
- 该前序任务建立了实现记录写入 `docs/agent_updates/` 并维护 `docs/CHANGELOG.md` 的规则。

## 借鉴的调研成果

- 用户提供的 LLM Center 接口说明：OpenAI 协议应在 base URL 后接 `/v1/chat/completions`。
- 现有 `miletalk/llm.py` 使用 `langchain_openai.ChatOpenAI`，OpenAI-compatible base URL 应配置到 `/v1` 层。
- 现有 fallback 配置仍是 `API_KEY` / `BASE_URL` / provider 模型环境变量。

## 修改计划

1. 不落盘用户提供的实际 key，只新增环境变量入口。
2. 在 `get_llm()` 中优先构造 LLM Center client。
3. LLM Center 配额类错误时，写入禁用状态并走 fallback。
4. 禁用状态持续到北京时间次日 00:00。
5. 补充无网络单元测试和配置文档。

## 修改的具体内容

- `miletalk/llm.py`
  - 保留 `get_llm()` 和 KV cache prompt 工具。
  - 调用 `build_llm_center_chat_model()` 接入 LLM Center 优先通道。
- `miletalk/llm_center.py`
  - 新增 `QuotaAwareChatOpenAI`。
  - 新增 LLM Center 默认外网 / 内网 base URL。
  - 新增 `LLM_CENTER_API_KEY`、`LLM_CENTER_BASE_URL`、`LLM_CENTER_MODEL`、`LLM_CENTER_<PROVIDER>`、`LLM_CENTER_DISABLED`、`LLM_CENTER_STATE_PATH` 支持。
  - 新增配额错误识别和 `data/runtime/llm_center_quota_state.json` 状态文件。
- `tests/core/test_llm_center_quota.py`
  - 覆盖北京时间次日 00:00 计算。
  - 覆盖配额状态文件。
  - 覆盖 OpenAI 协议 base URL 归一化。
  - 覆盖 `get_llm()` 优先返回 LLM Center 包装。
  - 覆盖小写 provider 仍可读取大写环境变量。
  - 覆盖配额错误后 fallback 并持久化禁用状态。
- `docs/CONFIGURATION_GUIDE.md`
  - 增加 LLM Center 优先通道配置说明。
- `docs/CHANGELOG.md`
  - 增加本次实现索引。

## 验证方式

- 运行新增单元测试：

```bash
PYTHONPATH=. pytest -q tests/core/test_llm_center_quota.py
```

## 验证或测试结果

- `7 passed in 0.64s`

## review-diff 结论

未发现新 secret 落盘；实际 key 未写入任何文件。实现保持现有 `get_llm()` 调用方不变，配额状态文件位于 `data/runtime/`，按现有 `.gitignore` 不会进入 git。

用户指出 `llm.py` 开始臃肿后，已把 LLM Center 相关实现搬到 `miletalk/llm_center.py`，`llm.py` 只保留公开 factory 和 prompt helper。

## 剩余风险或未完成项

- 本次只覆盖通过 `miletalk.llm.get_llm()` 创建的 LangChain LLM。`mem0`、`rag`、`fullcontext` server 内部直接构造 OpenAI client 的路径仍使用它们各自的 `API_KEY` / `BASE_URL`。
- 没有做真实 LLM Center 网络调用验证；本次验证只覆盖本地 fallback 逻辑。
- 配额错误识别基于 status code 429 和常见 quota / 额度关键词；如果 LLM Center 返回不同错误格式，可能需要追加关键词或结构化判断。

## 下一位接手人建议顺序

1. 先读 `miletalk/llm.py` 的 `get_llm()`，再读 `miletalk/llm_center.py` 的 `QuotaAwareChatOpenAI`。
2. 如果要让 assistant server 也走同一 fallback 策略，再抽一个 OpenAI client factory，不要在 server 里复制配额状态逻辑。
3. 真实验证时只在本地 `.env` 或 shell 环境设置 `LLM_CENTER_API_KEY`，不要把 key 写入仓库文件。
