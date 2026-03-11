# MileTalk 配置指南

本文档专门说明 MileTalk 的运行配置、模型配置、助手配置、环境变量和常见配置陷阱。

目标：

- 帮助开发者快速判断“应该改哪里”
- 区分一次性运行参数和长期默认配置
- 给出当前版本下更接近 benchmark 的推荐配置

---

## 0. 参数快速跳转

如果你只是想“立刻点过去改参数”，先看这一节。

### 0.1 Pipeline

| 参数 | 直接跳转 |
| --- | --- |
| `WORKLOAD_PROFILE` | [`miletalk/configs/pipeline.py#L17`](../miletalk/configs/pipeline.py) |
| `WORKLOAD_PROFILES` | [`miletalk/configs/pipeline.py#L24-L76`](../miletalk/configs/pipeline.py) |
| `NUMBER_OF_GROUPS` | [`miletalk/configs/pipeline.py#L95`](../miletalk/configs/pipeline.py) |
| `MEMORY_RATIO` | [`miletalk/configs/pipeline.py#L96`](../miletalk/configs/pipeline.py) |
| `NAVIGATION_RATIO` | [`miletalk/configs/pipeline.py#L97`](../miletalk/configs/pipeline.py) |
| `AVOIDANCE_RATIO` | [`miletalk/configs/pipeline.py#L98`](../miletalk/configs/pipeline.py) |
| `PREFERENCE_REASONING_RATIO` | [`miletalk/configs/pipeline.py#L99`](../miletalk/configs/pipeline.py) |
| `INSERT_RANGE` | [`miletalk/configs/pipeline.py#L100`](../miletalk/configs/pipeline.py) |
| `ENABLE_GUARANTEE` | [`miletalk/configs/pipeline.py#L101`](../miletalk/configs/pipeline.py) |
| `GUARANTEE_CONFIG` | [`miletalk/configs/pipeline.py#L102`](../miletalk/configs/pipeline.py) |
| `ENABLE_CHECKPOINT` | [`miletalk/configs/pipeline.py#L103`](../miletalk/configs/pipeline.py) |
| `CHECKPOINT_INTERVAL` | [`miletalk/configs/pipeline.py#L104`](../miletalk/configs/pipeline.py) |
| `PACKAGE_TARGETS` | [`miletalk/configs/pipeline.py`](../miletalk/configs/pipeline.py) |
| `SCRIPT_PRODUCER_MAX_LOOKAHEAD` | [`miletalk/configs/pipeline.py`](../miletalk/configs/pipeline.py) |
| `CHECKPOINT_PATH` | [`miletalk/configs/pipeline.py#L129`](../miletalk/configs/pipeline.py) |
| `REVIEW_REASONING_MAX_LENGTH` | [`miletalk/configs/pipeline.py#L132`](../miletalk/configs/pipeline.py) |
| `ENABLE_CONSOLE` | [`miletalk/configs/pipeline.py#L133`](../miletalk/configs/pipeline.py) |

### 0.2 Topic

| 参数 | 直接跳转 |
| --- | --- |
| `TOPIC_COUNTS` | [`miletalk/configs/topic.py`](../miletalk/configs/topic.py) |
| `FIXED_DESTINATIONS` | [`miletalk/configs/topic.py#L33`](../miletalk/configs/topic.py) |

### 0.3 LLM

| 参数 | 直接跳转 |
| --- | --- |
| `AGENT_MODELS` | [`miletalk/configs/llm.py#L11-L26`](../miletalk/configs/llm.py) |
| `AGENT_TEMPERATURES` | [`miletalk/configs/llm.py#L36-L51`](../miletalk/configs/llm.py) |
| `DEFAULT_PROVIDER` | [`miletalk/configs/llm.py#L58`](../miletalk/configs/llm.py) |
| `DEFAULT_TEMPERATURE` | [`miletalk/configs/llm.py#L59`](../miletalk/configs/llm.py) |
| `DEFAULT_MAX_TOKENS` | [`miletalk/configs/llm.py#L60`](../miletalk/configs/llm.py) |
| `DEFAULT_MAX_RETRIES` | [`miletalk/configs/llm.py#L61`](../miletalk/configs/llm.py) |
| `DEFAULT_LLM_TIMEOUT` | [`miletalk/configs/llm.py#L62`](../miletalk/configs/llm.py) |

