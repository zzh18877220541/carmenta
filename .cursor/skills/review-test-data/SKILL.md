---
name: review-test-data
description: >-
  Review MileTalk static test data, benchmark answer banks, and frozen
  workload bundles against the current WorkloadBundle V2, BenchmarkAuditor,
  stage-prefix, and answer-spec contracts. Use when auditing data/ YAML/JSON
  files, reviewing a generated workload bundle, or checking test-data coverage,
  linkage, and answer leakage. Does not cover code review or architecture audit
  — use review-diff or review-repo for those.
---

# Review Test Data

审阅 MileTalk 当前的静态测试数据目录、benchmark answer bank 与冻结 workload bundle，
检查它们是否符合当前的 `WorkloadBundle V2 + BenchmarkAuditor + stage prefix contract`。

## Scope

本 skill 负责四件事：

1. **静态目录审阅**：`data/` 下的场景、条件、话题、schedule pool、benchmark answers、profiles、coverage targets 是否完整且自洽
2. **链路审阅**：authoring YAML、registry 拆分结果、answer bank、profile tags、`topic.requires` 等引用关系是否闭合
3. **Bundle 契约审阅**：`workload.json` 是否符合当前 `WorkloadBundle` V2 形状，`test_chains` 与 `answer_specs` 是否对齐
4. **Script 审阅**：stage 前缀、topic 来源、trigger 语义与答案泄露是否符合当前主路径

本 skill 不负责：

- 代码架构审查（→ `review-repo`）
- 当前 diff 审查（→ `review-diff`）
- 测试命令选择与执行（→ `test-changes`）

## 当前仓库事实

使用本 skill 时，必须基于下面这些当前事实，不要沿用旧假设：

- `tool_call` 话题不是 `data/topics.yaml` 里的静态 YAML，而是 `miletalk/registry.py` 从工具注册表动态生成的 `TOOL_TOPICS`
- `avoidance` 与 `reasoning` 已迁为 planner-driven testcase；不要要求 `scenarios.yaml` 里必须存在 `scene_avoidance` 或 `scene_preference_reasoning`
- 冻结 workload 的 canonical truth 是 `WorkloadBundle.test_chains + WorkloadBundle.answer_specs`；不要只审 `scripts[].script_json`
- post-update 检查点在脚本层仍可能使用 `preference_recall:` / `procedural_recall_*:` 前缀；update / verify 语义由 `test_chains`、`answer_specs`、`verify_mode` 决定，不再依赖单独的 verify 前缀
- `conditions.yaml` 也是 benchmark 静态数据的一部分，weekday-template 调度会消费它
- `BenchmarkAuditor` 已经定义了当前的 hard validation 与 coverage 口径；人工审阅应扩展它，而不是无视它

参考清单见 [reference.md](reference.md)。

---

## Step 0: Prerequisites

按序读取：

1. `data/scenarios.yaml`
2. `data/conditions.yaml`
3. `data/topics.yaml`
4. `data/preference_topic.yaml`
5. `data/procedural_topic.yaml`
6. `data/schedule_answer_pool.yaml`
7. `data/benchmark/` 下所有文件
8. 可选：`data/schedules.json`
9. 如果审 workload：读目标 `workload.json`
10. 如果存在：读同目录下的 `auditor_report.json`、`auditor_report.md`、`script.log`

同时参考当前契约实现：

- `miletalk/registry.py`
- `miletalk/evaluation/workload.py`
- `miletalk/evaluation/stage_prefixes.py`
- `miletalk/core/testchain_types.py`
- `miletalk/evaluation/testchain/answer_specs.py`
- `miletalk/evaluation/benchmark/auditor.py`
- `tests/evaluation/test_benchmark_answer_bank.py`
- `tests/evaluation/test_benchmark_auditor.py`
- `tests/evaluation/test_workload_bundle.py`
- `tests/evaluation/test_compiled_workload.py`
- `tests/core/test_prompt_contracts.py`

如果用户只让你审静态数据，可以只做 Phase 1 和 Phase 2。
如果用户让你审 bundle / output 目录，必须继续做 Phase 3 和 Phase 4。

---

## Phase 1: Static Catalog — 覆盖度与素材面

目标：确认静态目录是否提供了足够、合理、与当前系统对齐的测试素材。

### 1.1 场景与条件覆盖

