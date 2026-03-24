# Benchmark Weekday Template

> **文档角色**：Supplemental。本文只解释 `weekday-template` 的设计和阅读方式，不是 benchmark 行为的唯一 source of truth。
>
> 当前权威文档请看：`docs/ARCHITECTURE.md`、`docs/TESTING_GUIDE.md`、`docs/CONFIGURATION_GUIDE.md`、`docs/README.md`。

---

## 1. 它解决什么问题

`benchmark-build` 默认使用 `weekday-template`，目的是让 benchmark workload 更像真实车机使用轨迹，而不是把 session 简单随机平铺。

它把“自然日”和“典型用车 slot”作为第一层结构，再把这些 slot 展开成线性的 `session_id`。

所以 weekday-template 关注的不是“某个场景是否被随机抽中”，而是：

- 多天结构是否合理
- 工作日 / 周末节奏是否自然
- memory / navigation 的跨天语义是否稳定
- HTML 和 CLI 能否展示出按天的视角

---

## 2. 它作用在哪些命令

weekday-template 主要服务于：

- `python scripts/run_eval.py benchmark-build ...`

说明：

- `benchmark-build` 默认就是 `weekday-template`
- 非 benchmark 构建仍可使用 `legacy-flat`
- 当前文档体系不再把 `live-eval` 当作现行入口

---

## 3. 调度模型

weekday-template 的核心思路是：

1. 先按自然日展开模板
2. 再为每天选择兼容的 slot
3. 最后把 slot 物化成线性的 `session_id`

因此 benchmark workload 同时拥有两种视角：

- 逻辑上按天组织
- 执行时仍按线性的 session 顺序回放

---

## 4. 典型 slot

### 4.1 工作日

常见 slot 包括：

- `workday_school_dropoff`
- `workday_commute_outbound`
- `workday_school_pickup`
- `workday_commute_return`
- `workday_optional_day`
- `workday_optional_night`

### 4.2 周末

常见 slot 包括：

- `weekend_optional_day`
- `weekend_optional_evening`

是否出现 school 相关 slot，还会受用户画像是否有孩子影响。

---

## 5. 跨天语义

### 5.1 Memory

weekday-template 下：

- `PreSchedule.gap_days` 表示 pre 与 memory 的自然日差
- 同一天允许多个 session
- 但如果 pre 与 memory 在同一天，pre 仍必须先于 memory

### 5.2 Navigation

benchmark 下的导航更强调自然日，而不是旧式的纯 session 间隔：

- `min_days_before` 控制“至少隔几天”
- `pre_link_number` 仍表示“几天前”
- reference date 取当前 navigation session 的 `calendar_date`

---

## 6. 场景匹配

weekday-template 不是把任意场景强塞进任意 slot。

场景是否能落进某个 slot，取决于 `data/scenarios.yaml` 中声明的 benchmark 元数据，例如：

- `benchmark_slot_tags`
- `benchmark_day_types`
- `benchmark_time_buckets`

高层规则可以理解为：

- 必选 slot 只能选兼容场景
- 未标注的场景只能进入 optional / fallback slot
- school 相关 slot 还需要画像条件满足

---

## 7. 时间生成

benchmark 时间不再依赖 LLM `time_scheduler`，而是由规则式 `BenchmarkTimePlanner` 生成。

这意味着：

- benchmark 的时间分布更稳定
- day-based 验证更可复现
- 同一 benchmark profile 更适合做多助手对照

---

## 8. 应该看哪些输出

### 8.1 CLI

重点看：

- Stage 1 skeleton 是否按天分组
- `WORKLOAD SUMMARY` 是否出现 `Days / Workdays / Weekends / 模板调度分布`

### 8.2 HTML

重点看：

- `模板调度视图`
- `跨天关系`
- 每个 script 卡片中的 `Dxx / Workday|Weekend / Slot`

---

## 9. 推荐回归

```bash
pytest -q tests/evaluation/test_scheduler_weekday_template.py
pytest -q tests/presentation/test_workload_report.py
pytest -q tests/cli/test_run_eval_cli.py
```

这三组测试基本覆盖：

- weekday-template 的 day / gap / navigation 语义
- workload 展示层是否能表达模板上下文
- CLI 帮助和 `--schedule-layout` 参数是否还在