### 0.4 Assistant

| 参数 | 直接跳转 |
| --- | --- |
| `ASSISTANT_TYPE` | [`miletalk/configs/assistant.py#L15`](../miletalk/configs/assistant.py) |
| `MEM0_API_ENDPOINT` / `MEM0_USER_ID` / `MEM0_TIMEOUT` | [`miletalk/configs/assistant.py#L22-L24`](../miletalk/configs/assistant.py) |
| `RAG_API_ENDPOINT` / `RAG_USER_ID` / `RAG_TIMEOUT` | [`miletalk/configs/assistant.py#L31-L33`](../miletalk/configs/assistant.py) |
| `RAG_*` 环境变量说明 | [`miletalk/configs/assistant.py#L35-L42`](../miletalk/configs/assistant.py) |
| `LETTA_API_ENDPOINT` / `LETTA_USER_ID` / `LETTA_TIMEOUT` | [`miletalk/configs/assistant.py#L49-L51`](../miletalk/configs/assistant.py) |
| `FULLCONTEXT_API_ENDPOINT` / `FULLCONTEXT_USER_ID` / `FULLCONTEXT_TIMEOUT` | [`miletalk/configs/assistant.py#L58-L60`](../miletalk/configs/assistant.py) |
| `get_assistant_config()` | [`miletalk/configs/assistant.py#L67-L112`](../miletalk/configs/assistant.py) |

### 0.5 Language / Display / CLI / 开关

| 参数 | 直接跳转 |
| --- | --- |
| `LANGUAGE` | [`miletalk/configs/language.py#L8`](../miletalk/configs/language.py) |
| `set_verbose_scheduler()` / `get_verbose_scheduler()` | [`miletalk/configs/display.py#L37-L48`](../miletalk/configs/display.py) |
| CLI `--assistant-type` / `--checkpoint` / `--rewind` | [`scripts/run_pipeline.py#L34-L50`](../scripts/run_pipeline.py) |
| assistant 运行时隔离目录逻辑 | [`scripts/run_pipeline.py#L53-L71`](../scripts/run_pipeline.py) |
| `MILETALK_TOKEN_TRACKING` | [`miletalk/utils/token_tracker.py#L508-L510`](../miletalk/utils/token_tracker.py) |
| `MILETALK_PROFILING` | [`miletalk/utils/profiler.py#L284-L286`](../miletalk/utils/profiler.py) |

---

## 1. 配置优先级

不同类型的配置，优先级并不完全一致。

### 1.1 助手类型

优先级：

```text
CLI --assistant-type > 环境变量 MILETALK_ASSISTANT_TYPE > miletalk/configs/assistant.py 默认值
```

对应入口（可直接跳转）：

- CLI: [`scripts/run_pipeline.py#L34-L50`](../scripts/run_pipeline.py)
- 环境变量默认值: [`miletalk/configs/assistant.py#L15`](../miletalk/configs/assistant.py)
- CLI 覆盖与运行时隔离逻辑: [`scripts/run_pipeline.py#L77-L90`](../scripts/run_pipeline.py), [`scripts/run_pipeline.py#L53-L71`](../scripts/run_pipeline.py)

建议：

- 一次性运行、benchmark、并行跑多种 assistant 时，优先使用 CLI
- 不要为了单次实验去改 `ASSISTANT_TYPE` 默认值

### 1.2 Checkpoint / Rewind

优先级：

```text
CLI --checkpoint / --rewind > miletalk/configs/pipeline.py
```

对应入口：

