# 已知问题与修复

## 已修复

### NavigationSchedule 死锁（2026-01-05）

**问题**：`NAVIGATION_RATIO = 1.0` 时死锁。`_can_use_navigation()` 使用创建计数而非完成计数，导致 NavigationSchedule 等待自己完成。

**修复**：使用 `schedule_count - 1` 检查；废弃 `target_session_index`；在 screenwriter 中基于 `script_id - pre_link_number` 动态计算等待条件。

### NavigationSchedule 等待条件不准确（2026-01-05）

**问题**：`target_session_index` 在 scheduler 中计算，假设 NavigationSchedule 在特定位置，实际可能在任何位置。

**修复**：废弃 `target_session_index`，改为 `wait_for_session = script_id - pre_link_number`。

### ScheduleAnswer.user_texts 改名遗漏（2026-02-06）

**问题**：`user_texts` 改为 `sourced_texts` 后，冲突上下文注入处未同步更新，导致 `AttributeError`。

**修复**：更新为 `pre_answer.sourced_texts`。

### 旧记忆残留导致混淆（2026-02-06）

**问题**：测试被 kill 中断后，`memories.json` 中残留旧记忆（如"思涵"），新测试中助手混淆用户档案。

**修复**：测试脚本启动时强制清空 `memories.json`。

### Reviewer 返回 list 而非 dict（2026-02-06）

**问题**：LLM 只审核 1 条 turn 时可能返回 `[{...}]` 而非 `{"reviews": [...], "session_summary": {...}}`。

**修复**：在 reviewer.py 中加防御性处理，将 list 包装为标准 dict 结构。

## 已知但未修复

### 助手"假装执行"

**现象**：助手口头说"这就为您导航"但 `tool_calls` 中没有 `start_navigation` 调用。

**原因**：助手 LLM 的行为问题，非框架 bug。需要在助手提示词中加强约束。
