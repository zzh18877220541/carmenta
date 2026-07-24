# MileTalk 配置指南

本文档只描述当前代码中仍然存在的运行入口、配置文件、环境变量和常用命令。

当前版本以 `scripts/run_all.py`、`scripts/` 下独立脚本和 `miletalk/configs/` 为准。
不再使用 `scripts/run_pipeline.py`、`miletalk/config.py`、`checkpoint`、`rewind` 或 `live-eval`。

---

## 1. 先判断该改哪里

| 目标 | 先看这里 |
| --- | --- |
| 只生成 workload | `python scripts/build_workload.py --profile smoke`；5-session 短测用 `--profile short-test` |
| 基于已有 workload 跑一个助手 | `python scripts/eval_workload.py --workload <path> --assistant-type <type>` |
| 同一 workload 跑多个助手 | `python scripts/batch_eval.py --workload <path> --assistants carmenta,mem0` |
| 生成冻结 benchmark profiles | `python scripts/benchmark_generate_profiles.py --count 10` |
| 用固定 profile 构建 benchmark workload | `python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit` |
| 用冻结 benchmark workload 回放 | `python scripts/benchmark_replay.py --workload <path> --assistant-type mem0` |
| 对 workload 做 benchmark 审计 | `python scripts/benchmark_audit.py --workload <path>` |
| 比较多个 run 结果 | `python scripts/compare_runs.py output/runs/run_a output/runs/run_b` |
| 调 workload 规模、天数、记忆数量 | `miletalk/configs/pipeline.py` |
| 调助手默认类型、端点、超时 | `miletalk/configs/assistant.py`, `miletalk/assistants/registry.py` |
| 调各 agent 使用的 provider / 温度 | `miletalk/configs/llm.py` |
| 调普通 `general/tool` 话题密度 | `miletalk/configs/topic.py` |

---

## 2. 当前运行模型

MileTalk 当前是明显分开的两段式工作流：

1. 先构建 workload：
   - `build-workload`
   - `benchmark-build`
2. 再基于冻结 workload 执行或分析：
   - `eval`
   - `batch-eval`
   - `benchmark-replay`
   - `benchmark-audit`
   - `compare`

这意味着：

- workload 的规模和结构由 `miletalk/configs/pipeline.py` 的 profile 决定。
- run 阶段主要消费已有 `workload.json`，不再在线生成全部内容。
- benchmark 相关流程围绕“固定 profile -> 固定 workload -> 多助手回放”展开。

---

## 3. 配置优先级

### 3.1 Assistant 类型

优先级：

```text
CLI --assistant-type > 环境变量 MILETALK_ASSISTANT_TYPE > miletalk/configs/assistant.py 默认值
```

推荐做法：

- 一次性实验、benchmark 回放、多助手对比时，用 CLI 显式传 `--assistant-type`。
- 只有想改“仓库默认助手”时，才改 `miletalk/configs/assistant.py`。

### 3.2 Workload Profile

优先级：

```text
CLI --profile > miletalk/configs/pipeline.py 中的 WORKLOAD_PROFILE
```

说明：

- `--profile` 只出现在 `build-workload` 和 `benchmark-build`。
- 运行时覆盖会直接把对应 profile 的字段写入当前配置模块。
- 当前代码没有读取 `MILETALK_PROFILE`。

### 3.3 Benchmark 调度布局

`benchmark-build` 额外支持：

```text
CLI --schedule-layout > miletalk/configs/pipeline.py 中的默认值
```

可选值：

- `weekday-template`
- `legacy-flat`

### 3.4 语言与运行开关

这些由环境变量控制：

- `MILETALK_TOKEN_TRACKING`
- `MILETALK_PROFILING`

它们不需要改配置文件即可生效。

---

## 4. 核心配置文件

### 4.1 `miletalk/configs/pipeline.py`

这是当前最重要的配置文件，负责两类事情：

1. 定义构建 workload 的 profile
2. 定义 eval / replay 阶段的运行时限制和固定行为

当前 profile：

- `smoke`
- `short-test`
- `test`
- `production`

建议这样理解：

- `smoke`：3 天游程的快速反馈档，优先覆盖 `preference` / `procedural` / `reasoning` 的 build + audit 主链路；默认不追求 memory / navigation / avoidance 的 coverage-complete。
- `short-test`：固定生成 5 个 session 的短测档，使用 `legacy-flat` 精确控制 session 数，并开启 compact packing，尽量把 schedule / navigation / preference / procedural / avoidance / reasoning 核心 case 塞进同一个极小 workload。
- `test`：比 `smoke` 更广的功能验证档，适合需要更多 session 和 case 分布时使用。
- `production`：正式评测档，保留完整规模。