- CLI 参数: [`scripts/run_pipeline.py#L42-L49`](../scripts/run_pipeline.py)
- 默认值: [`miletalk/configs/pipeline.py#L129`](../miletalk/configs/pipeline.py)
- 运行时覆盖: [`scripts/run_pipeline.py#L88-L94`](../scripts/run_pipeline.py)

### 1.3 Pipeline Profile

当前实现中，`WORKLOAD_PROFILE` 是**文件内常量**，不是环境变量开关。CLI 可通过 `--profile` 运行时覆盖。

也就是说，现在的切换方式是：

- 修改 [`miletalk/configs/pipeline.py#L17`](../miletalk/configs/pipeline.py) 中的 `WORKLOAD_PROFILE`，或 CLI 传 `--profile`

注意：

- 当前代码**没有**读取 `MILETALK_PROFILE`
- 如果需要环境变量切换 profile，需要后续额外实现

---

## 2. 核心配置文件总览

| 文件 | 作用 | 你通常在什么时候改 |
| --- | --- | --- |
| [miletalk/configs/pipeline.py](../miletalk/configs/pipeline.py) | profile、group 数、各类 schedule 比例、保底、checkpoint | 跑 smoke/test/production，调 benchmark 强度；看 [`#L17-L18`](../miletalk/configs/pipeline.py), [`#L24-L76`](../miletalk/configs/pipeline.py), [`#L95-L104`](../miletalk/configs/pipeline.py) |
| [miletalk/configs/topic.py](../miletalk/configs/topic.py) | 每轮普通话题数量、recall 优先概率 | 控制“每轮对话有多满”“程序性噪声有多大”；看 [`#L11-L16`](../miletalk/configs/topic.py), [`#L25`](../miletalk/configs/topic.py) |
| [miletalk/configs/llm.py](../miletalk/configs/llm.py) | 各 agent 使用的 provider 和 temperature | 做模型对照、降成本、稳定 reviewer；看 [`#L11-L26`](../miletalk/configs/llm.py), [`#L36-L62`](../miletalk/configs/llm.py) |
| [miletalk/configs/assistant.py](../miletalk/configs/assistant.py) | assistant 默认类型、各 assistant endpoint / timeout | 配置本地服务地址、调接口超时；看 [`#L15`](../miletalk/configs/assistant.py), [`#L22-L60`](../miletalk/configs/assistant.py) |
| [miletalk/configs/language.py](../miletalk/configs/language.py) | 中英提示词切换 | 跑英文 benchmark；看 [`#L8`](../miletalk/configs/language.py) |
| [miletalk/configs/display.py](../miletalk/configs/display.py) | verbose / 控制台显示 | 调试 scheduler 或日志；看 [`#L37-L48`](../miletalk/configs/display.py) |

---

## 3. Pipeline Profile 说明

配置文件：[`miletalk/configs/pipeline.py#L17-L134`](../miletalk/configs/pipeline.py)

当前可用 profile：

- `smoke`: 最小规模快速跑通
- `test`: 小规模但覆盖主要能力，适合功能验证
- `production`: 正式测试配置

### 3.1 关键字段含义

| 字段 | 含义 |
| --- | --- |
| `NUMBER_OF_GROUPS` | 总 session 组数 | [`#L95`](../miletalk/configs/pipeline.py) |
| `MEMORY_RATIO` | memory group 概率 | [`#L96`](../miletalk/configs/pipeline.py) |
| `NAVIGATION_RATIO` | navigation recall 概率 | [`#L97`](../miletalk/configs/pipeline.py) |
| `AVOIDANCE_RATIO` | avoidance 概率 | [`#L98`](../miletalk/configs/pipeline.py) |
| `PREFERENCE_REASONING_RATIO` | preference reasoning 概率 | [`#L99`](../miletalk/configs/pipeline.py) |
| `INSERT_RANGE` | memory group 中 pre 和 recall 之间插入多少普通 session | [`#L100`](../miletalk/configs/pipeline.py) |
| `ENABLE_GUARANTEE` | 是否启用保底调度 | [`#L101`](../miletalk/configs/pipeline.py) |
| `GUARANTEE_CONFIG` | 各能力最少出现次数和截止窗口 | [`#L102`](../miletalk/configs/pipeline.py) |
| `ENABLE_CHECKPOINT` | 是否每轮保存 checkpoint | [`#L103`](../miletalk/configs/pipeline.py) |
| `CHECKPOINT_INTERVAL` | checkpoint 频率 | [`#L104`](../miletalk/configs/pipeline.py) |

