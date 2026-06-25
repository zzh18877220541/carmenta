# build_workload 404 根因排查：BASE_URL 缺 /v1

## 任务
排查 `python scripts/build_workload.py --profile test` 在 profile 生成阶段报 `openai.NotFoundError: 404 path: '/llm/chat/completions'` 的原因。

## 现象
- 报错发生在 `profile_generator.generate_profile()` → `self.chain.invoke(...)` → ChatOpenAI `_generate` → openai 404。
- 服务端返回体：`{'status': 404, 'error': 'Not Found', 'path': '/llm/chat/completions'}`。
- 请求路径是 `/llm/chat/completions`，而非 OpenAI 兼容的 `/v1/chat/completions`。

## 调研链
1. `scripts/_shared.py:180` `load_user_profile` → `profile_generator.generate_profile()`（无 benchmark_profile_id 时走动态生成）。
2. `miletalk/evaluation/agents/profile_generator.py:303` `self.chain.invoke({}, config=...)` 触发 LLM 调用。
3. `miletalk/llm.py:85` `get_llm()`：
   - 读 `os.getenv("API_KEY")`、`os.getenv("BASE_URL")`、`os.getenv(provider)` 构造 fallback `ChatOpenAI`。
   - 调 `build_llm_center_chat_model`（`miletalk/llm_center.py:223`）；若 `LLM_CENTER_API_KEY` 未设置则返回 None，最终用 fallback。
4. `miletalk/llm_center.py:25` `LLM_CENTER_DEFAULT_BASE_URL = "https://llm-center.ali.modelbest.cn/llm/v1"` —— 正确入口含 `/v1`。
5. dotenv 加载实测：`.env:1` `BASE_URL = "https://llm-center.ali.modelbest.cn/llm"`（缺 `/v1`），`LLM_CENTER_API_KEY` 未配置 → 走 fallback → LangChain 拼 `/chat/completions` → `/llm/chat/completions` → 404。

## 根因
`.env` 的 `BASE_URL` 配成 `.../llm` 而非 `.../llm/v1`。LLM Center 的 OpenAI 兼容入口必须带 `/v1`，fallback `ChatOpenAI` 不会自动补 `/v1`，导致 404。

## 修复
`.env:1` 改为：
```
BASE_URL = "https://llm-center.ali.modelbest.cn/llm/v1"
```
验证 `get_llm('GEMINI').invoke([HumanMessage('Reply with the single word: OK')])` 返回 `OK`，调用链恢复。

## 备注
- `miletalk/llm_center.py:119` `_normalize_openai_base_url` 只对 LLM Center 通道做规范化（`/llm` → `/llm/v1`），fallback 通道不经过它，所以 env 里 `BASE_URL` 必须自己写全 `/v1`。
- 之前可能因为 `LLM_CENTER_API_KEY` 曾配置过而走 LLM Center 通道（自动补 `/v1`）掩盖了 `BASE_URL` 的不完整；当前未配 LLM_CENTER_API_KEY 时问题暴露。
- 若后续启用 LLM Center 通道，`BASE_URL` 仅作 fallback 使用，但仍需正确以便额度耗尽时 fallback 可用。
