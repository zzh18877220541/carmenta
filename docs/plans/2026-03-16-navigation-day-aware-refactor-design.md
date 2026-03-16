# Navigation Day-Aware Refactor

## 背景

现在的 navigation recall 逻辑是从旧的“1 天 = 1 session”模型演进出来的，核心假设还残留在运行时：

- `wait_for_session = script_id - pre_link_number`
- `reference_time = self.pre_time + 1 day`
- `pre_link_number` 同时承担“用户说了几天前”和“应该回看多少个 session”两种语义

这在 `weekday-template` 下已经不成立，因为：

- 同一天可能有多个 session
- `script_id` 不再能代表自然日
- `pre_link_number=3` 的语义应该是“回看 3 个自然日”，不是“回看第 `script_id-3` 个 session”

## 目标

把 navigation recall 改成**以自然日为主键，以 session 作为执行载体**：

1. 用户的时间表达只映射自然日
2. 导航事实查询只基于自然日
3. 阻塞等待只关心“目标日期之前的历史是否都已就绪”
4. benchmark-build 和 live-eval 共用同一套 day-aware 导航语义

## 当前问题

### 1. 等待条件错位

`screenwriter._handle_navigation_schedule()` 仍然按 `script_id - pre_link_number` 等待历史脚本，这会在“同一天多 session”下过早或过晚解锁。

### 2. reference time 来源不稳

当前 fallback 还会从 `self.pre_time` 或“最新 canonical 记录 + 1 天”推参考时间。它们都不是导航 trigger 自身所在自然日。

### 3. schedule 结构缺少导航锚点

虽然 `template_context.calendar_date` 已经存在，但 `NavigationSchedule` 本身没有一个明确的导航锚点字段，runtime 只能临时从上下文里猜。

## 推荐方案

### A. 给 NavigationSchedule 增加 day-aware anchor 字段

新增：

- `reference_calendar_date: Optional[str]`
- `reference_day_index: Optional[int]`

benchmark-build 在创建 navigation skeleton 时直接写入这两个字段。live / legacy 路径可以为空。

### B. NavigationSyncState 改成“按日期就绪”

新增能力：

- `latest_ready_calendar_date`
- `ready_through_day_index`
- `query_by_calendar_date(date)`
- `query_same_destination_before(reference_date, destination)`

等待条件改成：

- benchmark: `history_ready_through_day(reference_day_index - 1)`
- legacy/live fallback: 保留旧的 session-based wait，作为兼容模式

### C. 统一查询与答案生成语义

导航 recall 的核心计算统一改成：

1. `reference_date = schedule.reference_calendar_date`
2. `user_date = reference_date - timedelta(days=pre_link_number)`
3. `correct=True` 时查 `user_date`
4. `correct=False` 时查同地点的其他日期记录，并重新反推 `actual_time_expression`

这样 `pre_link_number` 只表达“几天前”，不再掺杂 session 偏移。

## 迁移步骤

1. 扩展 `NavigationSchedule` 模型，加入 `reference_calendar_date/reference_day_index`
2. `scheduler._create_benchmark_navigation_schedule()` 写入这两个字段
3. `screenwriter._handle_navigation_schedule()` 优先用 day-aware wait / query
4. `NavigationSyncState` 增加按日期就绪和查询接口
5. live/legacy 保留旧 fallback，避免一次性打爆现有路径
6. 增加 auditor / report 校验：navigation recall 必须带 reference day 信息

## 风险

### 1. live 路径兼容

live-eval 可能仍依赖 session-based wait，所以需要双轨兼容，不能直接删旧逻辑。

### 2. canonical facts 的 ready 边界

如果 canonical records 的写入时机仍按 session 推进，需要补一个“按天累计 ready”的视图，不然 query 语义还是会漂。

### 3. 回归面较大

会影响：

- scheduler
- screenwriter
- navigation sync state
- answer compiler
- reviewer / report 的展示

## 建议实施顺序

1. 先做 benchmark-only 的 day-aware navigation
2. 再给 live 加 fallback-compatible 重构
3. 最后清理旧的 `script_id - pre_link_number` 语义
