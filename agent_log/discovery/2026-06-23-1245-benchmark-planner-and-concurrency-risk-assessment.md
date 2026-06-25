# benchmark_time_planner 切换风险 + Stage 3 并发可行性评估

## 任务
1. 评估让所有 session 走 `benchmark_time_planner`（纯规则）是否有风险
2. 评估 Stage 3 并发是否存在数据依赖

## 重大发现：schedule_layout 被硬编码为 legacy-flat

`scripts/build_workload.py:52` 硬编码 `schedule_layout="legacy-flat"`，**覆盖了** profile 配置的 `weekday-template`（`miletalk/configs/pipeline.py:47`）。

后果：
- 实际走 `scheduler.py:757` 的 `legacy_flat` 分支，而非 `_generate_weekday_template_skeletons`
- `legacy_flat` 创建 schedule 时**完全不设置 `template_context`**（scheduler.py:788-813）
- screenwriter 判断 `template_context.get("layout") == "weekday_template"` 恒为 False（screenwriter.py:457）
- **所有 session 都走 LLM time_scheduler（~39s/次）**，benchmark_time_planner 从未被启用

这意味着：profile 里精心设计的 `weekday-template` + `CALENDAR_ANCHOR_DATE` 等配置全部失效，benchmark_time_planner 这个已实现的纯规则优化路径被完全旁路。

## 一、benchmark_time_planner 风险评估

### 实现分析（`miletalk/evaluation/benchmark/time_planner.py`）
纯规则，零 LLM：
- 按 `slot_tag` 查表得到基准开始时间（`_SLOT_STARTS`，如 `workday_commute_outbound`→08:10）
- 加 ±15 分钟随机抖动
- 时长 = `scenario.interval` ± 10 分钟，下限 10 分钟
- `memory_topic_time`：MemorySchedule 返回 start_time；PreSchedule 从 `memory_target_calendar_date`/`memory_target_slot_tag` 构建；Navigation 返回 None

### 风险点
1. **依赖 template_context 完整性**：要求 `calendar_date` + `slot_tag`。weekday_template 分支的 `_slot_to_context`（scheduler.py:1182）已完整注入。PreSchedule 额外需要 `memory_target_calendar_date`/`memory_target_slot_tag`，scheduler.py:1024-1025 已注入。**weekday_template 路径下字段齐全，无风险。**

2. **legacy_flat 路径无法使用**：legacy_flat 不生成 template_context，benchmark_time_planner 会直接 `raise ValueError`。**但当前 build_workload.py 强制用 legacy_flat，所以不能直接切。**

3. **time_scheduler LLM 的语义差异**：LLM time_scheduler 会根据 scenario 语义微调时间（如"下雨天可能推迟"），benchmark_time_planner 是固定 slot 时间。但对 benchmark 而言，**固定时间反而更可复现**，这是优势不是风险。

4. **first_session 的 slot_tag**：`_SLOT_STARTS` 已包含 `first_session`→10:30，覆盖完整。

### 结论
- **weekday_template 路径下切 benchmark_time_planner：零风险**，字段齐全，逻辑正确，且更可复现。
- **当前真正的问题是 legacy_flat 硬编码**：修复 `build_workload.py:52` 让它尊重 profile 配置（或直接传 `cfg.SCHEDULE_LAYOUT`），即可启用 weekday_template → benchmark_time_planner 自动生效，每 session 省 ~39s。
- legacy_flat 路径若也要用 benchmark_time_planner，需给 legacy_flat 的 schedule 补 template_context，工作量较大，不建议。

## 二、Stage 3 并发数据依赖评估

### 循环内操作清单（workload_builder.py:145-191）
每个 session 串行执行：
1. `screenwriter.generate_script(schedule, topics, ...)` → Script
2. `allocator.build_test_bindings_for_session(session_id)` → bindings（读 allocator）
3. `set_schedule_test_bindings(schedule.id, bindings)` → 写全局 dict
4. `location_planner.plan_locations(scenario, script, ...)` → Script（调 LLM，条件性）
5. `_prefill_route_for_script(script)` → 原地修改 script（离线沙盒）
6. `populate_case_metadata(script, session_id)` → **空函数 no-op**（scoring.py:351）
7. `compiler.compile_for_script(script, session_id, ...)` → specs（读全局 bindings）
8. `allocator.sync_answer_spec_ids_for_session(session_id, bindings)` → 写 allocator._test_chains
9. `compiled_specs.extend(new_specs)` → 写主线程列表
10. `scripts_archive[sid] = script.model_dump()` → 写主线程 dict
11. `_extract_nav_fact(script, ...)` → 写主线程列表

### 依赖分析

#### (a) screenwriter 的实例状态——**有依赖，但 benchmark_time_planner 路径下消除**
`screenwriter.pre_time` / `memory_topic_time` 是跨 session 状态：
- 写：screenwriter.py:543 `self.pre_time = end_time`；550 `self.memory_topic_time = result_memory_topic_time`
- 读：screenwriter.py:469 `pre_time=self.pre_time`（传给 LLM time_scheduler）；471 `memory_topic_time=self.memory_topic_time`（传给 LLM time_scheduler）；648 fallback 计算 nav 日期

**关键**：这些读取**仅发生在 LLM time_scheduler 分支**（screenwriter.py:460-473）。走 benchmark_time_planner 时（458-459），time_result 完全从 template_context 计算，不读 self.pre_time/memory_topic_time。648 行的 fallback 也只在 `calendar_date` 缺失时触发，weekday_template 下不会。

→ **切到 benchmark_time_planner 后，screenwriter 实例状态不再参与计算，session 间无状态依赖，可安全并发。**