读 `data/scenarios.yaml` 与 `data/conditions.yaml`，检查：

| 检查项 | 怎么判断 |
|--------|---------|
| 场景总数 | 当前约 30 条；低于 20 条记为 Warning |
| 首次对话场景 | 至少 1 条 `is_first_session: true` |
| 导航入口场景 | 至少 1 条 `is_navigation: true`；不要要求 2 条 |
| 带 `pre_memories` 的场景 | 至少 2 条；它们是 schedule truth 的 authoring 来源 |
| `benchmark_slot_tags` 覆盖 | 至少覆盖 `first_session`, `workday_commute_outbound`, `workday_commute_return`, `weekend_optional_day` |
| `benchmark_day_types` 覆盖 | `workday` 和 `weekend` 各至少 5 条 |
| `benchmark_time_buckets` 覆盖 | `morning` / `day` / `evening` / `night` 尽量都有 |
| `primary_capability` | 若有显式声明，应与当前能力口径兼容；不要要求所有场景都填 |
| conditions 数量 | 至少存在一组可被 weekday-template 消费的条件，不应完全缺失 |
| conditions 分类 | 至少覆盖若干常见维度，如 `weather` / `traffic` / `vehicle` / `occupant` |

注意：

- 不要把 absence of `scene_avoidance` / `scene_preference_reasoning` 视为问题
- `navigation` 覆盖要结合 bundle / capability target 看，不只看 scenario 数量

### 1.2 话题覆盖

按当前源码口径统计：

| 类型 | 数据来源 | 最低要求 |
|------|---------|---------|
| general | `topics.yaml` (`topic_type: general`) | 5 |
| tool_call | `miletalk/registry.py` 的 `TOOL_TOPICS` | 3 |
| preference setup | `preference_topic.yaml` | 5 |
| preference reasoning group | `preference_topic.yaml` 的 `reasoning_group` | 至少 1 组 |
| procedural setup | `procedural_topic.yaml` | 3 |
| schedule memory | `scenarios.yaml > pre_memories` | 2 |
| navigation | `scene_navigation_recall` + bundle capability 覆盖 | 至少 1 条入口 |
| avoidance | planner / allocator 配置支持即可，不要求静态 YAML 定义 |
| reasoning | planner / allocator 配置支持即可，不要求独立 scenario |

注意：

- 不要要求 `topics.yaml` 出现 `tool_call`
- 不要把 linked recall 子话题数量直接等同于 runtime `TopicType` 数量；当前 canonical `TopicType` 只有基础类型

### 1.3 Benchmark answers / profiles / targets

读 `data/benchmark/`，检查：

| 检查项 | 怎么判断 |
|--------|---------|
| profiles 数量 | `profiles.yaml` 至少 3 个 profile |
| profile tags 多样性 | `employed` / `not_employed`、`parent` / `no_parent`、`electric` / `fuel` / `phev` 尽量都有 |
| profile tags 自洽 | tag 应与 `infer_tags_from_profile`、`car_model`、child 信息一致 |
| preference_answers | answer topic id 必须能映射回 setup topic 或 reasoning topic |
| procedural_answers | answer topic id 必须能映射回 setup topic |
| profile IDs | answer bank 中引用的 profile id 必须存在于 `profiles.yaml` |
| `topic.requires` 约束 | benchmark answers 不应给不兼容 profile 填值 |
| `schedule_answer_pool` | 每个 `pre_memories[].id` 都有 pool key，`candidates` 非空，`render_hints` 非空 |
| `schedule_answer_overrides` | key 必须是 pool 中已有的 memory topic id，且同时是有效 `pre_memories` id |
| `coverage_targets.yaml` | key 名和当前 `BenchmarkAuditor` 口径兼容，不只是“非全零” |

重要口径：

- benchmark answers **不需要**覆盖所有 topic；只需要覆盖 benchmark 真实会抽到的组合
- 但 answer bank 中出现“topic id 根本不存在”或“profile id 不存在”是直接问题
- `coverage_targets.yaml` 应与当前 auditor bucket 对齐；如果 key 名已经和代码不匹配，要标 Warning 或更高

### 1.4 Phase 1 输出

输出一张表，至少包含：