#### 构建 workload 的关键字段

| 字段 | 作用 |
| --- | --- |
| `DAY_COUNT` | 展开模板时覆盖的自然日数量 |
| `SCHEDULE_LAYOUT` | 调度布局，当前默认是 `weekday-template` |
| `MEMORY_COUNT` | 记忆类 schedule 数量 |
| `NAVIGATION_COUNT` | 导航类 schedule 数量 |
| `MEMORY_GAP_DAY_RANGE` | 记忆前后间隔的天数范围 |
| `WORKDAY_OPTIONAL_RANGE` | 工作日可选 slot 范围 |
| `WEEKEND_OPTIONAL_RANGE` | 周末可选 slot 范围 |
| `CALENDAR_ANCHOR_DATE` | 模板起始日期 |
| `PREFERENCE_COUNT` | 偏好相关 topic 数量 |
| `PROCEDURAL_COUNT` | 程序性相关 topic 数量 |
| `AVOIDANCE_COUNT` | 回避类 topic 数量 |
| `SECOND_ROUND_PREFERENCE` | 第二轮偏好相关数量 |
| `SECOND_ROUND_PROCEDURAL` | 第二轮程序性相关数量 |
| `COMPACT_CASE_PACKING` | 小规模 workload 下是否允许更紧凑地堆叠 case；当前只给 `short-test` 打开 |

#### 只影响 eval / replay 的字段

| 字段 | 作用 |
| --- | --- |
| `NUMBER_OF_GROUPS` | 限制本次执行的 session 数量，`0` 表示跑完整 workload |

补充：`eval_workload.py` / `benchmark_replay.py` 支持 `--max-sessions N`，可在单次命令中覆盖 `NUMBER_OF_GROUPS`，适合调试 replay 生成耗时问题。也支持 `--session-ids 2,5` 只跑指定 session；该模式用于局部调试，不会自动回放前置 session 的记忆状态。

#### 固定行为字段

| 字段 | 作用 |
| --- | --- |
| `MAX_SCENARIO_VALIDATION_RETRIES` | 场景验证最大重试次数 |
| `NAVIGATION_LINK_RANGE` | 导航回忆时间范围（天） |
| `REASONING_SUB_PREF_RANGE` | 偏好推理子偏好数量范围 |
| `CLEAR_MEMORY_ON_EXIT` | 运行结束后是否清理记忆文件 |
| `ENABLE_NAVIGATION_RECORDING` | 是否记录导航历史 |
| `CLEAR_NAVIGATION_ON_EXIT` | 运行结束后是否清理导航记录 |
| `ENABLE_ANSWER_STORE` | 是否启用答案存储 |
| `REVIEW_REASONING_MAX_LENGTH` | Reviewer 推理文本最大长度 |
| `ENABLE_CONSOLE` | 是否输出控制台摘要 |

#### 兼容字段

下面两个字段是兼容别名，不建议再作为主入口理解：

- `SESSION_COUNT`
- `GAP_RANGE`

优先以 `DAY_COUNT` 和 `MEMORY_GAP_DAY_RANGE` 为准。

### 4.2 `miletalk/configs/assistant.py`

负责两件事：

1. 默认 assistant 类型
2. 各远程 assistant 的默认端点、用户 ID 和超时

当前内置类型来自注册表：

- `carmenta`
- `oracle`（显式上界基线，只读取当前 case 的 compiled ground truth）
- `generic_api`
- `mem0`
- `rag`
- `letta`
- `fullcontext`

如果你要改本地服务地址，优先改这里；不要去 adapter 内部硬编码 URL。

### 4.3 `miletalk/configs/llm.py`

负责各 agent 使用的 provider 和 temperature。

最值得注意的是：

- `reviewer` 需要稳定输出结构化 JSON，不要随意换成不稳定 provider。
- 改 `AGENT_MODELS` 之前，先确认 `.env` 中对应 provider 的 key 已经配好。

#### LLM Center 优先通道

`miletalk/llm.py` 会在传统 `API_KEY` / `BASE_URL` / provider 模型环境变量之上，优先尝试 LLM Center：