### 3.2 benchmark 模拟运行建议

如果你要跑“更接近最终 benchmark”的全量运行，建议基于 `production` 做两点调整：

1. 将 `NUMBER_OF_GROUPS` 从 `20` 提高到 `28` 或 `30`
2. 根据覆盖目标调整 [`miletalk/configs/pipeline.py`](../miletalk/configs/pipeline.py) 里的 `PACKAGE_TARGETS`

原因：

- 当前版本已经把 `preference/procedural` 生命周期收敛到显式 package 调度：
  - preference recall package
  - procedural recall package
  - preference / procedural update package
- 这些 package 会额外消耗 session 预算
- 如果仍然保持 `20` 组，`C3` / `C5` 覆盖会比较紧
- 普通 `standard` session 现在只保留 `general/tool` 随机噪声，不再承担 pref/proc 生命周期覆盖

### 3.3 推荐值

更接近 benchmark 的推荐组合：

```python
WORKLOAD_PROFILE = "production"

# production 基础上手动调整
NUMBER_OF_GROUPS = 28
```

再配合：

```python
PACKAGE_TARGETS = {
    "preference_recall": 1,
    "procedural_recall": 1,
    "preference_update": 1,
    "procedural_update": 1,
}

TOPIC_COUNTS = {
    "general_count": 1,
    "tool_count": 1,
}
```

说明：

- `TOPIC_COUNTS` 现在只影响 `general/tool` 这类普通随机话题
- `preference/procedural` 的 setup / recall / update / verify 全都由 `PACKAGE_TARGETS` 控制

---

## 4. Topic 选择配置

配置文件：[`miletalk/configs/topic.py`](../miletalk/configs/topic.py)

### 4.1 `TOPIC_COUNTS`

控制普通 `standard` / `memory` session 中随机话题选择的密度。

注意：这里只控制 `general/tool`，不再控制 `preference/procedural`：

```python
TOPIC_COUNTS = {
    "general_count": 1,
    "tool_count": 1,
}
```

建议理解为：

- `general_count`: 闲聊 / 生活信息类话题
- `tool_count`: 工具调用类话题

### 4.2 `preference/procedural` 现在看哪里

如果你想控制 pref/proc 覆盖，不要再改 `topic.py`，而是看：

- [`miletalk/configs/pipeline.py`](../miletalk/configs/pipeline.py) 里的 `PACKAGE_TARGETS`
- [`miletalk/configs/pipeline.py`](../miletalk/configs/pipeline.py) 里的 `SCRIPT_PRODUCER_MAX_LOOKAHEAD`

含义：

- `PACKAGE_TARGETS`: 控制 recall / update / verify 这几类 package 目标覆盖次数
- `SCRIPT_PRODUCER_MAX_LOOKAHEAD`: 限制 producer 最多领先多少个未完成脚本，降低 update / verify 提前生成时 truth 还没落盘的风险

---

## 5. LLM 配置

配置文件：[`miletalk/configs/llm.py#L11-L76`](../miletalk/configs/llm.py)

### 5.1 `AGENT_MODELS`

该表定义每个 agent 使用哪个 provider：

- `user`
- `assistant`
- `director`
- `screenwriter`
- `manager`
- `recaller`
- `reviewer`
- `world_knowledge`
- `session_quality`
- 等

### 5.2 reviewer 的特殊要求

`reviewer` 需要稳定输出结构化 JSON，因此：

