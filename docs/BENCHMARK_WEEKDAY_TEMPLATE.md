# Benchmark-Build Weekday Template

> **文档角色**：Supplemental。本文是 benchmark weekday-template 的专题解释，不是当前实现行为的唯一 source of truth。
>
> 当前权威文档请看：`docs/ARCHITECTURE.md`、`docs/TESTING_GUIDE.md`、`docs/README.md`。

## 目标

`benchmark-build` 的 Stage 1 现在默认使用 `weekday-template`，目标是让 workload 更像真实车机使用轨迹，而不是简单的 session 平铺随机链。

这套策略只作用于 benchmark 三阶段构建：

- `benchmark-build`: 默认启用
- `build-workload`: 仍可走 `legacy-flat`
- `live-eval`: 不受影响

## 调度模型

benchmark 先按自然日生成模板，再展开为线性 session。

### 工作日

- 有孩子画像：
  - `workday_school_dropoff`
  - `workday_commute_outbound`
  - `workday_school_pickup`
  - `workday_commute_return`
- 无孩子画像：
  - `workday_commute_outbound`
  - `workday_commute_return`
- 可选：
  - `workday_optional_day`
  - `workday_optional_night`

### 周末

- 可选：
  - `weekend_optional_day`
  - `weekend_optional_evening`

## 时间语义

### memory

- `PreSchedule.gap_days` 表示 pre 与 memory 的自然日差
- `memory_day_index - pre_day_index == gap_days`
- 同一天允许多个 session，但同日 pre 必须早于 memory

### navigation

- benchmark 下使用 `Scenario.min_days_before`
- `pre_link_number` 仍表示“几天前”
- reference date 改为当前 navigation session 的 `calendar_date`

## 场景匹配

`data/scenarios.yaml` 为场景声明 benchmark 元数据：

- `benchmark_slot_tags`
- `benchmark_day_types`
- `benchmark_time_buckets`

规则：

- 必选 slot 只能落兼容场景
- 未标注的场景只能进入 optional / fallback slot
- school slot 需要场景显式支持，且用户画像满足 child 条件

## 时间生成

benchmark 不再调用 LLM `time_scheduler`，而是使用规则式 `BenchmarkTimePlanner`。

每个 slot 映射到固定时间窗，例如：

- `workday_school_dropoff`: 07:00
- `workday_commute_outbound`: 08:10
- `workday_optional_day`: 13:00
- `workday_school_pickup`: 16:30
- `workday_commute_return`: 18:10
- `workday_optional_night`: 20:30

## 展示

### CLI

- Stage 1 skeleton 按天分组
- `WORKLOAD SUMMARY` 展示 `Days / Workdays / Weekends / 模板调度分布`

### HTML

- `模板调度视图`
- `跨天关系`
- script 卡片显示 `Dxx / Workday|Weekend / Slot`

## 回归命令

```bash
pytest tests/evaluation/test_scheduler_weekday_template.py -q
pytest tests/presentation/test_workload_report.py -q
pytest tests/cli/test_run_eval_cli.py -q
```
