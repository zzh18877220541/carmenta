# Benchmark Answer Truth Handoff

## 承接关系

本文直接承接：

- [Phase4 Replay Gap Closeout](./2026-03-25-1102-phase4-replay-gap-closeout.md)
- [Reasoning Truth And Phase4 Handoff](./2026-03-25-1010-reasoning-truth-and-phase4-handoff.md)

如果还需要更早的定位背景，再向前读：

- [Replay Gap And Phase4 Handoff](./2026-03-25-0917-replay-gap-and-phase4-handoff.md)
- [CLI Chain Display Bug Localization](./2026-03-25-0926-cli-chain-display-bug-localization.md)

这份记录新增的内容不是再做一轮代码修复，而是补上三件事：

- 把 `Phase4` 已经实际改了什么、验证到哪一步，收敛成一份新人可直接接手的摘要
- 把 `preference / procedural / reasoning / avoidance / schedule / schedule conflict` 的答案来源层级讲清楚
- 把“benchmark 是否可以按每个用户维护一套冻结答案集合”这个问题给出明确结论

## 任务摘要

- 用户先确认 `Phase4 / replay gap` 就是当前要优先收的主线，随后要求直接实现。
- 本轮已实际修掉 `EvaluationPipeline.run()` 对纯 V2 workload 的消费缺口，并补了 replay 侧对 `compiled answer specs` 的 truth fallback。
- 在实现结束后，讨论重心转向 benchmark truth 边界：
  - `Static Data` 是否一定要存最终答案
  - workload 是否才是唯一必须冻结最终答案的层
  - 各类答案链路是否单源
  - benchmark 只有固定 `UserProfile` 集合时，是否可以按“每个用户一套答案集合”来建 benchmark

## 一句话总结

- `workload` 必须是 replay 唯一需要的最终 truth owner。
- `Static Data` 不一定要存最终答案；它可以只是 build/freeze 时的 source material。
- `preference / procedural` 适合按 `profile_id -> canonical truth pack` 收敛成每用户一套 base truth。
- `reasoning` 不适合维护独立 authored answer；它应是从 child preference truths 派生出来的 derived truth。
- `schedule / schedule conflict / navigation / avoidance` 仍更像 workload-level truth，不应硬塞进 per-profile base truth pack。

## Phase4 已经落地的改动

本轮实际代码改动集中在：

- `miletalk/evaluation/pipeline/orchestrator.py`
- `miletalk/evaluation/pipeline/session_runner.py`
- `miletalk/evaluation/conflict_builder.py`
- `tests/generateScript/test_memory_update_pipeline.py`
- `tests/generateScript/test_conflict_builder.py`

### 1. `orchestrator.py`

- 删除 replay load 阶段对旧 V1 字段 `_workload_bundle.answers` / `_workload_bundle.test_cases` 的读取。
- replay 侧收敛到 V2 真实冻结契约：
  - `test_chains`
  - `answer_specs`
  - `navigation_facts`
  - `world_fixtures`

直接效果：

- 纯 V2 `WorkloadBundle` 不再因为访问不存在字段而崩溃
- `eval` / `benchmark-replay` 的 truth owner 回到 `workload` 内的冻结事实

### 2. `session_runner.py`

- 为 procedural recall 补了 `compiled spec -> procedural context` 回退
- 为 temporal conflict 补了 `compiled spec -> conflict context` 回退
- `_init_answer_capture_state()` 不再默认“没有 `answer_store` 就提前退出”，从而允许 replay-only 路径直接消费 `compiled_answer_specs`
- live-only 的 avoidance / reasoning 保存逻辑也加了 `has_answer_store` 守卫，避免把 live capture 和 replay fallback 混在一起

直接效果：

- replay 不再依赖 workload 内存在旧 `answers` 快照
- procedural recall 与 temporal conflict 都可以直接由 workload 冻结 truth 驱动

### 3. `conflict_builder.py`

- 抽出 `build_conflict_spec_from_summary()`，消掉 replay fallback 与 live path 间重复的冲突 spec 组装逻辑

## Phase4 已做验证

### 已跑过

- `ReadLints`
  - `miletalk/evaluation/pipeline/orchestrator.py`
  - `miletalk/evaluation/pipeline/session_runner.py`
  - `miletalk/evaluation/conflict_builder.py`
  - `tests/generateScript/test_memory_update_pipeline.py`
  - `tests/generateScript/test_conflict_builder.py`
- `PYTHONPATH=. pytest -q tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_conflict_builder.py tests/evaluation/test_workload_bundle.py`
  - `23 passed`
- `PYTHONPATH=. pytest -q tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_conflict_builder.py`
  - `11 passed`
