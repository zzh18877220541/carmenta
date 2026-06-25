# build-workload 耗时瓶颈量化分析

## 任务
定位 `python scripts/build_workload.py --profile test` 耗时极长的瓶颈所在。

## 方法
编写探针脚本 `scripts/_probe_workload_timing.py`，monkey-patch 各 agent 的公共方法打点计时，跑 smoke(3天/1session) 实测各阶段耗时分布，再按 test profile 配置推算总量。

## 实测数据（smoke profile, 1 session）

```
TOTAL build time: 133.82s
stage                             count      total      avg      max
screenwriter.generate_script          1     77.28s   77.28s   77.28s
profile_generator.generate_profile      1     56.23s   56.23s   56.23s
time_scheduler.schedule_time          1     39.25s   39.25s   39.25s
location_planner.plan_locations       1      0.12s    0.12s    0.12s
helpers._prefill_route_for_script      1      0.00s    0.00s    0.00s
```

注：`time_scheduler` 39s **包含在** `screenwriter.generate_script` 77s 内（嵌套调用）。`profile_generator` 在 build 之外先跑。LLM 调用合计 >100% 是因嵌套。

## 瓶颈定位

### 1. 串行循环（主因）
`miletalk/evaluation/workload_builder.py:145` Stage 3 对每个 session **完全串行**处理：
```python
for session_id, schedule in skeletons:
    script = screenwriter.generate_script(...)   # ~77s/session (含 time_scheduler)
    script = location_planner.plan_locations(...)
    _prefill_route_for_script(script)            # 离线沙盒，~0s
    populate_case_metadata(script, ...)
    compiler.compile_for_script(...)             # 纯计算
```
无任何并发，N 个 session → N × ~80s。

### 2. screenwriter 内部 time_scheduler 走 LLM（可优化）
`screenwriter.py:457` 当 `template_context.layout == "weekday_template"` 时应走 `benchmark_time_planner`（纯计算，0s），否则走 `time_scheduler`（LLM，~39s）。

实测 smoke 的 first_session 仍走了 LLM time_scheduler（39s），说明 first_session 的 template_context 未带 `weekday_template` layout 标记，或 schedule_type 为 first_session 时分支未命中。**这是单 session 多花 ~39s 的直接可优化点。**

### 3. screenwriter contract 重试（翻倍风险）
`screenwriter.py:504-536`：每次 invoke 后做 `_validate_prefixed_stage_contract` 校验，失败重试，最多 5 次 LLM 调用。若 LLM 输出格式不稳定，单 session 耗时翻 2-5 倍。

### 4. scenario_validator（Stage 1 隐藏成本）
`scheduler.py:408` 每个独特 scenario 调一次 `scenario_validator.validate`（DEEPSEEK LLM）。有缓存（`_scenario_validity_cache` 按 scenario.id），所以验证次数 ≤ 场景库大小。smoke 未触发，但 test 会触发若干次（每次 ~10-20s）。

### 5. 非 LLM 部分几乎无成本
- `_prefill_route_for_script`：离线沙盒地图（`data/world/`），无网络，~0s
- `compile_for_script`：纯计算，~0s
- `location_planner.plan_locations`：当 scenario.destination 明确时不调 LLM，~0.1s

## test profile 推算
- DAY_COUNT=10, weekday-template → ~23 base slots + memory(2×2) + navigation(2) ≈ **27-30 session**
- 按 smoke 实测 77s/session（含 time_scheduler LLM），串行 → **35-45 分钟**
- 若 time_scheduler 走 benchmark_time_planner（0s），降到 ~38s/session → **17-23 分钟**
- 若再并发（如 4 并发），可进一步降到 **5-10 分钟**

## 优化建议（按 ROI 排序）
1. **修 first_session 走 benchmark_time_planner**：单 session 省 ~39s，全流程省 30-50%
2. **Stage 3 并发**：session 间无数据依赖（testchain bindings 在 allocator 阶段已定），可用 `concurrent.futures` 并发 screenwriter，提速 N 倍
3. **降低 contract 重试**：强化 prompt 约束或放宽校验，减少重试
4. **scenario_validator 缓存预热**：场景库固定，可预跑一次缓存结果到磁盘

## 备注
- 探针脚本：`scripts/_probe_workload_timing.py`（临时，可删）
- 本结论基于 smoke 实测 + test 配置推算；实际 test 耗时受 LLM 延迟波动与重试运气影响