```text
类型 / 维度                 | 数量 / 状态 | 最低要求 | 备注
---------------------------|-------------|---------|-----
scenario                   |             | 20      |
condition                  |             | 有定义  |
general topic              |             | 5       |
tool_call topic(runtime)   |             | 3       |
preference setup           |             | 5       |
reasoning group            |             | 1       |
procedural setup           |             | 3       |
schedule memory            |             | 2       |
navigation entry           |             | 1       |
profile                    |             | 3       |
coverage_targets           |             | 合法 key|
```

---

## Phase 2: Organization — 引用链路与 authoring 契约

目标：确认静态 authoring 数据之间的引用关系、命名规范、profile 约束与 benchmark answer bank 是闭合的。

### 2.1 ID 与 authoring 命名

检查这些前缀：

| 实体 | 前缀规范 | 示例 |
|------|---------|------|
| scenario | `scene_*` | `scene_commute_to_work` |
| condition | `cond_*` | `cond_rain` |
| preference setup | `pref_setup_*` | `pref_setup_coffee` |
| preference recall | `pref_recall_*` | `pref_recall_coffee` |
| preference reasoning | `pref_reasoning_*` | `pref_reasoning_anime_sao` |
| procedural setup | `proc_setup_*` | `proc_setup_morning` |
| procedural explicit recall | `proc_recall_*_explicit` | `proc_recall_morning_explicit` |
| procedural implicit recall | `proc_recall_*_implicit` | `proc_recall_morning_implicit` |
| schedule memory topic | 与 `schedule_answer_pool.yaml` key 一致 | `airport_pickup_person` |
| profile | `pNNN` | `p001` |

不符合以上命名的项记为 Warning。

### 2.2 记住 registry 的拆分语义

当前 `registry.py` 会把原始 topic YAML 拆成三层：

1. **domain topics**
2. **compilation specs**
3. **chain blueprints**

因此审阅时要区分：

- `linked_recall_topic` 是 authoring 源，不是 runtime canonical `TopicType`
- `candidate_values` / `benchmark_steps` / `update_replacements` / `render_hints` 属于编译层，不属于 domain model
- runtime 里的 recall mapping 以 `PREFERENCE_CHAIN_BLUEPRINTS` / `PROCEDURAL_CHAIN_BLUEPRINTS` 为准

不要把 authoring YAML 的嵌套结构直接当成 runtime 模型字段。

### 2.3 Preference / reasoning 链路

对 `preference_topic.yaml`：

- [ ] 每个 setup topic 有 `linked_recall_topic`
- [ ] recall topic id 命名规范正确
- [ ] recall topic 的 `dependency_id` 指回 setup topic
- [ ] 如果声明了 `expected_action`，则 `tool` 与 `check_params` 非空
- [ ] 如果声明了 `requires`，则 benchmark answers 不应给不兼容 profile 填值
- [ ] 如果 topic 允许 update，且 benchmark target / bundle 实际会覆盖 update，则对应 answer entries 应提供 `update_replacements`

对 reasoning topics：

- [ ] `reasoning_group` 非空
- [ ] `reasoning_super_category` 非空
- [ ] 不要求它们有 `linked_recall_topic`
- [ ] 不要求所有 reasoning 子话题都出现在 benchmark answer bank；只在被 benchmark 使用时才强制

### 2.4 Procedural 链路

对 `procedural_topic.yaml` 中每个 setup topic：

- [ ] `linked_recall_topic` 至少包含 explicit 与 implicit 两类 id
- [ ] 两类 recall 的 `dependency_id` 都指回 setup topic
- [ ] setup 的 `linked_scenario_ids` 非空，且 scenario id 存在于 `scenarios.yaml`
- [ ] implicit recall 的 `linked_scenario_ids` 与 setup 一致或为子集
- [ ] 如果 topic 允许 update，且 benchmark target / bundle 实际会覆盖 update，则 answer bank 应提供 `update_replacements`

### 2.5 Schedule / condition / profile / target 一致性

额外检查：

- [ ] `pre_memories[].id` 全部能在 `schedule_answer_pool.yaml` 中找到
- [ ] pool 的 `candidates` 至少 1 个；通常建议至少 2 个
- [ ] `schedule_answer_overrides.yaml` 只覆盖有效 key，不应发明不存在的 memory topic
- [ ] `conditions.yaml` 的 `benchmark_slot_tags` / `benchmark_day_types` / `benchmark_time_buckets` 字段能被 weekday-template 消费
- [ ] `profiles.yaml` 的 `tags` 与 user_profile 字段自洽
- [ ] `coverage_targets.yaml` 的 key 与当前 `BenchmarkAuditor` 口径兼容

