# 提示词路由机制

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
- `avoidance:` — 回避/幻觉抵抗测试
