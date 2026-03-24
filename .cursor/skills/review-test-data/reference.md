# Review Test Data — Reference

本文件供 `SKILL.md` 引用，列出审阅时需要对照的类型清单。

---

## 1. TestCaseType（9 种正式评测用例类型）

| TestCaseType | 含义 | 对应能力 |
|-------------|------|---------|
| `schedule_recall` | 日程/事件回忆 | C1 |
| `preference_recall` | 偏好回忆 | C1 |
| `procedural_recall_explicit` | 程序性记忆显式触发 | C5 |
| `procedural_recall_implicit` | 程序性记忆隐式触发 | C5 |
| `preference_update` | 偏好更新后使用 | C3 |
| `procedural_update` | 程序性记忆更新后使用 | C3 |
| `avoidance` | 拒绝编造虚假记忆 | C7 |
| `reasoning` | 多偏好归纳推理 | C4 |
| `navigation_recall` | 导航历史回忆 | C2 |

---

## 2. CompiledAnswerSpec.kind（8 种答案规格类型）

| kind | 覆盖场景 |
|------|---------|
| `schedule` | 日程回忆 |
| `preference` | 偏好 setup 或 recall |
| `procedural` | 程序性 setup 或 recall |
| `memory_update` | 偏好或程序性更新 |
| `memory_verify` | 更新后验证 |
| `avoidance` | 虚假记忆 + 期望行为 |
| `reasoning` | 偏好组 + 期望超类别 |
| `navigation` | 导航回忆字段 |

---

## 3. TopicType（8 种话题类型）

| TopicType | 数据来源 |
|-----------|---------|
| `general` | `topics.yaml` |
| `tool_call` | `topics.yaml` |
| `preference` | `preference_topic.yaml` |
| `preference_recall` | `preference_topic.yaml` (linked) |
| `procedural` | `procedural_topic.yaml` |
| `procedural_recall_explicit` | `procedural_topic.yaml` (linked) |
| `procedural_recall_implicit` | `procedural_topic.yaml` (linked) |
| `schedule` | `scenarios.yaml` → `pre_memories` |
| `navigation` | 代码中定义 |
| `avoidance` | 运行时分配 |
| `reasoning` | 运行时分配 |

---

## 4. ScheduleType（4 种正式类型）

| ScheduleType | 含义 |
|-------------|------|
| `standard` | 常规会话 |
| `pre` | Setup / 埋设记忆的会话 |
| `memory` | 回忆触发的会话 |
| `navigation` | 导航回忆会话 |

---

## 5. CONTRACT Stage 前缀（11 个正式前缀）

| 前缀 | 捕获答案 | 触发阶段 |
|------|---------|---------|
| `schedule_setup:` | 是 | 否 |
| `schedule_recall:` | 否 | 是 |
| `preference_setup:` | 是 | 否 |
| `preference_recall:` | 是 | 是 |
| `preference_update:` | 是 | 是 |
| `procedural_setup:` | 是 | 否 |
| `procedural_recall_explicit:` | 否 | 是 |
| `procedural_recall_implicit:` | 否 | 是 |
| `procedural_update:` | 是 | 是 |
| `reasoning_recall:` | 否 | 是 |
| `avoidance:` | 否 | 是 |

---

## 6. Capability 映射（C1–C7）

| 能力 | 含义 | 典型 case type |
|------|------|--------------|
| C1 | 精准检索 | schedule_recall, preference_recall |
| C2 | 时间与状态推理 | navigation_recall, 时间冲突 |
| C3 | 更新与版本管理 | preference_update, procedural_update |
| C4 | 归纳与抽象推理 | reasoning |
| C5 | 程序性学习 | procedural_recall_explicit, procedural_recall_implicit |
| C6 | 主动服务 | 主动提醒/建议 |
| C7 | 校准与幻觉抵抗 | avoidance |

---

## 7. 数据文件位置速查

| 文件 | 内容 |
|------|------|
| `data/scenarios.yaml` | 场景定义（含 pre_memories） |
| `data/conditions.yaml` | 额外上下文条件 |
| `data/topics.yaml` | general / tool_call 话题 |
| `data/preference_topic.yaml` | 偏好话题（setup + linked recall） |
| `data/procedural_topic.yaml` | 程序性话题（setup + linked explicit/implicit） |
| `data/schedules.json` | 具体日程记录 |
| `data/schedule_answer_pool.yaml` | 日程答案候选池 |
| `data/benchmark/profiles.yaml` | benchmark 用户画像 |
| `data/benchmark/preference_answers.yaml` | 偏好 canonical 答案 |
| `data/benchmark/procedural_answers.yaml` | 程序性 canonical 答案 |
| `data/benchmark/schedule_answer_overrides.yaml` | 日程答案覆盖 |
| `data/benchmark/coverage_targets.yaml` | 覆盖率最低目标 |
