# Phase4 Replay Gap Closeout

## 承接关系

本文直接承接：

- [Reasoning Truth And Phase4 Handoff](./2026-03-25-1010-reasoning-truth-and-phase4-handoff.md)

这份记录新增的内容不是再次讨论 Phase4 的问题定义，而是补上三件事：

- 实际落地 `replay gap` 修复，而不再停留在定位
- 用最小回归测试和纯 V2 probe 证明 `eval/replay` 已能消费不带旧字段的 workload
- 把本轮 `review-diff` 结论和剩余风险明确写给下一位接手人

## 任务摘要

- 用户确认“现在要做的就是 Phase4”，要求直接开始实现。
- 本轮聚焦目标：
  - 修复 `EvaluationPipeline.run()` 对 V2 `WorkloadBundle` 仍读取旧 `answers` / `test_cases` 字段的问题
  - 补齐 replay 运行时对 `compiled answer specs` 的消费回退，避免只是不崩、但丢失 truth context
- 本轮没有继续做 benchmark 答案层重构，也没有推进 reasoning truth 的结构重构。

## 变更文件

- `miletalk/evaluation/pipeline/orchestrator.py`
- `miletalk/evaluation/pipeline/session_runner.py`
- `miletalk/evaluation/conflict_builder.py`
- `tests/generateScript/test_memory_update_pipeline.py`
- `tests/generateScript/test_conflict_builder.py`
- `docs/agent_updates/2026-03-25-1102-phase4-replay-gap-closeout.md`

## 关键修改

### 1. `orchestrator.py`

- 删除 replay load 阶段对 `_workload_bundle.answers` 和 `_workload_bundle.test_cases` 的旧读取。
- 保留并确认 V2 路径只恢复：
  - `test_chains`
  - `answer_specs`
  - `navigation_facts`
  - `world_fixtures`

直接效果：

- 纯 V2 bundle 不再因为访问不存在的 `answers` 字段而抛 `AttributeError`
- `eval` / `benchmark-replay` 的 canonical truth source 收敛回 `test_chains + answer_specs`

### 2. `session_runner.py`

- 为时间冲突场景补了 `compiled spec -> conflict context` 回退：
  - `answer_store` 里没有旧 schedule answer 时，允许直接从 `ScheduleAnswerSpec` 合成 `conflict_spec`
- 为程序性 recall 场景补了 `compiled spec -> procedural context` 回退：
  - `answer_store` 里没有 procedural truth 时，允许从 `ProceduralAnswerSpec` / procedural `MemoryUpdateAnswerSpec` 注入当前应生效的流程
- 把 `_init_answer_capture_state()` 改成不再默认“没有 answer_store 就提前退出”，从而让 replay-only 的 compiled-spec 回退真正可用
- 同时给 live-only 的 avoidance / reasoning answer 保存逻辑补上 `has_answer_store` 守卫，避免把 replay fallback 和 live capture 混到一起

直接效果：

- replay 模式不再默认假设“answer_store 已从 workload bundle 恢复”
- 程序性 recall 和时间冲突场景都可以直接消费 V2 frozen truth

### 3. `conflict_builder.py`

- 在 `review-diff` 自审里发现 replay fallback 有一段与 `build_conflict_spec()` 重复的冲突 spec 组装逻辑
- 本轮顺手抽出了 `build_conflict_spec_from_summary()` 作为共享 helper，避免 replay 路径再堆一份旁路实现

### 4. 回归测试

- 新增 `test_pipeline_injects_procedural_truth_into_recall_context_from_compiled_spec`
- 新增 `test_pipeline_run_accepts_v2_only_workload_bundle`
- 新增 `test_pipeline_attaches_conflict_spec_from_compiled_schedule_spec`

这三条分别覆盖：

- procedural recall 的 compiled-spec 回退
- `EvaluationPipeline.run()` 消费纯 V2 bundle
- temporal conflict 场景的 compiled-spec 回退

## 验证

### 已运行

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
- 轻量 CLI 校验
  - `PYTHONPATH=. python scripts/run_eval.py benchmark-audit --workload "output/workloads/2026-03-25-09-46-01/workload.json"`
  - 结果：命令成功，auditor report 正常写出

### 未运行

- 没有跑真实 `python scripts/run_eval.py eval --workload ...`
- 没有跑真实 `python scripts/run_eval.py benchmark-replay --workload ...`

原因：

- 这两条命令会拉起完整 LLM agent 链，不属于本轮“最小可证伪验证”
- 当前更可靠的本地闭环是“最近 pytest + 纯 V2 probe”

## review-diff 结论

- 这轮修复没有留下新的阻塞性问题
- 已检查：
  - 文件长度：`session_runner.py` 747 行、`orchestrator.py` 668 行，均超过经验阈值，但当前仍属于同一运行时编排职责，未在本轮继续拆分
  - 模块耦合：没有新增违反 `core -> evaluation -> presentation` 分层的反向依赖
  - 重复实现：发现一处时间冲突 spec 组装逻辑重复，已在本轮抽成 `build_conflict_spec_from_summary()`
- 最终结论：当前 diff 可以作为 Phase4 replay gap 的收口提交继续向前，不需要再补一轮结构性返工

## 剩余风险与后续

- `eval` / `benchmark-replay` 的真实 assistant 端到端 smoke 仍未跑；如果下一步要收发布级信心，应补真实 CLI replay
- 前序 handoff 中提到的 `benchmark 答案层重构` 仍未开始，这轮只修了 replay 消费路径
- reasoning truth 仍未切到“完全由子 preference specs 派生”的最终模型；这次没有动 `sub_spec_ids` 编译链

## 下一位接手人建议顺序

1. 先读：
   - `docs/agent_updates/2026-03-25-1010-reasoning-truth-and-phase4-handoff.md`
   - `docs/agent_updates/2026-03-25-1102-phase4-replay-gap-closeout.md`
2. 先跑：
   - `PYTHONPATH=. pytest -q tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_conflict_builder.py`
3. 如果要继续收 replay 置信度，再补：
   - 一个真实 `scripts/run_eval.py eval --workload ...`
   - 或一个真实 `scripts/run_eval.py benchmark-replay --workload ...`
4. 当前仍未解决：
   - benchmark 答案层重构
   - reasoning truth / `sub_spec_ids` 派生链
5. 不要盲信这些本地状态：
   - `miletalk/configs/pipeline.py` 里的 profile 缩档改动是本地实验
   - `.cursor/skills/review_agent_output/SKILL.md` 是无关脏改动
   - `output/workloads/` 下的产物和 `auditor_report.json` 只是本地运行结果，不是 source of truth