| 环境变量 | 作用 |
| --- | --- |
| `LLM_CENTER_API_KEY` | LLM Center key。不要写入代码或提交到 git。 |
| `LLM_CENTER_BASE_URL` | LLM Center OpenAI 协议 base URL；默认外网 `https://llm-center.ali.modelbest.cn/llm/v1`。如果只填到 `/llm` 会自动补 `/v1`；如果误填到 `/v1/chat/completions` 会自动剥回 `/v1`。 |
| `LLM_CENTER_USE_INTERNAL` | 设为 `1` / `true` 时使用内网默认地址 `https://llm-center.ali.modelbest.co/llm/v1`。 |
| `LLM_CENTER_MODEL` | LLM Center 默认模型名；未设置时沿用当前 provider 的模型名。 |
| `LLM_CENTER_<PROVIDER>` | 为指定 provider 覆盖 LLM Center 模型名，例如 `LLM_CENTER_DEEPSEEK`。 |
| `LLM_CENTER_DISABLED` | 设为 `1` / `true` 时手动禁用 LLM Center，直接走 fallback。 |
| `LLM_CENTER_STATE_PATH` | 配额熔断状态文件路径；默认 `data/runtime/llm_center_quota_state.json`。 |

fallback 仍使用既有配置：

- `API_KEY`
- `BASE_URL`
- provider 模型变量，如 `DEEPSEEK` / `GEMINI` / `GPT4O_MINI`

如果 LLM Center 返回配额类错误，系统会把 LLM Center 禁用到北京时间次日 00:00，并在禁用期间自动走 fallback。状态文件位于 `data/runtime/`，不会进入 git。

### 4.4 `miletalk/configs/topic.py`

当前只保留两类配置：

- `TOPIC_COUNTS`
- `FIXED_DESTINATIONS`

这里的 `TOPIC_COUNTS` 只影响普通 `general/tool` 话题的密度，不再负责 preference / procedural 生命周期。

### 4.5 `miletalk/configs/language.py` 与 `miletalk/configs/display.py`

- `language.py` 负责中英文提示词切换
- `display.py` 负责控制台显示与 `verbose_scheduler` 开关

### 4.6 `miletalk/configs/paths.py`

这里定义了运行时和输出目录：

- `data/runtime/`
- `output/`
- `prompts/`

如果你在文档里写路径或产物位置，应该先以这里为准。

### 4.7 离线世界沙盒（地图数据）

地图查询走完全离线的合成虚拟城市，零网络、可复现。

数据资产（属于仓库，进 git）：

```text
data/world/
├── lexicons/en_lexicon.yaml          # 英文虚构命名词库（属于世界版本的一部分）
├── bramleigh/ costermere/ aldermere/ veldpost/ marrowden/ pellmont/  # 6 个评测主城（POI ≈ 548 个/城）
└── thornwick/ caldwater/ sedgemoor/ ...                              # 8 个老家城（POI ≈ 222 个/城）
```

每个城市目录有 4 个文件：`world_meta.json`（seed/hash/bbox）、`roads.json`（路网）、`pois.json`（POI 列表）、`anchors.json`（可混淆 POI 对清单）。

**重要**：
- 业务代码只能通过 `miletalk/environment/map/provider.get_map_provider()` 获取地图客户端，禁止直接实例化。
- 没有"高德 API key"这类外部依赖。`AMAP_API_KEY` 在 Phase 6 已从代码中彻底移除。
- 世界数据的 content hash 由 `world_seed + semantic_seed + 生成器版本 + 词库`决定；修改任一会改变 hash。
- 重新生成世界（覆盖现有）：`python scripts/world_build.py --city all --seed 42 --force`

---

## 5. Assistant 运行时隔离

当你在 `eval_workload.py` / `benchmark_replay.py` 中显式传 `--assistant-type`，或在 `batch_eval.py` 中列出助手时，脚本会把运行时数据隔离到：

```text
data/runtime/<assistant>/
```

会被切换的路径包括：

- `memories.json`
- `navigation.json`
- `answers/`

这对下面几类任务尤其重要：

- 多助手回放同一个 workload
- benchmark 对比
- 并行实验

所以：

- 推荐用 CLI 指定本次助手类型
- 不要把“想做一次性隔离运行”误解成“去改默认 `ASSISTANT_TYPE`”

---

## 6. 环境变量

### 6.1 当前支持

