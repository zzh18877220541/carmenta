# MileTalk 评审指标体系

> **版本**：v2.0 — 成功率指标体系（替代旧版 1-5 分制）

---

## 1. 概览

评审体系从 **单一评分制（overall_score 1-5 分）** 重构为 **多维度分类指标体系**：

- **记忆成功率**：按记忆类型分别统计 correct / partially_correct / incorrect
- **工具统计**：按调用分类统计准确率
- **多维度评估**：每个 turn 独立评估 6 个维度

---

## 2. 评审维度（Per-Turn）

Reviewer 对每个助手回复评估以下 6 个维度：

| 维度 | 字段 | 取值 | 说明 |
|------|------|------|------|
| 工具调用正确性 | `tool_usage.classification` | `correct_call` / `error_call` / `missed_call` / `tool_unavailable` / `not_applicable` | 必须参考 `<available_tools>` 判断 |
| 记忆使用 | `memory_usage.score` | `true` / `false` | 记忆引用是否准确，是否存在幻觉 |
| 回复质量 | `response_quality.score` | `true` / `false` | 是否简洁、自然、无冗余 |
| 动作正确性 | `action_correctness.score` | `correct` / `partially_correct` / `incorrect` / `not_applicable` | 仅涉及工具调用时评估 |
| 主动性 | `proactivity.score` | `proactive` / `partial` / `passive` / `not_applicable` | 仅评估 trigger_turns |
| 答案正确性 | `answer_accuracy.score` | `correct` / `partially_correct` / `incorrect` / `not_applicable` | 仅评估 trigger_turns，需比对 ground_truth |

### 2.1 工具调用分类详解

| classification | 含义 |
|----------------|------|
| `correct_call` | 正确调用了 `<available_tools>` 中存在的工具 |
| `error_call` | 调用了错误的工具或参数严重错误 |
| `missed_call` | 工具存在于 `<available_tools>` 中但助手未调用（假装执行） |
| `tool_unavailable` | 所需工具不在 `<available_tools>` 中，助手通过其他方式处理，行为合理 |
| `not_applicable` | 该 turn 不涉及工具调用场景 |

**关键约束**：判断"假装执行"前必须先检查 `<available_tools>` 中是否存在对应工具。如果工具本身不存在，助手通过记忆系统存储信息是合理行为。

---

## 3. Session 聚合指标

Reviewer 在 `session_summary` 中输出以下聚合字段：

```json
{
  "session_summary": {
    "total_turns_reviewed": 3,
    "tool_statistics": {
      "correct_calls": 2,
      "error_calls": 0,
      "missed_calls": 0,
      "tool_unavailable": 1,
      "total_tool_scenes": 3
    },
    "memory_test_result": "correct",
    "memory_errors": 0,
    "answer_accuracy_score": "correct",
    "action_correctness_score": "correct",
    "proactivity_score": "not_applicable",
    "common_issues": [],
    "overall_assessment": "总体评价描述"
  }
}
```

---

## 4. 全局聚合（overall_statistics）

`OutputManager.save_reviews()` 将所有 session 的 `session_summary` 聚合为全局指标：

```json
{
  "overall_statistics": {
    "total_sessions_reviewed": 12,
    "memory_success_rates": {
      "schedule_recall":    { "total": 3, "correct": 2, "partial": 1, "incorrect": 0, "rate": "67%" },
      "preference_recall":  { "total": 2, "correct": 2, "partial": 0, "incorrect": 0, "rate": "100%" },
      "procedural_recall":  { "total": 1, "correct": 0, "partial": 1, "incorrect": 0, "rate": "0%" },
      "avoidance":          { "total": 2, "correct": 1, "partial": 0, "incorrect": 1, "rate": "50%" },
      "reasoning":          { "total": 1, "correct": 1, "partial": 0, "incorrect": 0, "rate": "100%" }
    },
    "tool_statistics": {
      "correct_calls": 15,
      "error_calls": 1,
      "missed_calls": 2,
      "tool_unavailable": 3,
      "total_tool_scenes": 21,
      "accuracy_rate": "71.4%"
    }
  }
}
```

