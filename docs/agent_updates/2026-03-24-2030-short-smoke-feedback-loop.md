# Short Smoke Feedback Loop

## 承接关系

本文直接承接前辈留下的 handoff：

- [TestChain V2 Spec Consistency Handoff](./2026-03-24-1905-testchain-v2-spec-consistency-handoff.md)

这两份记录的分工是：

- 前一份 handoff 负责说明 benchmark / `answer_specs` / `node.answer_spec_id` 一致性问题是怎么收敛到“还差最后一次 smoke 确认”的。
- 本文只负责说明我如何把 `smoke` 缩成短反馈档，并补上那次最终确认。

如果你是下一位接手人，建议先读前一份 handoff，再读本文；前者解释“原问题与修复背景”，本文解释“现在最先该跑哪条短链路”。

## 任务摘要

- 请求：继续接手 `TestChain V2` / benchmark spec consistency 收尾，同时探索一条反馈更短的测试链路。
- 用户偏好：优先用更小的 `smoke` 参数，而不是每次都跑当前这条接近全量的 benchmark smoke。

## 变更文件

- `miletalk/configs/pipeline.py`
- `docs/CONFIGURATION_GUIDE.md`
- `docs/TESTING_GUIDE.md`

## 关键修改

### 1. 把 `smoke` profile 收缩为短反馈档

在 `miletalk/configs/pipeline.py` 中，将 `smoke` 从原先的 10 天 / 多轮 preference+procedural / 带 memory+navigation+avoidance 的较重配置，收缩为：

- `DAY_COUNT = 3`
- `MEMORY_COUNT = 0`
- `NAVIGATION_COUNT = 0`
- `MEMORY_GAP_DAY_RANGE = (0, 0)`
- `WORKDAY_OPTIONAL_RANGE = (0, 0)`
- `WEEKEND_OPTIONAL_RANGE = (0, 0)`
- `PREFERENCE_COUNT = 1`
- `PROCEDURAL_COUNT = 1`
- `AVOIDANCE_COUNT = 0`
- `SECOND_ROUND_PREFERENCE = 0`
- `SECOND_ROUND_PROCEDURAL = 0`

目标是把 `smoke` 明确定位成：

- 快速验证 `benchmark-build` 主链路是否还能生成有效 bundle
- 快速验证 `answer_specs` / `test_chains` / `BenchmarkAuditor` 的一致性
- 优先覆盖当前最关心的 `preference` / `procedural` / `reasoning` 路径

### 2. 同步 canonical 文档中的 profile 心智模型

在 `docs/CONFIGURATION_GUIDE.md` 和 `docs/TESTING_GUIDE.md` 中补充说明：

- `smoke` 是快速反馈档，不再追求 coverage-complete
- 如果需要更广覆盖，应改用 `--profile test` 或 `--profile production`
- 读 `BenchmarkAuditor` 结果时，先看 `validation errors`，不要把 `coverage gaps` 直接等同于构建失败

## 探索与验证

### 1. 先排除一个误导样本

我先对用户当前终端刚生成的 `output/workloads/2026-03-24-20-14-34/workload.json` 做了独立审计，结果出现大量 `missing_compiled_spec` / `node_missing_answer_spec_id`。

后续确认该 bundle 只有：

- `scripts = 5`
- `test_chains = 93`
- `answer_specs = 7`

这说明它是一次**中途终止后的部分产物**，不能用于判断当前代码真实状态。

### 2. 受控小构建验证

在不改 CLI 的前提下，直接调用 `build_workload(...)` 做了一次小规模 benchmark build：

- `benchmark_profile_id = p008`
- `day_count = 3`
- `memory_count = 0`
- `navigation_count = 0`
- `preference_count = 1`
- `procedural_count = 1`
- `avoidance_count = 0`
- `second_round_* = 0`

结果：

- 输出目录：`output/workloads/2026-03-24-20-23-01/`
- `scripts = 9`
- `test_chains = 7`
- `answer_specs = 14`
- `BenchmarkAuditor.passed = True`
- `validation_error_count = 0`

覆盖到的关键路径：

- `preference_recall`
- `memory_update`
- `procedural_recall_explicit`
- `preference_reasoning`

### 3. 真实 CLI smoke 验证

在把 `smoke` profile 改成上述小参数后，执行了真实 CLI：

```bash
python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit
```

结果：

- 输出目录：`output/workloads/2026-03-24-20-27-01/`
- `BenchmarkAuditor`：`passed = True`
- `total specs = 21`
- capability 覆盖：`preference=13`, `procedural=5`, `reasoning=3`
- lifecycle 覆盖：`setup=11`, `recall=5`, `update=2`
- 退出码：`0`
- 终端耗时：约 `166.6s`

保留的 `coverage gaps`：

- `memory`
- `navigation`
- `avoidance`
- `schedule`
- `case_type:procedural_recall`

这与新 `smoke` 的设计目标一致，不属于 hard validation failure。

### 4. 其他验证

- `ReadLints` 检查：
  - `miletalk/configs/pipeline.py`
  - `docs/CONFIGURATION_GUIDE.md`
  - `docs/TESTING_GUIDE.md`
- 结果：无新增诊断问题

## review-diff 结论

- 本轮改动集中在 profile 配置和文档心智模型，没有引入新的分层耦合或重复实现。
- 变更后的 `smoke` 已从“近全量 benchmark build”收缩为“短反馈 correctness sentinel”，与名称更一致。
- 未发现需要立刻返工的高风险问题。

## 剩余风险 / 后续

- 当前 `smoke` 不再覆盖 `memory` / `navigation` / `avoidance`；如果后续改动命中这些路径，不能只跑 `smoke`，应补 `--profile test` / `production` 或定制小构建。
- `coverage_targets` 对 `case_type:procedural_recall` 的 bucket 口径仍与 `procedural_recall_explicit` / `implicit` 存在偏差，这一项仍是已知低风险问题。
- 若以后要继续压缩反馈时间，优先方向不是再砍 `smoke`，而是单独给 `build_workload(...)` 暴露一个更显式的“小规模 benchmark preset”。

## 下一位接手人建议顺序

1. 先读：
   - `docs/agent_updates/2026-03-24-1905-testchain-v2-spec-consistency-handoff.md`
   - `docs/agent_updates/2026-03-24-2030-short-smoke-feedback-loop.md`
2. 如果你继续处理 `test_chains` / `answer_specs` / `benchmark-build` correctness，先跑：

```bash
python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit
```

重点先看：

- `validation errors` 是否为 `0`
- `BenchmarkAuditor` 是否 `passed`

不要先用 `coverage gaps` 判断失败与否，因为新的 `smoke` 本来就不追求 coverage-complete。

3. 如果你的改动命中以下路径，不要只停在 `smoke`：

- `memory`
- `navigation`
- `avoidance`
- `schedule`

这时应补 `--profile test` 或你自己的定制小构建。

4. 可以优先参考的干净产物：

- `output/workloads/2026-03-24-20-27-01/workload.json`

5. 不要把下面这份产物当作当前代码状态依据：

- `output/workloads/2026-03-24-20-14-34/workload.json`

原因是它是一次中途终止后的部分 bundle，`scripts` / `test_chains` / `answer_specs` 数量明显不一致，更适合当“异常样本”，不适合当基线。
