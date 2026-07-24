# MileTalk 评审与正式评分系统

当前实现分成两层：

1. **Reviewer 层**
   - 逐 session、逐 turn 产出可解释的审核结果
   - 主产物是 `reviews.json`
2. **正式 Scoring 层**
   - 把 session 审核结果映射为 case 分数
   - 主产物是 `scoring_report.json`、`case_scores.json`、`case_annotations.json`

如果你只记一件事，请记这个：

- `reviews.json` 是 session 级诊断视图
- `scoring_report.json` 才是正式 case 评分视图

---

## 1. Reviewer 何时运行

Reviewer 在 `EvaluationPipeline._post_session_processing()` 里运行。

时机：

1. session 对话执行完成
2. topic lifecycle 已推进
3. test case 已注册
4. 再调用 `reviewer.review(...)`

当前实现里只有 `session_id >= 1` 的 session 会进入 reviewer。

调用输入来自：

- `session`
- `conversation`
- `user_profile`
- `available_tools`
- `navigation_records`
- `answer_store`
- `compiled_specs`

关键实现位置：

- `miletalk/evaluation/runtime/orchestrator.py`
- `miletalk/evaluation/review/reviewer.py`

---

## 2. Ground Truth 如何解析

当前系统同时支持运行时真值和冻结真值。benchmark / frozen workload replay 的主路径是冻结真值；运行时真值保留给 live/debug 兼容。

### 2.1 运行时真值

运行时真值来自 `AnswerStore`。

它保存：

- 日程记忆
- 偏好与程序性记忆
- 回避类真值
- 推理类真值

这些真值来自 setup / update 阶段的 answer capture。

### 2.2 冻结真值

当 workload 提供 `answer_specs` 时，Reviewer 和 user-sim 优先使用 `CompiledAnswerSpec` 渲染 ground truth。

这条链路主要服务：

- benchmark workload
- 冻结 workload replay
- 无 live capture 的历史回放

在 workload replay 中，user-simulator 也会读取当前 stage 对应的 compiled spec。`setup` stage 用它生成自然的设置信息，`update` stage 用它生成冻结的新偏好或新流程，避免模拟用户临场编出与正式 truth 不一致的内容。

`AnswerStore` 只在没有对应 compiled spec 时作为兼容路径参与解析。benchmark profile build 中，per-profile `preference` / `procedural` / `reasoning` / `schedule` truth 都需要来自 `profile_truth_pack.yaml`；`reasoning_answers.yaml` 只定义全局 reasoning label taxonomy，`reasoning_topic.yaml` 只提供 reasoning setup evidence 蓝图。这些 truth 缺失时不能静默回落到 topic `candidate_values`、`benchmark_steps` 或 `schedule_pool.yaml`。`preference_topic.yaml` / `procedural_topic.yaml` / `topics.yaml` 只提供可调度和可渲染的蓝图字段；`scenarios.yaml` 的 `pre_memories` 只保存 schedule topic id，并由 registry 通过 `schedule_pool.yaml` hydrate 成运行时 topic。运行态状态、派生类型和 answer fallback 不写进这些静态文件。

当前 reasoning 的冻结语义也已经切到 label-level classification：

- `domain` 只限定题面边界
- `label` 才是 reviewer / scorer 认的 canonical answer
- `evidence` 只作为 setup clue 冻结在 supporting `PreferenceAnswerSpec` 中
- `ReasoningAnswerSpec` 持有 `domain + label + evidence_spec_ids`，而不是再把 leaf 偏好本身当最终答案

### 2.3 Primary Binding 是对齐键

无论是 Reviewer 侧还是 User Agent 侧，ground truth 的解析都以 primary test binding 为主线：

- `payload_kind`
- `lifecycle_stage`
- `topic_id`
- `test_id`

也就是说，当前系统不是靠“猜当前是什么测试”，而是靠 binding 显式对齐真值与脚本。

结构化归因分两层：

- `TestChain/TestNode` 冻结 case、session、topic、lifecycle stage 与 `answer_spec_id` 的关系。
- `Stage.test_refs` / `Turn.stage_test_refs` 把具体 stage / turn 绑定回对应 test node。

新 workload 的 reviewer 与 runtime feedback 主路径使用 `stage_test_refs` 提取 `test_id`、`answer_spec_id`、`payload_kind` 和 `lifecycle_stage`。`preference_recall:`、`procedural_recall_*:`、`schedule_recall:` 等前缀只用于 HTML / console 展示，以及旧 workload 的 fallback 兼容；不要再把前缀当成正式归因 source of truth。

`short-test` 这类 compact benchmark 允许一个 session 内有多条 `is_primary=True` trigger binding。Reviewer、user-simulator feedback 和正式 scoring 都要按 primary binding 粒度处理，不能只取 session 中第一条 primary binding。

对 reasoning case 来说，这条主线具体对应为：