- 纯 V2 replay probe
  - 结果：`sessions_completed=1`
  - 结果：`compiled_specs=1`
- `PYTHONPATH=. python scripts/run_eval.py benchmark-audit --workload "output/workloads/2026-03-25-09-46-01/workload.json"`
  - 结果：命令成功

### 没跑过

- 真实 `python scripts/run_eval.py eval --workload ...`
- 真实 `python scripts/run_eval.py benchmark-replay --workload ...`

原因：

- 这两条会拉起完整 LLM agent 链
- 本轮收口目标是验证 V2 workload replay contract，而不是做发布级端到端 smoke

## 关于 benchmark 数据多样性的结论

### 我当前的判断

如果 benchmark 的定位是：

- 固定 profile 集合
- 固定 workload freeze
- 重点考察 replay/review/scoring 的可重复性与可审计性

那么：

- **“每个用户一套冻结答案集合”是可行的**
- **没有必要为同一个 profile 维护多套等价 gold answers**

但是要加两个边界：

1. 这套“每用户一套答案集合”主要适用于 `preference / procedural` 这类 persona-level base truth
2. 不要把它外推成“已经覆盖人群多样性”；它更准确的论文口径应是“固定 profile benchmark”，而不是“总体人群 benchmark”

### 为什么我认为这样可以

- diversity 可以主要来自：
  - 不同 `UserProfile`
  - 不同 testcase topology
  - 不同 scenario / update / verify / reasoning 组合
- 不一定要来自“同一 profile 多套 gold answers”
- benchmark 更重要的是 freeze 后 replay 稳定，而不是训练式数据扩增

## 我们讨论后的答案链路结论

下面的“来源”都分成两层来看：

- build-time source：build workload 时答案从哪里编出来
- workload owner：freeze 之后，replay 实际应该只认什么

### 1. Preference

当前 build-time source：

- 主路径：`data/benchmark/preference_answers.yaml`
- 名义上的 fallback：topic compilation spec（`candidate_values` / `update_replacements` / `render_hints`）

当前问题：

- `answer_compiler.py` 的逻辑仍保留了“bank 优先，topic fallback 次之”
- 但当前 runtime topic manager 没有把 compilation spec 干净 merge 回 topic 域模型
- 结果是它更像“设计上双源，代码上单主源 + 半迁移 fallback”

建议结论：

- 对 benchmark 来说，`preference` 最适合收敛成 **每用户一套 base truth**
- 也就是 `(profile_id, topic_id) -> canonical_value / update_replacements / render_hints`
- 最终只在 workload 里冻结 `PreferenceAnswerSpec` / `MemoryUpdateAnswerSpec` / `MemoryVerifyAnswerSpec`

### 2. Procedural

当前 build-time source：

- 主路径：`data/benchmark/procedural_answers.yaml`
- 名义上的 fallback：topic compilation spec（`benchmark_steps` / `update_replacements` / `render_hints`）

当前问题：

- 结构和 preference 基本同型
- 也是“设计上双源，当前实现上更像 bank 主源”

建议结论：

- 对 benchmark 来说，`procedural` 也适合收敛成 **每用户一套 base truth**
- 也就是 `(profile_id, topic_id) -> canonical_steps / update_replacements / render_hints`
- 最终只在 workload 里冻结 `ProceduralAnswerSpec` / `MemoryUpdateAnswerSpec` / `MemoryVerifyAnswerSpec`

### 3. Reasoning

当前 build-time source 不是单源，而是两层：

- 组信息来自 `data/preference_topic.yaml`
  - `reasoning_group`
  - `reasoning_super_category`
- 子偏好具体值来自 `preference` 的答案源
  - 当前主路径仍是 `data/benchmark/preference_answers.yaml`

当前问题：

- `ReasoningAnswerSpec` 已有 `sub_spec_ids` 字段
- 但 compiler 还没有真正把链级 reasoning spec 和 child preference specs 显式绑定起来
- 这使 reasoning 仍处于“部分 derived、部分隐式耦合”的过渡态

建议结论：

- `reasoning` 不应拥有独立 authored answer
- 它应是 **derived truth**
- child `PreferenceAnswerSpec` 才是唯一内容源
- `ReasoningAnswerSpec` 只保存：
  - `selected_topic_ids`
  - `expected_super_category`
  - `sub_spec_ids`

### 4. Avoidance

当前 build-time source：

- `miletalk/i18n.py` 中的 `false_memories`
- allocator 抽样后写入 `case_payload`
- compiler 把 `case_payload` 复制为 `AvoidanceAnswerSpec`

当前问题：

- 语义上接近单源
- 但“benchmark canonical truth 存在 i18n”这一点是错层的

建议结论：

