# 提示词路由机制

提示词按语言存放在 `prompts/zh/` 和 `prompts/en/` 下，通过 `get_prompts_dir("AgentName")` 自动按 `MILETALK_LANGUAGE` 环境变量路由到对应语言目录。

以下 Agent 根据 `schedule_type` 使用不同的提示词：

## Screenwriter

| schedule_type | 提示词文件 |
|---------------|-----------|
| standard | `screenwriter_standard.md` |
| pre | `screenwriter_pre.md` |
| memory | `screenwriter_memory.md` |
| navigation | `screenwriter_standard.md`（动态修改 scenario.description） |

## TimeScheduler

| schedule_type | 提示词文件 |
|---------------|-----------|
| standard | `time_scheduler_standard.md` |
| pre | `time_scheduler_pre.md` |
| memory | `time_scheduler_memory.md` |

## User

| schedule_type | 提示词文件 |
|---------------|-----------|
| standard | `user_standard.md` |
| memory | `user_standard.md` |
| navigation | `user_standard.md` |
| pre | `user_pre.md` |

**User 提示词差异**：
- `user_standard.md`：简洁版，只关注当前场景和阶段演绎
- `user_pre.md`：包含 pre_memories 处理逻辑，明确主线（当前场景）/副线（pre_memories）关系

## Stage 前缀规则

所有 Screenwriter prompt 共享以下前缀规则：
- `pre_memories:` — 用户提供前置记忆信息
- `memory_topic:` — 助手主动回忆/确认记忆（时间冲突场景除外）
- `preference:` — 偏好相关（setup 或 recall）
- `procedural:` — 程序性记忆相关（setup 或 recall）
- `procedural_implicit:` — 程序性记忆的隐式触发阶段，用户自然进入场景，不显式提醒流程
- `memory_update:` — 偏好/流程更新阶段，用户自然表达新值或新流程
- `memory_update_verify:` — 更新验证阶段，检查助手是否使用最新生效值
- `avoidance:` — 回避/幻觉抵抗测试

### Stage 前缀与 AnswerStore 的关系

Stage 前缀在 Pipeline 中同时承担两个职责：**提示词路由**和**答案捕获触发**。

`_capture_user_answer()` 根据前缀决定是否捕获用户发言：

| stage 前缀 | 捕获行为 | 累积目标 | 持久化方法 |
|-----------|---------|---------|-----------|
| `pre_memories:` | 每轮用户发言 → `SourcedText` | `answer_pre_memories_texts` | `_save_schedule_answer()` |
| `preference:` + 有 `setup_topic_id` | 每轮用户发言 → `SourcedText` | `answer_preference_texts` | `_save_preference_answer()` |
| `procedural:` + 有 `procedural_setup_topic_id` | 每轮用户发言 → `SourcedText` | `answer_procedural_texts` | `_save_preference_answer()`（复用） |
| `procedural_implicit:` | 不捕获（隐式触发阶段，主要观察助手是否主动识别） | — | — |
| `memory_update:` | 每轮用户发言 → `SourcedText` | `answer_memory_update_texts` | `_save_memory_update_answer()` |
| `memory_update_verify:` | 不捕获（验证阶段，读取 current/past truth） | — | — |
| `memory_topic:` | 不捕获（触发阶段，读取答案） | — | — |
| `avoidance:` | 不捕获（答案在 session 初始化时直接构造） | — | — |

`is_trigger_stage()` 根据前缀判断是否为触发阶段（触发时读取答案供 Reviewer 和 User Agent 使用）。详见 [ARCHITECTURE.md §6.6](ARCHITECTURE.md)。
