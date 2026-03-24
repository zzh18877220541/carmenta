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

## 3. TopicType（当前 canonical runtime 类型）

当前 `TopicType` 只保留基础 runtime 类型，不再把 recall/update 作为独立 canonical type：

| TopicType | 数据来源 |
|-----------|---------|
| `general` | `topics.yaml` |
| `tool_call` | `miletalk/registry.py` 运行时生成的 `TOOL_TOPICS` |
| `preference` | `preference_topic.yaml` |
| `procedural` | `procedural_topic.yaml` |
| `schedule` | `scenarios.yaml` → `pre_memories` |
| `navigation` | 运行时生成 |
| `avoidance` | planner / allocator 运行时生成 |
| `reasoning` | planner / allocator 运行时生成 |

补充：

- `pref_recall_*`、`proc_recall_*` 仍是 authoring 层的重要 ID，但不是独立的 canonical `TopicType`
- runtime recall mapping 以 `registry.py` 提取出的 chain blueprints 为准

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

## 6. Capability 映射（当前 scoring 口径）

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

## 7. BenchmarkAuditor 覆盖桶

审阅 `coverage_targets.yaml` 时，不要只看“有没有填值”，还要看 key 是否与当前 auditor 逻辑兼容。

### 7.1 capability_targets

当前常见 key：

- `memory`
- `preference`
- `procedural`
- `avoidance`
- `navigation`
- `reasoning`

### 7.2 lifecycle_targets

当前常见 key：

- `setup`
- `recall`
- `update`
- `verify`

### 7.3 case_type_targets

这里是 **auditor bucket**，不必与 `TestCaseType` 一一同名。
审阅时应对照 `miletalk/evaluation/benchmark/auditor.py` 的 `_spec_to_case_type()` 当前实现。

如果 `coverage_targets.yaml` 使用了代码里不会产出的 key，应标记为 Warning。

---

## 8. 当前仓库事实提醒

- `tool_call` 话题是运行时生成，不在 `topics.yaml`
- `avoidance` / `reasoning` 已是 planner-driven，不要求存在专属 scenario
- 冻结 workload 的主真相是 `test_chains + answer_specs`
- post-update 检查点在脚本层仍可能表现为 `*_recall` 前缀；verify 语义以 `verify_mode` / spec 引用为准
- 新 bundle 不应再产出 legacy 前缀或 legacy workload 字段

---

## 9. 数据文件位置速查

| 文件 | 内容 |
|------|------|
| `data/scenarios.yaml` | 场景定义（含 pre_memories） |
| `data/conditions.yaml` | 额外上下文条件 |
| `data/topics.yaml` | general 话题 |
| `data/preference_topic.yaml` | 偏好话题 authoring 源（setup + linked recall IDs） |
| `data/procedural_topic.yaml` | 程序性话题 authoring 源（setup + linked explicit/implicit IDs） |
| `data/schedules.json` | 具体日程记录 |
| `data/schedule_answer_pool.yaml` | 日程答案候选池 |
| `data/benchmark/profiles.yaml` | benchmark 用户画像 |
| `data/benchmark/preference_answers.yaml` | 偏好 canonical 答案 |
| `data/benchmark/procedural_answers.yaml` | 程序性 canonical 答案 |
| `data/benchmark/schedule_answer_overrides.yaml` | 日程答案覆盖 |
| `data/benchmark/coverage_targets.yaml` | 覆盖率最低目标 |
| `miletalk/registry.py` | YAML → domain topics / compilation specs / chain blueprints / tool topics |
| `miletalk/evaluation/workload.py` | `WorkloadBundle` V2 顶层契约 |
| `miletalk/evaluation/benchmark/auditor.py` | 当前 hard validation 与 coverage 口径 |