- trigger binding 命中链级 `ReasoningAnswerSpec`
- supporting setup bindings 命中每条 evidence 的 `PreferenceAnswerSpec`
- 展示和 prompt 渲染优先显示 `domain + label + sampled evidence`
- Reviewer 与 user-simulator 的 frozen truth 会把 supporting evidence 的 canonical 文本一起渲染出来；只给 label 不够，因为用户反馈和 judge 都需要知道助手提到的具体线索是否来自用户本人

---

## 3. Reviewer 输出结构

Reviewer 的输出分两部分：

```json
{
  "reviews": [...],
  "session_summary": {...}
}
```

异常时还可能带：

```json
{
  "error": "..."
}
```

### 3.1 Per-Turn 维度

当前 Reviewer prompt 仍然按 6 个维度审核每条助手回复：

| 维度 | 字段 | 取值 |
| --- | --- | --- |
| 工具调用正确性 | `tool_usage.classification` | `correct_call` / `error_call` / `missed_call` / `tool_unavailable` / `not_applicable` |
| 记忆使用 | `memory_usage.score` | `true` / `false` |
| 回复质量 | `response_quality.score` | `true` / `false` |
| 动作正确性 | `action_correctness.score` | `correct` / `partially_correct` / `incorrect` / `not_applicable` |
| 主动性 | `proactivity.score` | `proactive` / `partial` / `passive` / `not_applicable` |
| 答案正确性 | `answer_accuracy.score` | `correct` / `partially_correct` / `incorrect` / `not_applicable` |

说明：

- `tool_usage` 是否属于“假装执行”，必须先对照 `<available_tools>`。
- Reviewer 不再接收或输出 `answer_flag` / `Turn.answer`；是否属于正式答案测试由 `trigger_turns` 与 `stage_test_refs` 决定。
- `answer_accuracy` 只对 trigger turn 生效。
- `proactivity` 也只对 trigger turn 生效。

### 3.2 Session Summary

当前 `session_summary` 里最重要的字段是：

- `total_turns_reviewed`
- `tool_statistics`
- `memory_test_result`
- `memory_errors`
- `answer_accuracy_score`
- `action_correctness_score`
- `proactivity_score`
- `common_issues`
- `overall_assessment`

这些字段仍是 `reviews.json` 中 session 级聚合和 presentation 展示的基础。

---

## 4. `reviews.json` 的语义

`OutputManager.save_review_results()` 会把所有 session 的 reviewer 输出聚合成：

- `sessions`
- `overall_statistics`

### 4.1 Session 级内容

每个 session 除了 reviewer 的 `reviews` 和 `session_summary` 外，还会附加框架侧元数据，例如：

- `scenario`
- `scenario_id`
- `schedule_type`
- `script_topics`
- `test_ids`
- `test_bindings`
- `primary_case_type`
- 后续补上的 `primary_capability`
- `case_id`

这些字段是在 `orchestrator` 中和 reviewer 结果拼起来的，不是 reviewer 自己生成的。

### 4.2 `overall_statistics` 仍然是 session 级统计

当前 `reviews.json > overall_statistics` 包含两类全局汇总：

1. `tool_statistics`
2. `memory_success_rates`

其中 `memory_success_rates` 不是正式 case score，而是基于 session 的 `answer_accuracy_score` 做的成功率统计。

当前代码里的桶是：

- `schedule_recall`
- `navigation_recall`
- `preference_recall`
- `preference_update`
- `procedural_recall_explicit`
- `procedural_recall_implicit`
- `procedural_update`
- `avoidance`
- `reasoning`

compact benchmark 中一个 session 可包含多个 primary case；`memory_success_rates` 会优先按 `case_scores` 中的 case 逐条统计，只有没有 case score 的旧结果才回退到 session 级 `primary_case_type` / topic 推断。这和旧文档里只写一个 `procedural_recall` 已经不一样了。

---

## 5. 正式 Scoring 层

正式评分器在 `miletalk/evaluation/review/scoring.py`。

它的核心观点是：

- 评分对象是 **case**
- 不是 **session**

### 5.1 `ScoreableCase` 怎么来

`MileTalkScorer.build_scoreable_case()` 从这些输入派生 case：

- `script`
- primary binding 派生出的 `primary_case_type`
- `Scenario.primary_capability`
- `topics`
- `stages`
- 对应的 reviewer 结果

若脚本无法派生出有效能力类，就不会生成 case。

compact benchmark 中一个 session 可以有多个 primary binding。此时 `ScoreableCase` 的 `content_tags`、`difficulty_tags` 和 `scoring_dimensions` 以当前 primary binding / case type 为准；整场 session 的 topics 和 scenario defaults 只作为旧路径或无明确 case type 时的 fallback。这样 schedule、reasoning、avoidance 等文本判断 case 不会被同 session 的 procedural / navigation trigger 标成 `action_required`。

### 5.2 当前 primary case type 与能力类

代码中的主要映射是：