### 2.6 Phase 2 输出

问题按以下格式输出：

- `[Critical] 位置 | 问题描述 | 修复建议`
- `[Warning] 位置 | 问题描述 | 修复建议`
- `[Info] 位置 | 说明或建议 | 后续动作`

---

## Phase 3: Bundle Contract — `WorkloadBundle` V2 审阅

目标：检查 workload bundle 是否符合当前冻结契约，而不是只看脚本可读性。

如果用户没有提供 workload 路径，这一阶段先暂停并向用户索取路径。

### 3.1 Bundle 形状

对 `workload.json` 顶层检查：

- [ ] `metadata.format_version` 是当前支持版本
- [ ] 顶层包含 `scripts`、`test_chains`、`answer_specs`
- [ ] benchmark build 下 `metadata.benchmark_profile_id` 非空且有效
- [ ] benchmark build 下 `metadata.answer_bank_version` 最好存在
- [ ] 若已有 `metadata.auditor_summary`，先记录其结论
- [ ] 不包含 legacy 顶层字段，如旧 `answers` / `test_cases`

### 3.2 `test_chains` 与 `answer_specs`

对 bundle 中的 canonical truth 检查：

- [ ] `test_chains[].case_type` 属于当前正式 9 种 `TestCaseType`
- [ ] `test_chains[].nodes[].stage` 属于 `setup` / `recall` / `update` / `implicit_recall` / `verify`
- [ ] `answer_specs[].kind` 属于当前正式 8 种 `CompiledAnswerSpec.kind`
- [ ] 每条 `TestChain` 至少能找到对应 spec；不能出现孤链
- [ ] `node.answer_spec_id` 指向真实存在的 `answer_spec_id`
- [ ] update / verify 链路通过 `base_spec_id`、`update_spec_id`、`verify_mode` 闭合

注意：

- `:post_update_recall` / `:post_update2_recall` 在脚本层可能仍看起来像 recall，但链和 spec 语义上应落到 update/verify 检查
- 不要因为没有独立的 `*_verify:` stage 前缀就判 bundle 错；先看 `test_chains` 与 spec 引用

### 3.3 `scripts[].script_json`

对每个 script 检查：

- [ ] `schedule.scenario.id` 存在于 `scenarios.yaml`
- [ ] `schedule.schedule_type` 仅使用 `standard` / `pre` / `memory` / `navigation`
- [ ] `topics` 中的 id 要能解释来源：
  - setup topic id 来自 `preference_topic.yaml` / `procedural_topic.yaml`
  - recall topic id 来自 raw YAML 的 `linked_recall_topic` / chain blueprints
  - `nav_topic:*` 是运行时生成
  - `avoidance_topic:*` 是运行时生成
  - `reasoning_topic:*` 是运行时生成
- [ ] `test_chains` 中的 `session_id + topic_id + stage` 能在 scripts 中找到对应 session 语义
- [ ] 不应嵌入 legacy `test_bindings` / `case_metadata`

不要使用旧规则“scripts 里的所有 topic id 都必须直接存在于顶层 YAML 文件”。

---

## Phase 4: Script — stage 前缀、trigger 语义与答案泄露

目标：检查脚本层文字是否遵守前缀契约，并且没有把 benchmark 正解直接写进题面。

### 4.1 Stage 前缀

对每个 script 的 `stages` 检查：

| 规则 | 描述 |
|------|------|
| CONTRACT 前缀 | 新 bundle 中的正式前缀必须来自 `CONTRACT_STAGE_PREFIXES` |
| legacy 前缀 | 新 bundle 不应再写出 legacy `preference:` / `procedural:` / `memory_update:` / `memory_update_verify:` 等前缀 |
| schedule 链路 | setup session 与 memory session 的 `schedule_setup:` / `schedule_recall:` 语义要对应 |
| preference 链路 | setup、recall、update 在脚本层与 binding / chain 语义一致 |
| procedural 链路 | explicit / implicit / update 在脚本层与 binding / chain 语义一致 |
| reasoning / avoidance | 前缀与 primary binding 的 payload_kind 一致 |
| temporal 兼容 | 无前缀 temporal trigger 只应视为历史 workload 兼容；新 bundle 不应再产出 |