| 环境变量 | 作用 |
| --- | --- |
| `MILETALK_ASSISTANT_TYPE` | 覆盖默认 assistant 类型 |
| `MILETALK_TOKEN_TRACKING` | 默认开启；设 `0` 可关闭 |
| `MILETALK_PROFILING` | 设 `1` 开启 profiling |
| `RAG_EMBEDDING_BACKEND` | RAG embedding backend |
| `RAG_RETRIEVAL_MODE` | `dense` / `sparse` / `hybrid` |
| `RAG_CHUNK_STRATEGY` | `turn` / `session` / `fixed_token` |
| `RAG_CHUNK_SIZE` | `fixed_token` 模式的分块大小 |
| `RAG_CHUNK_OVERLAP` | `fixed_token` 模式的重叠大小 |
| `RAG_TOP_K` | 检索 top-k |
| `RAG_PERSIST_DIR` | RAG 索引持久化目录 |

### 6.2 当前不支持

下面这个名字很容易被误以为存在，但当前代码没有读取：

- `MILETALK_PROFILE`

如果你要切 workload profile，请用：

- `python scripts/build_workload.py --profile smoke`
- `python scripts/benchmark_build.py --benchmark-profile p001 --profile production`

---

## 7. 输出目录与产物

### 7.1 Workload 构建产物

`build-workload` 和 `benchmark-build` 默认写到：

```text
output/workloads/<timestamp>/
```

常见文件：

- `workload.json`
- `workload.html`
- `script.log`

### 7.2 Run 产物

`eval`、`batch-eval`、`benchmark-replay` 默认写到：

```text
output/runs/<timestamp>/
```

常见文件：

- `conversation.json`
- `conversation.html`
- `reviews.json`
- `answers.json`
- `user_profile.json`
- `script.log`
- `run_manifest.json`
- `agents/`

---

## 8. 推荐命令

### 8.1 最小 workload 构建

```bash
python scripts/build_workload.py --profile smoke
```

### 8.2 用现有 workload 跑一个助手

```bash
python scripts/eval_workload.py --workload output/workloads/<id>/workload.json --assistant-type carmenta
```

### 8.3 同一 workload 跑多个助手

```bash
python scripts/batch_eval.py --workload output/workloads/<id>/workload.json --assistants carmenta,mem0,rag
```

### 8.4 生成 benchmark profiles

```bash
python scripts/benchmark_generate_profiles.py --count 10
```

### 8.5 构建固定 benchmark workload

```bash
python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit
```

如果需要固定 5 个 session 且尽量覆盖核心记忆类型，把 `--profile smoke` 换成 `--profile short-test`。如果需要更广的 case 分布，把它换成 `--profile test` 或 `--profile production`。

### 8.6 回放 benchmark workload

```bash
python scripts/benchmark_replay.py --workload output/workloads/<id>/workload.json --assistant-type mem0
```

只生成前 2 个 session 做快速回归：

```bash
python scripts/benchmark_replay.py --workload output/workloads/<id>/workload.json --assistant-type mem0 --max-sessions 2
```

只重跑某个指定 session 做局部调试：

```bash
python scripts/benchmark_replay.py --workload output/workloads/<id>/workload.json --assistant-type mem0 --session-ids 2
```

如果只改 scoring / report，可先离线重算旧 run，避免重新生成对话：

```bash
python scripts/benchmark_rescore.py --run output/runs/<id> --output-dir output/runs/<id>/rescore-current
```

### 8.7 比较两个 run

```bash
python scripts/compare_runs.py output/runs/run_a output/runs/run_b
```

---

## 9. 常见坑

### 9.1 `NUMBER_OF_GROUPS` 不是构建 workload 的规模参数

它只限制 eval / replay 阶段最多执行多少个 session。
真正影响 workload 体量的是 `DAY_COUNT`、`MEMORY_COUNT`、`NAVIGATION_COUNT` 等 profile 字段。

### 9.2 `TOPIC_COUNTS` 只影响 `general/tool`

如果你想调普通噪声密度，改 `topic.py`。
如果你想调记忆、导航、回避的整体覆盖，先看 `miletalk/configs/pipeline.py` 的 profile 字段。

### 9.3 改默认 `ASSISTANT_TYPE` 不等于隔离运行时

只有 CLI 显式传助手类型时，评测脚本才会把运行时路径切到 `data/runtime/<assistant>/`。

### 9.4 文档和命令以当前独立脚本为准

旧的聚合入口、checkpoint/rewind/live-eval 流程已删除或停用；当前只使用 `scripts/run_all.py` 和独立脚本。