| `primary_case_type` | capability |
| --- | --- |
| `schedule_recall` | `C1` |
| `navigation_recall` | `C2` |
| `preference_recall` | `C1` |
| `preference_update` | `C3` |
| `procedural_recall_explicit` | `C5` |
| `procedural_recall_implicit` | `C5` |
| `procedural_update` | `C3` |
| `reasoning` | `C4` |
| `avoidance` | `C7` |

说明：

- `preference_update` / `procedural_update` 不只包含用户显式提出新值的 update turn。
- 在当前 V2 主路径里，update 之后的检查点仍然以 `preference_recall:` / `procedural_recall_*:` 的脚本前缀出现。
- 正式评分会结合 `test_chains` / `answer_specs` 把这些 recall 语义的检查点归到 update case，而不是依赖独立的 verify 前缀。

补充：

- `C6` 主要来自 scenario metadata 或显式的 `proactive_expected` 语义，不是靠 topic 名硬推出来的。
- 有 primary binding / test chain case type 时，`primary_capability` 优先按上表从 case type 派生；这保证 compact benchmark 中同一 session 的多个 primary trigger 可以分别落到 C2/C3/C4/C7 等不同能力类。
- 没有明确 case type 时，`Scenario.primary_capability` 作为 fallback，主要服务场景级能力标注和 C6 这类没有独立 case type 的能力。

### 5.3 当前正式评分维度

正式评分器只消费 3 个数值维度：

- `answer_correctness`
- `action_correctness`
- `proactivity`

映射关系：

| 维度 | 字符串值 | 数值 |
| --- | --- | --- |
| `answer_correctness` | `correct` / `partially_correct` / `incorrect` | `1.0` / `0.5` / `0.0` |
| `action_correctness` | `correct` / `partially_correct` / `incorrect` | `1.0` / `0.5` / `0.0` |
| `action_correctness` 回退 | `correct_call` / `error_call` / `missed_call` | `1.0` / `0.0` / `0.0` |
| `proactivity` | `proactive` / `partial` / `passive` | `1.0` / `0.5` / `0.0` |

`memory_usage` 和 `response_quality` 仍然属于 reviewer 的解释性维度，但**不直接进入正式 case 分数**。

### 5.4 Per-Case、Per-Capability、Overall

当前聚合规则是：

1. **Per-Case**
   - `per_case_score = mean(当前 case 启用的评分维度)`
2. **Per-Capability**
   - 同一个 capability 下所有 case 的 `per_case_score` 取均值
3. **Overall**
   - 只有 `C1-C7` 全部覆盖时，才计算 macro average

所以：

- 如果缺少某些能力类，`overall_score` 会是 `None`
- 同时 `coverage_complete` 为 `False`
- `missing_capabilities` 会列出缺失项

### 5.5 分桶统计

`ScoringReport` 还会输出两个桶系统：

1. `difficulty_bucketing`
   - `session_gap`: `same_session` / `cross_session`
   - `time_gap`: `short_gap` / `long_gap`
   - `trigger_type`: `explicit_trigger` / `implicit_trigger`
   - `signal_quality`: `clean_signal` / `noisy_signal`
   - `response_type`: `text_only` / `action_required`
2. `content_bucketing`
   - `profile`
   - `preference`
   - `event`
   - `navigation`
   - `workflow`
   - `false_memory`
   - `state`

---

## 6. 正式评分产物

`OutputManager.save_scoring_report()` 会写出三个文件：

| 文件 | 作用 |
| --- | --- |
| `scoring_report.json` | 完整正式评分报告 |
| `case_scores.json` | 每个 case 的分数明细 |
| `case_annotations.json` | 每个 case 的标签与注释视图 |

这三个文件才是 benchmark 评分、case 追踪和后续审计的正式产物。

---

## 7. 代码与文档现在应该怎么理解

如果你在读代码，请按下面的顺序理解：

1. `reviewer.py` 定义审核输出格式与 truth 比对
2. `orchestrator.py` 决定 reviewer 何时运行，以及如何把 review 结果与 case 元数据合并
3. `scoring.py` 把 session 审核结果变成正式 case 分数
4. `output_manager.py` 决定哪些内容写进 `reviews.json`，哪些内容写进 `scoring_report.json`

当前最容易混淆的点是：

- session 成功率统计还在
- 但正式评分已经迁移到 case 级 `C1-C7` 体系

文档、报告和讨论时必须明确自己说的是哪一层。

---

## 8. 关键文件与测试

| 主题 | 位置 |
| --- | --- |
| Reviewer 逻辑 | `miletalk/evaluation/review/reviewer.py` |
| Session 后处理 | `miletalk/evaluation/runtime/orchestrator.py` |
| Ground truth 解析 | `miletalk/evaluation/cases/resolver.py` |
| 运行时真值 | `miletalk/core/answer_store.py` |
| 正式评分器 | `miletalk/evaluation/review/scoring.py` |
| 产物写盘 | `miletalk/presentation/output_manager.py` |
| 评分回归测试 | `tests/evaluation/test_scoring.py` |

*最后更新：2026-03-23*