#### (b) location_planner——**无跨 session 状态**
`get_location_planner()` 是单例，但 `plan_locations` 是纯函数式调用（输入 scenario+script+profile → 输出 script），无可变实例状态。可并发。

#### (c) allocator——**读多写少，需锁**
- `build_test_bindings_for_session`：读 `self._slots`，纯读
- `sync_answer_spec_ids_for_session`：写 `self._test_chains` 的 node.answer_spec_id

`_test_chains` 是 dict，不同 session 写的是不同 chain 的不同 node（按 session_id 匹配）。**理论上无写冲突**，但 Python dict 写入非线程安全，并发需用锁或回到主线程串行执行 sync 步骤。

#### (d) 全局 `_schedule_test_bindings_store`——**按 schedule.id 隔离**
`resolver.py:12` 全局 dict，`set_schedule_test_bindings` 按 schedule.id 写入。不同 session 的 schedule.id 不同，**无冲突**。但 dict 写入仍需锁保护。

#### (e) compiler——**无状态**
`BenchmarkAnswerCompiler` 的 `_rng()` 每次 new `random.Random(seed)`，无可变状态。`compile_for_script` 读全局 bindings（按 script.schedule.id 查），不同 session 隔离。**可并发。**

#### (f) 主线程聚合（compiled_specs/scripts_archive/nav_facts）——**需回到主线程**
这些是结果收集，并发线程只返回各自结果，由主线程合并即可。

### 并发可行性结论

**切 benchmark_time_planner 后，Stage 3 可安全并发**，前提：
1. **LLM 调用部分（screenwriter + location_planner）完全可并发**——这是耗时主体（~77s/session），并发收益最大
2. **非 LLM 后处理（bindings/sync/compile）**——按 session 隔离，可用线程池并发 + 主线程聚合，或简单加锁
3. **screenwriter 实例可共享**——benchmark_time_planner 路径下无状态依赖，单例多线程调用安全（LangChain ChatOpenAI 本身线程安全）

### 推荐并发架构（无需 LLM 改造）
```
# 伪代码
with ThreadPoolExecutor(max_workers=4) as pool:
    futures = {
        pool.submit(_process_one_session, sid, schedule, topics, ...): sid
        for sid, schedule in skeletons
    }
    for fut in as_completed(futures):
        sid = futures[fut]
        script, new_specs, nav_fact = fut.result()
        # 主线程串行聚合（避免锁）
        compiled_specs.extend(new_specs)
        scripts_archive[str(sid)] = script.model_dump(...)
        if nav_fact: nav_facts.append(nav_fact)
        # sync_answer_spec_ids 也回主线程串行执行
```
其中 `_process_one_session` 含 screenwriter + location_planner + route + compile（全在 worker 内），返回结果由主线程聚合。**sync_answer_spec_ids_for_session** 可放主线程（轻量），或加锁放 worker。

## 三、关于"场景并发抛开 LLM"的构想

用户指出场景生成本质是规则式的，LLM 只是在实现规则。基于此，可构想一个**纯规则式 screenwriter**作为更激进的优化：

### 现状
screenwriter 让 LLM 根据 scenario + topics 生成 stages（对话阶段描述），每个 stage 是一段 description 文本。LLM 的价值在于：
- 把抽象 topic（如"偏好：喜欢爵士乐"）物化成自然对话阶段描述
- 根据 schedule_type（pre/memory/standard）组织对话结构
- 嵌入 test-chain 的 stage 前缀（如 `preference_setup:`、`procedural_recall:`）

### 可规则化的部分
1. **stage 结构骨架**：每种 schedule_type 的 stage 数量和角色是固定的（pre=2-3阶段、memory=1-2阶段、standard=2阶段），可模板化
2. **stage 前缀**：`_validate_prefixed_stage_contract` 要求的前缀（preference_setup/recall/update 等）是确定性的，由 topic_assignments 直接决定
3. **topic 描述填充**：每个 topic 自带 name/description，可直接填入模板

### 难以规则化的部分（LLM 真正价值）
1. **自然语言变体**：同一意图用不同口吻表达，避免对话机械重复
2. **上下文衔接**：前一轮提到的事在后续 stage 自然呼应
3. **memory 场景的叙事铺垫**：pre 阶段如何自然引出 memory 事件

### 折中方案：模板 + LLM 轻量化
- 用模板生成 stage 骨架（含正确前缀），保证 contract 100% 通过，**消除重试**
- 仅让 LLM 做"润色"（可选），或直接用模板输出（接受一定机械性换取速度）
- 这能把 screenwriter 从 77s 降到 ~0s（纯模板）或 ~10s（轻量 LLM 润色）

### 风险
- 模板化 stage 的对话多样性下降，可能影响 user-sim 的真实感（但 workload 阶段不跑 user-sim，只生成 script 骨架）
- test-chain 的 stage 前缀契约必须 100% 兼容，需对照 `_validate_prefixed_stage_contract` 严格实现
- 若后续评测发现模板化 script 导致助手行为退化，需回退

## 四、综合建议（按 ROI 排序）

| 优化 | 预期收益 | 风险 | 工作量 |
|------|---------|------|--------|
| ① 修 build_workload.py:52 尊重 profile 配置（启用 weekday_template + benchmark_time_planner） | 省 39s/session（~50%） | 零风险（字段齐全） | 1 行 |
| ② Stage 3 线程池并发（4 worker） | 再提速 ~4× | 低（需聚合回主线程） | 半天 |
| ③ screenwriter 模板化（消除 LLM + 重试） | 再省 38s/session | 中（需兼容 contract） | 1-2 天 |
| ④ scenario_validator 缓存预热到磁盘 | 省 Stage 1 若干次 LLM | 低 | 半天 |

组合 ①+② 即可把 test 从 ~40 分钟降到 ~10 分钟。加 ③ 可降到 ~2 分钟。