- `avoidance` 仍属于 workload-level truth，而不是 per-profile base truth
- 但模板来源应迁出 `i18n.py`，转入 `data/benchmark/`

### 5. Schedule

当前 build-time source 是多来源：

- `event_time` 来自时间规划
- `canonical_slots` 优先来自 `data/benchmark/schedule_answer_overrides.yaml`
- 查不到再 fallback 到 `schedule_answer_pool`
- 当前 session route/location 则在 workload freeze 前由 `location_planner` 查询并写进 script

当前问题：

- base truth、route location、Outside State 查询边界没有完全收干净
- 它和 `preference / procedural` 不是同一个 truth 层

建议结论：

- `schedule` 仍更像 workload-level truth
- 不建议把它并入 per-profile answer pack
- 普通 schedule truth 最终仍应在 workload 中显式冻结

### 6. Schedule Conflict

当前它不是独立 bank，而是派生 truth：

- base truth 来自普通 schedule answer
- temporal conflict 规则来自 `scene_temporal_*` 场景约束
- `conflict_builder.py` 按确定性规则构造 `ConflictSpec`

当前问题：

- 它可冻结，但 owner 还不够显式
- 现在更像“`ScheduleAnswerSpec + temporal rule` 的派生 truth”

建议结论：

- `schedule conflict` 仍属于 workload-level truth
- 不建议并入 per-profile answer pack
- 后续有两条路线：
  - 要么正式声明它是 `ScheduleAnswerSpec + temporal rule` 的确定性派生 truth
  - 要么新增显式 `ConflictAnswerSpec`

## 当前我赞成的统一方案

如果下一步要把 benchmark truth model 讲清楚，我赞成这样统一：

### A. 按层分工

- `data/*.yaml`
  - 只放 domain metadata / topology / grouping / lifecycle
- `data/benchmark/*`
  - 只放 benchmark source material
- `build/freeze step`
  - 把 source material 编译成最终 workload truth
- `workload`
  - 持有 replay 所需的全部 canonical truth
- `replay`
  - 只消费 workload，不再回查 static source，不再碰 Outside State

### B. 按 truth 类型分工

- per-profile base truth pack 只收：
  - `preference`
  - `procedural`
- workload-level truth 继续收：
  - `schedule`
  - `schedule conflict`
  - `navigation`
  - `avoidance`
- derived truth：
  - `reasoning`

## 论文口径下的判断

如果论文想主张的是：

- “这是一个固定 profile、固定 workload 的可重复 benchmark”

那么当前方向是成立的，尤其是在接受“每 profile 一套 base truth”之后，truth story 会明显更清楚。

如果论文想主张的是：

- “这是一个覆盖人群多样性、truth source 单一且完全显式的 benchmark dataset”

那么现在还不够，主要缺口在：

- `preference / procedural` 的 source 没完全收成单源
- `reasoning` 还没彻底转成 derived truth
- `avoidance` 仍挂在 `i18n`
- `schedule conflict` 仍更像隐式派生，而非显式独立 spec

## 下一位接手人建议顺序

1. 先读：
   - 本文
   - `docs/agent_updates/2026-03-25-1102-phase4-replay-gap-closeout.md`
   - `docs/agent_updates/2026-03-25-1010-reasoning-truth-and-phase4-handoff.md`
2. 如果要继续 Phase4 运行时收口，先跑：
   - `PYTHONPATH=. pytest -q tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_conflict_builder.py tests/evaluation/test_workload_bundle.py`
3. 如果要继续 benchmark truth 重构，优先读：
   - `miletalk/evaluation/testchain/answer_compiler.py`
   - `miletalk/evaluation/testchain/answer_specs.py`
   - `miletalk/evaluation/testcase_allocator.py`
   - `miletalk/evaluation/benchmark/answer_bank.py`
   - `miletalk/evaluation/agents/location_planner.py`
   - `miletalk/evaluation/conflict_builder.py`
4. 如果要先做 source 统一，我建议顺序是：
   - 先把 `preference / procedural` 收敛成单一 per-profile truth source
   - 再把 `reasoning` 改成 derived truth 并填 `sub_spec_ids`
   - 然后把 `avoidance` 从 `i18n` 迁到 `data/benchmark/`
   - 最后处理 `schedule` / `schedule conflict` 的显式 spec 化
5. 不要盲信这些本地状态：
   - `miletalk/configs/pipeline.py` 的 profile 缩档改动是本地实验
   - `.cursor/skills/review_agent_output/SKILL.md` 是无关脏改动
   - `output/workloads/` 下的本地产物只是调试结果，不是 canonical truth source
   - `data/benchmark/profile_truth_pack.yaml` 当前更像目标形态，不是现行运行单源