- 不要随便把 `reviewer` 换成一个不稳定的 provider
- 文档里已有注释：[`miletalk/configs/llm.py#L22`](../miletalk/configs/llm.py) 标明 `reviewer` 需要支持 `response_format: json_object`

### 5.3 温度建议

通常不建议大改现有温度，除非你在做明确实验：

- `reviewer`: 低温，保证稳定
- `director`: 低温，保证阶段判断一致
- `user` / `screenwriter`: 可以稍高，增加自然性

### 5.4 常见坑

如果你没有统一 provider key，却直接改了 `AGENT_MODELS`，full run 很容易中途失败。

所以在改 `llm.py` 前，请先确认 `.env` 中对应 provider 的 key 都有效。

---

## 6. Assistant 配置

配置文件：[`miletalk/configs/assistant.py#L15-L112`](../miletalk/configs/assistant.py)

当前内置 assistant：

- `carmenta`
- `mem0`
- `rag`
- `letta`
- `fullcontext`

### 6.1 推荐运行方式

推荐使用 CLI：

```bash
python scripts/run_pipeline.py --assistant-type carmenta
python scripts/run_pipeline.py --assistant-type mem0
python scripts/run_pipeline.py --assistant-type rag
```

不要为了单次实验去改：

```python
ASSISTANT_TYPE = ...
```

### 6.2 为什么推荐 CLI

因为 [`scripts/run_pipeline.py#L53-L71`](../scripts/run_pipeline.py) 在显式指定 `--assistant-type` 时，会自动做运行时隔离：

```text
data/runtime/<assistant>/
```

会分别隔离：

- `memories.json`
- `navigation.json`
- `answers/`

这对 benchmark、多 assistant 对比、并行跑非常重要。

### 6.3 endpoint / timeout

如果你在跑本地服务：

- `mem0`: 默认 `8001`
- `rag`: 默认 `8002`
- `letta`: 默认 `8003`
- `fullcontext`: 默认 `8004`

如果服务地址不对，优先改这里，而不是改 adapter 内部代码。

---

## 7. 环境变量

### 7.1 当前支持的主要环境变量

| 环境变量 | 作用 |
| --- | --- |
| `MILETALK_ASSISTANT_TYPE` | 覆盖默认 assistant 类型 | [`miletalk/configs/assistant.py#L15`](../miletalk/configs/assistant.py) |
| `MILETALK_LANGUAGE` | 切换 `zh` / `en` 提示词 | [`miletalk/configs/language.py#L8`](../miletalk/configs/language.py) |
| `MILETALK_TOKEN_TRACKING` | 默认开启；设 `0` 可关闭 | [`miletalk/utils/token_tracker.py#L508-L510`](../miletalk/utils/token_tracker.py) |
| `MILETALK_PROFILING` | 设 `1` 开启 profiling | [`miletalk/utils/profiler.py#L284-L286`](../miletalk/utils/profiler.py) |
| `RAG_EMBEDDING_BACKEND` | RAG embedding backend | [`miletalk/configs/assistant.py#L35-L42`](../miletalk/configs/assistant.py) |
| `RAG_RETRIEVAL_MODE` | dense / sparse / hybrid | [`miletalk/configs/assistant.py#L35-L42`](../miletalk/configs/assistant.py) |
| `RAG_CHUNK_STRATEGY` | turn / session / fixed_token | [`miletalk/configs/assistant.py#L35-L42`](../miletalk/configs/assistant.py) |
| `RAG_CHUNK_SIZE` | fixed token chunk size | [`miletalk/configs/assistant.py#L35-L42`](../miletalk/configs/assistant.py) |
| `RAG_CHUNK_OVERLAP` | fixed token overlap | [`miletalk/configs/assistant.py#L35-L42`](../miletalk/configs/assistant.py) |
| `RAG_TOP_K` | retrieval top-k | [`miletalk/configs/assistant.py#L35-L42`](../miletalk/configs/assistant.py) |
| `RAG_PERSIST_DIR` | RAG 索引目录 | [`miletalk/configs/assistant.py#L35-L42`](../miletalk/configs/assistant.py) |

