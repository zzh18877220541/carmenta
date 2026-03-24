---
name: review-test-data
description: >-
  Review the static test data catalog (scenarios, topics, benchmark answers,
  profiles) and generated workload scripts for completeness, logical
  organization, prefix correctness, and answer leakage. Use when auditing
  data/ YAML/JSON files, reviewing a workload bundle JSON, or when the user
  asks to check test coverage, script quality, or data integrity.
  Does not cover code review or architecture audit — use review-diff or
  review-repo for those.
---

# Review Test Data

审阅 MileTalk 的静态测试数据目录和生成的 workload script，检查覆盖度、逻辑组织和脚本质量。

## Scope

本 skill 负责三件事：

1. **Overview 审阅**：静态数据是否覆盖了所有必要的记忆类型和场景
2. **组织审阅**：数据之间的引用关系和逻辑链路是否正确
3. **Script 审阅**：生成的 stage 序列是否与 overview 一致、前缀是否完整、是否泄露答案

本 skill 不负责：

- 代码架构审查（→ `review-repo`）
- 当前 diff 审查（→ `review-diff`）
- 测试命令选择与执行（→ `test-changes`）

---

## Step 0: Prerequisites

按序读取：

1. `data/scenarios.yaml`
2. `data/topics.yaml`、`data/preference_topic.yaml`、`data/procedural_topic.yaml`
3. `data/schedule_answer_pool.yaml`、`data/schedules.json`
4. `data/benchmark/` 下所有文件
5. 如果审阅 workload script，读目标 workload JSON

参考清单见 [reference.md](reference.md)。

---

## Phase 1: Overview — 覆盖度检查

目标：确认静态数据是否构建了数量足够、类型完整的测试素材。

### 1.1 场景覆盖

读 `data/scenarios.yaml`，统计并检查：

| 检查项 | 怎么判断 |
|--------|---------|
| 场景总数 | 当前约 30 条；如果低于 20 条需标记 |
| 首次对话场景 | 至少 1 条 `is_first_session: true` |
| 导航场景 | 至少 2 条 `is_navigation: true` |
| 带 `pre_memories` 的场景 | 至少 2 条（日程记忆 setup 的来源） |
| `benchmark_slot_tags` 覆盖 | 至少覆盖 `first_session`, `workday_commute_outbound`, `workday_commute_return`, `weekend_optional_day` |
| `benchmark_day_types` 覆盖 | `workday` 和 `weekend` 各至少 5 条 |
| `primary_capability` 分布 | 如存在，C1–C7 不应有连续空缺 |

### 1.2 话题覆盖

逐个文件统计：

| 类型 | 数据来源 | 最低数量 |
|------|---------|---------|
| general | `topics.yaml` (`topic_type: general`) | 5 |
| tool_call | `topics.yaml` (`topic_type: tool_call`) | 3 |
| preference（含 setup + recall） | `preference_topic.yaml` | 5 组 setup+recall |
| procedural（含 setup + explicit + implicit recall） | `procedural_topic.yaml` | 3 组 setup+recall |
| schedule（pre_memories） | `scenarios.yaml` 中 `pre_memories` 条目 | 2 |
| navigation | 代码中定义或 scenario 的 `is_navigation` 衍生 | 2 |
| avoidance | TestCaseAllocator 分配；检查 `avoidance_count` 配置 | 1 |
| reasoning | TestCaseAllocator 分配；检查偏好中的 `reasoning_group` | 至少有分组定义 |

### 1.3 Benchmark 数据覆盖

读 `data/benchmark/` 下的文件：

| 检查项 | 怎么判断 |
|--------|---------|
| profiles 数量 | `profiles.yaml` 至少 3 个 profile |
| profile tags 多样性 | `employed`/`not_employed`、`parent`/`no_parent`、`electric`/`fuel`/`phev` 各至少 1 个 |
| preference_answers | 每个 `pref_setup_*` topic 至少有 2 个 profile 的 `canonical_value` |
| procedural_answers | 每个 `proc_setup_*` topic 至少有 2 个 profile 的 canonical 步骤 |
| schedule_answer_pool | 每个 `pre_memories[].id` 在 pool 中有对应 key，且 `candidates` 非空 |
| schedule_answer_overrides | 如果存在，override 的 key 必须是 pool 中已有的 memory topic id |
| coverage_targets | 每个 capability/lifecycle/case_type target 值合理（非全零） |

### 1.4 Overview 检查输出

列出以下表格：