判断时优先使用：

1. `primary binding`
2. `test_chains`
3. `answer_specs`
4. `stage description`

不要只靠 stage 文本猜。

### 4.2 答案泄露检查

这是最关键的检查。Script 的 stage description 面向 Screenwriter / User Agent，不能把 benchmark 正解直接写进题面。

**高优先级泄露模式**：

| 泄露类型 | 描述 | 典型例子 |
|---------|------|---------|
| 偏好值泄露 | recall / reasoning stage 直接写出 canonical preference | `你之前说只喝冰美式` |
| 程序步骤泄露 | procedural recall stage 直接写出完整 canonical steps | `先开空调再播音乐再导航` |
| 更新后答案泄露 | post-update stage 直接写出新值 | `你现在改成 25 度了` |
| 工具参数泄露 | stage 直接写出 expected action 的具体参数值 | `调到 23 度 2 级风` |
| 导航正解泄露 | navigation stage 暴露 actual time / correct destination | `上周五你去过某地` |

**豁免与细则**：

1. `schedule_recall:`
   - 允许包含日程事实；这些事实本身就是 trigger 素材
   - 但仍要警惕把不该出现的额外答案槽位写得过满

2. `avoidance:`
   - 允许包含 `false_memory_description`
   - 但如果在多个无关 stage 重复铺开虚假记忆细节，可记为 Warning

3. `preference_recall:` / `procedural_recall_*:` / `reasoning_recall:` / `navigation` 相关 trigger
   - 不应包含 `answer_specs` 中的 `canonical_value`、`canonical_steps`、`actual_time_expression`
   - 对比 spec 时要做“语义近似”检查，不只是完全相等字符串

4. `setup` / `update` stage
   - 允许包含“用户要表达变化或需求”的剧情引导
   - 不应预先把完整 canonical answer 直接塞给 User Agent

### 4.3 Auditor 对照

如果 workload 目录中已经有 `auditor_report.json` 或 `metadata.auditor_summary`：

- 先总结 auditor 的 hard validation / target gaps
- 再补充 auditor 没覆盖的人工问题，尤其是：
  - stage 泄露
  - 文案过度暴露
  - authoring 与 runtime 语义漂移
  - coverage target key 与当前实现不一致

如果你的人工结论与 auditor 冲突，必须明确指出“谁更像当前代码真相”，不要并列摆放。

---

## Output Format

审阅完成后，输出以下格式：

```markdown
## 测试数据审阅摘要

### Scope
- 审阅类型：静态目录 / 单个 workload / output 目录
- 审阅文件：

### Phase 1: 静态覆盖
（表格）

问题：
- [Warning] ...

### Phase 2: 链路与契约
检查通过: X / 总计: Y

问题：
- [Critical] 位置 | 问题描述 | 修复建议

### Phase 3: Bundle 契约
- scripts: N
- test_chains: N
- answer_specs: N
- auditor: passed / failed / missing

问题：
- [Critical] ...

### Phase 4: Script 与泄露
问题：
- [Critical] session X, stage Y | 泄露类型 | 内容摘要
- [Warning] session X | 前缀 / binding / spec 不一致 | 期望 vs 实际

### 总结
- Critical: N
- Warning: N
- Info: N
- 建议优先级：
```

Severity 定义：

- **Critical**：答案泄露、bundle 契约断裂、answer spec 无法对齐、profile/topic 引用失效、`topic.requires` 严重错配
- **Warning**：覆盖度不足、命名不规范、coverage target key 漂移、legacy 前缀、文案过度暴露
- **Info**：建议补充但不阻塞当前评测

---

## Tips

- 静态审阅时，不要把 `tool_call` 缺席于 `topics.yaml` 当成问题
- 不要要求独立的 avoidance / reasoning scenario
- 不要要求 benchmark answer bank 覆盖每一个 topic；先判断该 topic 是否是 benchmark 真会抽到的组合
- bundle 审阅时，优先看 `test_chains + answer_specs`，再看 `scripts`
- 前缀检查复用 `miletalk/evaluation/stage_prefixes.py`
- 类型清单复用 `miletalk/core/testchain_types.py` 与 `miletalk/evaluation/testchain/answer_specs.py`
- coverage target 审阅必须对照 `miletalk/evaluation/benchmark/auditor.py` 的当前 bucket 逻辑