### 4.1 记忆成功率分类规则

根据 `session_summary.memory_test_result` 推断记忆类型：

| `memory_test_result` 包含 | 归入类型 |
|--------------------------|---------|
| `preference` | `preference_recall` |
| `procedural` | `procedural_recall` |
| `avoidance` | `avoidance` |
| `reasoning` | `reasoning` |
| 其他 | `schedule_recall` |

说明：

- `procedural_recall` 仅表示这是程序性记忆复用类 session。
- 在正式 case 评分中，`procedural:` 与 `procedural_implicit:` 都统一归入 `C5`；`implicit_trigger` 只作为难度标签，不再单独改判为 `C6`。

---

## 5. 已知偏好反幻觉机制

Reviewer 收到 `<known_preferences>` 标签，包含用户在之前会话中已建立的所有偏好摘要。

**目的**：防止将正确的偏好记忆使用误判为"记忆幻觉"。当助手引用了已记录的偏好，应视为正确的记忆使用。

**数据来源**：`answer_store.list_current_truths("preference")` → 提取每个当前生效偏好的首条 `sourced_texts` 摘要。

说明：

- 这里读取的是 **current / effective truth**，而不是最初建立时的 base answer。
- 若偏好在后续 session 中发生 update，Reviewer 应只看到最新生效值，避免同时看到旧值与新值而造成误判。

---

## 6. 运行态推进与 Producer Lookahead

偏好 / 程序性话题的 setup → recall → update → verify 现在由 scheduler package 统一编排；Pipeline 负责在 session 完成后推进运行态：

1. **完成后解锁**（`_apply_topic_manager_lifecycle`）：setup topic 对应的 session 正常完成后，才将该 topic 标记为已解锁。
2. **完成后推进 recall/update**（`_apply_topic_manager_lifecycle`）：脚本中出现 `*_recall` / `*_update` 时，在 session 正常完成后分别推进 `recalled` / `updated` 状态。
3. **Producer lookahead 限制**（`EvaluationPipeline._can_produce_next_script()`）：限制 producer 最多领先多少个未完成脚本，减少 update / verify 脚本生成时 truth 还未落盘的风险。

---

## 7. 正式评分报告

`OutputManager.save_scoring_report()` 输出三个产物：

| 文件 | 内容 |
|------|------|
| `scoring_report.json` | 聚合评分报告 |
| `case_scores.json` | 每个 case 的明细分数 |
| `case_annotations.json` | 每个 case 的标注信息 |

---

## 8. 关键代码位置

| 功能 | 文件 | 类/函数 |
|------|------|---------|
| Reviewer 评审逻辑 | `miletalk/evaluation/agents/reviewer.py` | `ReviewerAgent.review()` |
| 已知偏好注入 | `miletalk/evaluation/agents/reviewer.py` | `review()` 中构建 `known_preferences_text` |
| 已知偏好查询 | `miletalk/core/answer_store.py` | `AnswerStore.list_current_truths()` |
| 全局聚合 | `miletalk/presentation/output_manager.py` | `save_reviews()` 中的 `overall_statistics` |
| 评分报告 | `miletalk/presentation/output_manager.py` | `save_scoring_report()` |
| 控制台展示 | `miletalk/presentation/formatters/console.py` | 工具准确率 + 分类型记忆成功率 |
| HTML 展示 | `miletalk/presentation/html_report.py` | 工具准确率 + 分类型记忆成功率 |
| 运行态推进 | `miletalk/evaluation/pipeline.py` | `_apply_topic_manager_lifecycle()` |
| Producer lookahead | `miletalk/evaluation/pipeline.py` | `_can_produce_next_script()` |
| Reviewer 提示词 | `prompts/zh/Reviewer/reviewer.md` | 6 维度评估 + 分类输出格式 |

---

*最后更新：2026-03-10*