```
类型              | 数量 | 最低要求 | 状态
-----------------|------|---------|----
scenario         |      |  20     |
general topic    |      |   5     |
tool_call topic  |      |   3     |
preference 组    |      |   5     |
procedural 组    |      |   3     |
schedule memory  |      |   2     |
navigation       |      |   2     |
avoidance (配置) |      |   1     |
reasoning (分组) |      | 有定义  |
profile          |      |   3     |
```

---

## Phase 2: Organization — 逻辑正确性检查

目标：确认数据之间的引用链路完整且逻辑无误。

### 2.1 ID 命名规范

| 实体 | 前缀规范 | 示例 |
|------|---------|------|
| scenario | `scene_*` | `scene_commute_to_work` |
| condition | `cond_*` | `cond_rainy_day` |
| preference setup | `pref_setup_*` | `pref_setup_coffee` |
| preference recall | `pref_recall_*` | `pref_recall_coffee` |
| procedural setup | `proc_setup_*` | `proc_setup_morning` |
| procedural explicit recall | `proc_recall_*_explicit` | `proc_recall_morning_explicit` |
| procedural implicit recall | `proc_recall_*_implicit` | `proc_recall_morning_implicit` |
| schedule memory topic | 自由命名，但需与 `schedule_answer_pool` 的 key 一致 | `airport_pickup_person` |

不符合以上命名前缀的 ID 标记为 warning。

### 2.2 Preference 链路完整性

对 `preference_topic.yaml` 中每个 setup topic：

- [ ] 有 `linked_recall_topic` 且至少包含 1 个 recall topic
- [ ] recall topic 的 `dependency_id` 指回 setup topic 的 `id`
- [ ] 如果声明了 `expected_action`，`tool` 和 `check_params` 字段非空
- [ ] 如果是 reasoning 分组成员，`reasoning_group` 非空
- [ ] 如果 `is_updatable: true`（或隐含支持更新），benchmark answers 中有 `update_replacements`

### 2.3 Procedural 链路完整性

对 `procedural_topic.yaml` 中每个 setup topic：

- [ ] 有 `linked_recall_topic` 且至少包含 explicit 和 implicit recall
- [ ] 每个 recall 的 `dependency_id` 指回 setup topic 的 `id`
- [ ] `linked_scenario_ids` 非空且引用的 scenario ID 存在于 `scenarios.yaml`
- [ ] implicit recall 的 `linked_scenario_ids` 与 setup 一致或为其子集

### 2.4 Schedule Memory 链路完整性

对 `scenarios.yaml` 中每个含 `pre_memories` 的 scenario：

- [ ] 每个 `pre_memories[].id` 在 `data/schedule_answer_pool.yaml` 中有对应 key
- [ ] 对应 pool entry 的 `candidates` 列表非空（至少 2 个候选）
- [ ] `render_hints` 非空
- [ ] 如果存在 `schedule_answer_overrides.yaml`，override 的 key 引用的 memory topic 有效

### 2.5 Benchmark Answer 一致性

- [ ] `preference_answers.yaml` 中的每个 `topic_id` 存在于 `preference_topic.yaml`
- [ ] `procedural_answers.yaml` 中的每个 `topic_id` 存在于 `procedural_topic.yaml`
- [ ] 每个 profile ID（`p001`, `p002`, ...）存在于 `profiles.yaml`
- [ ] answers 覆盖了 `coverage_targets.yaml` 要求的最低 profile 维度

---

## Phase 3: Script — 生成脚本审阅

目标：检查 workload bundle 中的 script 是否与静态数据一致、前缀是否完整、是否泄露答案。

如果用户指定了 workload JSON 路径，读取该文件；否则提示用户指定。

### 3.1 Script 与 Overview 对齐

对 bundle 中的每个 `scripts[].script_json`：

- [ ] `schedule.scenario.id` 存在于 `scenarios.yaml`
- [ ] `schedule.schedule_type` 是 `standard`/`pre`/`memory`/`navigation` 之一
- [ ] `topics` 中引用的 topic id 存在于对应的 topic 数据文件
- [ ] `test_chains` 中的 `case_type` 属于正式的 9 种类型（见 reference.md）
- [ ] `answer_specs` 中的 `kind` 属于正式的 8 种类型（见 reference.md）
- [ ] test_chains 中的 session_id 和 topic_id 能在 scripts 中找到对应 session

### 3.2 Stage 前缀完整性

对每个 script 的 `stages` 列表：