### 7.2 当前**不支持**的环境变量

下面这个名字容易被误以为可用，但当前代码并没有读取：

- `MILETALK_PROFILE`

如果你想切 profile，目前还是要改：

- [`miletalk/configs/pipeline.py#L17`](../miletalk/configs/pipeline.py)

---

## 8. 输出与运行开关

### 8.1 Token Tracking

默认开启。判断逻辑：[`miletalk/utils/token_tracker.py#L508-L510`](../miletalk/utils/token_tracker.py)

```bash
MILETALK_TOKEN_TRACKING=0 python scripts/run_pipeline.py
```

上面这条命令是**关闭** token tracking。

### 8.2 Profiling

默认关闭。判断逻辑：[`miletalk/utils/profiler.py#L284-L286`](../miletalk/utils/profiler.py)

```bash
MILETALK_PROFILING=1 python scripts/run_pipeline.py
```

### 8.3 Checkpoint

长跑 benchmark 建议保留：

- `ENABLE_CHECKPOINT = True` → [`miletalk/configs/pipeline.py#L103`](../miletalk/configs/pipeline.py)
- `CHECKPOINT_INTERVAL = 1` → [`miletalk/configs/pipeline.py#L104`](../miletalk/configs/pipeline.py)

因为：

- 一旦中途失败，可以直接 rewind / resume
- benchmark 跑数成本高，checkpoint 很值

---

## 9. 常见配置陷阱

### 9.1 `production` 不等于“最终 benchmark 最佳配置”

它只是当前默认正式配置，不一定适合每次迭代后的能力覆盖结构。

现在由于：

- 增加了 procedural recall package
- 增加了 update / verify package

所以 `20` 组已经有点偏紧。

### 9.2 不要再试图用 `TOPIC_COUNTS` 驱动 pref/proc 生命周期

现在 `TOPIC_COUNTS` 只负责 `general/tool`。

如果你的目标是调 pref/proc 覆盖，应该改：

- `PACKAGE_TARGETS`

而不是再去寻找已经被删除的 `preference_count` / `procedural_count` / `RECALL_PRIORITY_PROBABILITY`。

### 9.3 只改 `ASSISTANT_TYPE` 默认值，不会得到运行时隔离

只有 CLI `--assistant-type` 才会自动切到：

```text
data/runtime/<assistant>/
```

### 9.4 改 reviewer provider 要非常谨慎

`reviewer` 是整个 benchmark 结果可信性的关键一环。  
如果换成不稳定模型，最先坏掉的通常不是对话生成，而是 JSON 评审输出。

---

## 10. 推荐命令

### 10.1 全量 benchmark 模拟

```bash
python scripts/run_pipeline.py --assistant-type carmenta
```

### 10.2 带 profiling 的全量 benchmark 模拟

```bash
MILETALK_PROFILING=1 python scripts/run_pipeline.py --assistant-type carmenta
```

### 10.3 英文模式

```bash
MILETALK_LANGUAGE=en python scripts/run_pipeline.py --assistant-type carmenta
```

### 10.4 关闭 token tracking

```bash
MILETALK_TOKEN_TRACKING=0 python scripts/run_pipeline.py --assistant-type carmenta
```

### 10.5 Bad Case 重放

```bash
python scripts/run_pipeline.py --checkpoint output/<timestamp>/checkpoint.json --rewind 5 3
```

---

## 11. 推荐决策总结

如果你只是问“现在要模拟 benchmark，全量运行前我最该改哪几个参数”，答案是：

1. 基于 `production`
2. 将 `NUMBER_OF_GROUPS` 提到 `28` 或 `30`
3. 按覆盖目标调整 `PACKAGE_TARGETS`
4. 用 CLI 指定 `--assistant-type`
5. 确认 `.env` 里对应 provider key 齐全

如果你只是做快速功能验收，则保留 `test` profile 即可。
