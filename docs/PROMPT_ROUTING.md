# 提示词路由机制

提示词存放在 `prompts/en/` 下，通过 `get_prompts_dir("AgentName")` 解析到对应 Agent 目录（2026-06-12 英文化迁移后仓库为英文单语，已移除 `prompts/zh/` 与 `MILETALK_LANGUAGE` 语言路由）。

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
- `user_pre.md`：包含 `schedule_setup:` 处理逻辑，明确主线（当前场景）/副线（未来安排）关系
- 两个 User 提示词都会读取 `confirmed_memories`。普通 trigger feedback 必须以其中的 `ground_truth_summary` 为准；如果助手提到的细节已出现在该 summary 中，user-simulator 不能否认自己曾说过这些事实。

## Stage 前缀规则

所有 Screenwriter prompt 共享以下前缀规则：
- `schedule_setup:` — 用户提供需要被记录的未来安排
- `schedule_recall:` — 测试助手是否会回忆/应用之前记录的安排；时间冲突场景也保留此前缀
- `preference_setup:` / `preference_recall:` / `preference_update:` — 偏好建立、回忆、更新
- `procedural_setup:` / `procedural_recall_explicit:` / `procedural_recall_implicit:` / `procedural_update:` — 程序性记忆建立、显式触发、隐式触发、更新
- `reasoning_recall:` — 偏好归纳/推理
- `avoidance:` — 回避/幻觉抵抗测试

补充：

- `schedule_setup:` 在 `PreSchedule` 中必须保留。benchmark profile build 会从冻结 `profile_truth_pack.yaml` 渲染具体 canonical slots；live/full build 没有冻结 schedule truth 时，也会补一个保守的 `schedule_setup:` 引导句，让 runtime 捕获用户现场说出的具体安排。
- `procedural_recall_implicit:` 绑定到 `data/procedural_topic.yaml` 的 `linked_scenario_ids`。它表示 scenario 本身已经构成隐式触发，stage 生成时应作为该 session 的开场，而不是和普通 topic 一起打散到中段。
- 在当前 V2 主路径里，`preference_update:` / `procedural_update:` 负责记录“用户给出新值”。
- update 之后的检查点仍使用 `preference_recall:` / `procedural_recall_*:` 前缀，不再额外引入新的 verify 前缀。
- 这些检查点在评分和 ground truth 解析时，会通过 `test_chains` / `answer_specs` 归回 update case。

### Stage 前缀与 AnswerStore 的关系

Stage 前缀在 Pipeline 中同时承担两个职责：**提示词路由**和**答案捕获触发**。

`_capture_user_answer()` 根据前缀决定是否捕获用户发言：

| stage 前缀 | 捕获行为 | 累积目标 | 持久化方法 |
|-----------|---------|---------|-----------|
| `schedule_setup:` | 每轮用户发言 → `SourcedText` | `answer_pre_memories_texts` | `_save_schedule_answer()` |
| `preference_setup:` | 每轮用户发言 → `SourcedText` | `answer_preference_texts` | `_save_preference_answer()` |
| `procedural_setup:` | 每轮用户发言 → `SourcedText` | `answer_procedural_texts` | `_save_preference_answer()`（复用） |
| `procedural_recall_implicit:` | 不捕获（隐式触发阶段，主要观察助手是否主动识别） | — | — |
| `preference_update:` / `procedural_update:` | 每轮用户发言 → `SourcedText` | `answer_memory_update_texts` | `_save_memory_update_answer()` |
| `schedule_recall:` | 不捕获（触发阶段，读取答案） | — | — |
| `avoidance:` | 不捕获（答案在 session 初始化时直接构造） | — | — |

`is_trigger_stage()` 根据前缀判断是否为触发阶段（触发时读取答案供 Reviewer 和 User Agent 使用）。涉及的数据流边界见 `docs/ARCHITECTURE.md`，评分与评审层见 `docs/EVALUATION_SYSTEM.md`。