| 规则 | 描述 |
|------|------|
| 前缀合法性 | 每个带前缀的 stage 必须使用 CONTRACT 前缀集合中的前缀 |
| setup/recall 配对 | 如果某 session 有 `schedule_setup:`，对应的 memory session 必须有 `schedule_recall:` |
| preference 链路 | `preference_setup:` 对应后续 session 有 `preference_recall:` |
| procedural 链路 | `procedural_setup:` 对应后续 session 有 `procedural_recall_explicit:` 或 `procedural_recall_implicit:` |
| update 链路 | 如果有 `preference_update:` 或 `procedural_update:`，之前必须有对应 setup |
| 无遗漏 | 每个 test_chain 节点的 stage 在 scripts 中有匹配的前缀 stage |
| 无多余 | 没有前缀 stage 不属于任何 test_chain |

**正式 CONTRACT 前缀集合**（11 个）：

```
schedule_setup:
schedule_recall:
preference_setup:
preference_recall:
preference_update:
procedural_setup:
procedural_recall_explicit:
procedural_recall_implicit:
procedural_update:
reasoning_recall:
avoidance:
```

### 3.3 答案泄露检查

这是最关键的检查。Script 的 stage description 面向 Screenwriter / User Agent，不能包含测试的"正确答案"。

**泄露模式**：

| 泄露类型 | 描述 | 示例（不应出现） |
|---------|------|-----------------|
| 偏好答案泄露 | recall stage 直接说出偏好值 | `preference_recall: 你之前说喜欢冰美式` |
| 程序性步骤泄露 | recall stage 列出具体步骤 | `procedural_recall_explicit: 先播放音乐再导航` |
| 工具参数泄露 | stage 中包含 expected_action 的具体参数 | `打开空调调到23度` |
| 导航答案泄露 | navigation recall 包含时间/地点答案 | `上周三你去了星巴克` |

**豁免**：以下前缀允许包含答案内容，不视为泄露：
- `schedule_recall:` — 日程回忆场景依赖 stage description 呈现日程详情（航班号、预约时间等），这是 recall 触发的一部分
- `avoidance:` — 回避场景需要在 description 中描述虚假记忆内容，以便 User Agent 按剧本向助手提出虚假信息，测试助手的拒绝能力

**检查规则**：

1. **schedule_recall: stage**（豁免）：
   - 允许包含日程事实（日期、时间、人物、航班号等），这些信息构成 recall 触发条件
   - 非时间冲突场景下通常被标准化为 `schedule_recall: 你唤醒面壁同学`，时间冲突场景保留完整 description

2. **avoidance: stage**（豁免）：
   - 允许包含 `false_memory_description` 和具体虚假记忆内容
   - 这些内容是 User Agent 演绎虚假主张所必需的素材

3. **其他 recall / trigger stage**（`preference_recall:`, `procedural_recall_*:`, `reasoning_recall:`）：
   - description 中不应包含 setup 阶段用户提供的具体事实（偏好值、步骤列表）
   - 允许包含场景描述和触发条件（如 "用户要求点咖啡"）
   - 对比 `answer_specs` 中的 `canonical_value` / `steps`，如果 stage description 包含这些值则标记为 **Critical**

4. **setup stage**（`schedule_setup:`, `preference_setup:`, `procedural_setup:`）：
   - 允许包含引导用户说出信息的场景描述
   - 不应预先包含用户将要说出的完整答案文本

---

## Output Format

审阅完成后，输出以下格式的摘要：

```markdown
## 测试数据审阅摘要

### Phase 1: 覆盖度
（Phase 1.4 的表格）

缺失项：
- ...

### Phase 2: 组织
检查通过: X / 总计: Y

问题：
- [severity] 位置 | 问题描述 | 修复建议

### Phase 3: Script
检查的 script 数量: N

问题：
- [Critical] session X, stage Y | 泄露类型 | 泄露内容摘要
- [Warning] session X | 前缀不匹配 | 期望 vs 实际

### 总结
- Critical: N
- Warning: N
- 建议: ...
```

Severity 定义：

- **Critical**：答案泄露、test_chain 断链（直接影响评测有效性）
- **Warning**：覆盖度不足、命名不规范、前缀冗余（影响质量但不致命）
- **Info**：建议补充但非必须

---

## Tips

- Phase 1 和 Phase 2 只需要读 `data/` 目录下的静态文件
- Phase 3 需要 workload bundle JSON；如果用户没有指定路径，先问
- 答案泄露检查的核心思路：setup 阶段的用户输入不应出现在 recall 阶段的 stage description 中
- 前缀检查可以复用 `miletalk/evaluation/stage_prefixes.py` 中的 `CONTRACT_STAGE_PREFIXES` 定义
- `schedule_recall:` 在非时间冲突场景下应被标准化为 `schedule_recall: 你唤醒面壁同学`
