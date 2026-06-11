# TestChain V2 Handoff Summary

## 目的

这份文档是本轮 `TestChain V2` 大重构的总接手摘要，供下一个 agent 直接继续工作。

它回答 5 个问题：

1. 我们的总体目标是什么
2. 这轮已经做了什么
3. 当前主路径的真实状态是什么
4. 哪些产物可以参考，哪些产物不要信
5. 还有哪些明确未解决的问题
6. 需要继续读哪些我之前写过的工作文档

## 总体目标
> 直接引用我之前给 user 说过的话
”要，而且我强烈建议分阶段做。这个不是“删几个兼容分支”的级别，而是一次真正的架构迁移。

按你现在定的目标来估算：

生产代码大概会动 18-24 个文件。
测试大概会动 8-12 个文件。
Canonical 文档大概会动 4-6 个文件。
总体文件数大概在 30-40 个之间。
如果按改动强度看，不是平均小修：

6-8 个文件会是重写级别，主要集中在 testchain / scheduler / allocator / workload / runtime / scoring。
8-10 个文件会是中等改造，主要是 reviewer、presentation、CLI、docs。
剩下的是删除兼容壳、别名和旧测试。
我会把它看成这几块工作量：

数据契约重构

miletalk/core/testchain_types.py
miletalk/core/models.py
miletalk/evaluation/workload.py
这里要把 TestChain/TestNode 扶正，并把 navigation / avoidance / reasoning 全部 topic 化。
这是最关键的设计层，工作量中等，但决定后面所有代码怎么改。
build 链路重构

scheduler.py
testcase_allocator.py
workload_builder.py
answer_compiler.py
这是第一大块，预计是最重的一段，因为现在旧模型主要还活在这里。
replay / runtime / trigger 重构

resolver.py
pipeline/orchestrator.py
pipeline/session_runner.py
这是第二大块，而且最容易出行为回归，因为 trigger、ground truth、answer capture 都绑在这里。
reviewer / scoring / presentation 收口

reviewer.py
scoring.py
workload_report.py
html_report.py
这部分改起来不一定最难，但耦合很高，容易漏。
删除 legacy 面

_LEGACY_* 前缀
legacy-flat
SessionTestBinding / TestCaseDefinition
test_bindings / case_metadata
各种 alias 和 compat shell
这一步看起来像“删除”，但一定要放到主链跑通之后做。
我建议分 4 个实施阶段，不建议一口气全做：

阶段 1
先做“新 canonical 契约”：

定死 TestChain/TestNode
topic 化 navigation / avoidance / reasoning
改 WorkloadBundle 契约
产出标准：

模型层和 workload 层已经不再依赖旧概念
阶段 2
重写 build 侧：

allocator
scheduler
workload_builder
answer_compiler
产出标准：

build 阶段只产 test_chains + answer_specs
不再生成 binding registry
阶段 3
重写 replay 侧：

resolver
orchestrator
session_runner
reviewer
scoring
产出标准：

runtime/review/scoring 全部从链节点读事实
不再依赖 primary binding、旧前缀和旧 fallback
阶段 4
做删除和收尾：

删 _LEGACY_*
删 legacy-flat
删旧 alias / re-export / compat API
改测试
同步 docs
产出标准：

全仓搜索不再出现旧模型和旧兼容词“

## 一句话状态

- `Phase1 / Phase2 / Phase3` 已完成。
- 当前主路径已经是：`WorkloadBundle V2 + test_chains + answer_specs + recall-only runtime semantics`。
- `avoidance` 泄露问题按用户要求**暂不处理**。
- `weekday-template` 的 memory slot 容量失败按用户要求**暂不处理**。
- 当前最值得接着做的不是再扩新功能，而是清理 benchmark 静态数据与 bundle/spec 一致性问题，然后进入 phase4 删除兼容层。

## 这轮完成的阶段

### Phase1

- 冻结 `TestChain` / `TestNode` 契约
- 收口 `NavigationTopic` / `AvoidanceTopic` / `ReasoningTopic`
- 升级 `WorkloadBundle` 到 V2-only

索引文档：

- [Phase1 契约收口](./2026-03-24-1001-phase1-testchain-v2-contract.md)

### Phase2

- build 侧开始真正导出 `test_chains`
- `SessionTestBinding` 降级为 compat 投影
- `workload_report` / `benchmark_auditor` 切到 `test_chains`

索引文档：

- [Phase2 Build 导出切换](./2026-03-24-1042-phase2-build-testchain-export.md)

### Phase3

- runtime / reviewer / scoring 主路径统一到 `recall`
- `test_chains + answer_specs` 进入 replay 消费路径
- update 后检查点在新主路径里统一当作 `recall`

索引文档：

- [Phase3 Runtime Recall 收口](./2026-03-24-1445-phase3-runtime-recall-unification.md)

## 中间审阅与配套工作

### 针对 p008 的中途审阅

- 这是我在 verify / recall 语义还未完全收口时，对 `p008` 跑出来的 bundle 和 diff 做的审阅。
- 价值：能看到当时为什么判断“verify -> recall 改了一半”。
- 注意：它反映的是**中途状态**，不要把里面的“当前行为”直接当最终结论。

索引文档：

- [p008 中途 review-test-data / review-diff](./2026-03-24-1204-review-test-data-diff-p008.md)

### review-test-data skill 的 V2 重写

- 我同步把 `.cursor/skills/review-test-data/` 更新到了当前仓库口径。
- 下一个 agent 如果继续做 bundle / 数据审阅，可以直接用新版 skill。

索引文档：

- [review-test-data skill V2](./2026-03-24-1700-review-test-data-skill-v2.md)

## 当前主路径的真实状态

### 已经成立的事实

- build/export 主路径：
  - `test_chains` 已是冻结导出真相
  - `answer_specs` 已是 canonical truth 载体
- replay/runtime 主路径：
  - `resolver` / `reviewer` / `scoring` 已按 recall-only 语义工作
  - update 后检查点虽然脚本层仍叫 `preference_recall:` / `procedural_recall_*:`
  - 但评分与 truth 解析会把它们归到 update case
- V2 导出层：
  - 新生成的 bundle 不应再出现 `TestNode.stage = "verify"`

### 仍然存在的 compat / 技术债

- `SessionTestBinding` / `TestCaseDefinition` 还在，仍作为 compat 壳存在
- `resolver.py` / `reviewer.py` / `scoring.py` / `orchestrator.py` 都还比较长
- 旧 `memory_update_verify` / `lifecycle_stage="verify"` 兼容分支还没删干净，只是已退居非主路径

## 我留下的关键产物索引

### 建议参考的产物

- [Phase2 小规模非空 `test_chains` smoke](../../output/workloads/2026-03-24-10-39-20/workload.json)
  - 价值：确认 phase2 后导出链已经能写出非空 `test_chains`

- [Recall-only 清理后的小规模 smoke](../../output/workloads/2026-03-24-14-20-18/workload.json)
  - 价值：确认 V2 导出层已经不再写出 `"stage": "verify"`

### 不建议直接信任的产物

- [p008 中途失败产物](../../output/workloads/2026-03-24-11-46-48/workload.json)
  - 原因：它对应的是 verify / recall 语义未完全统一时的中途状态

- [当前你让我审的 bundle](../../output/workloads/2026-03-24-16-47-11/workload.json)
  - 原因：静态数据和 `answer_specs` 还有明确问题，见下文“未解决问题”

## 当前明确未解决的问题

### 用户已明确要求暂不处理

- `avoidance` 题面泄露
- `weekday-template` 的 memory slot 容量失败

### 真正应该由下一个 agent 接着处理的问题

1. **benchmark 静态数据错配**
   - `pref_setup_route_avoid` / `pref_setup_gas_brand` 不是当前真实 topic id
   - `pref_setup_charge_limit` 的 `requires: electric` 与 answer bank / profile tags 不一致
   - `proc_setup_school_pickup` 给了 `no_parent` profile

2. **bundle / answer spec 一致性问题**
   - `memory_update.base_spec_id` 错链，指向不存在的 `...:update:...:setup`
   - `answer_spec_id` 不唯一，尤其 reasoning setup spec 会重复
   - `node.answer_spec_id` 仍大量是 `null`

3. **`2026-03-24-16-47-11` 不是最终可接受产物**
   - 它仍带着旧的 `verify` 残影
   - 它的 `answer_specs` 结构也不干净
   - 这份产物更适合当“问题样本”，不适合当 benchmark 基准

## 推荐的下一步顺序

1. 先修静态 benchmark 数据：
   - `data/benchmark/preference_answers.yaml`
   - `data/benchmark/procedural_answers.yaml`
   - 必要时对照 `data/preference_topic.yaml` / `data/procedural_topic.yaml` / `profiles.yaml`

2. 再修 `answer_specs` 生成逻辑：
   - `base_spec_id`
   - `answer_spec_id` 唯一性
   - `node.answer_spec_id` 回填

3. 然后重新生成一个新的 benchmark workload
   - 优先重新审 `p008`
   - 新产物出来后再跑一次 `/review-test-data`

4. 最后再进入 `phase4`
   - 删除 compat bindings / legacy case registry
   - 收缩旧 verify 分支
   - 做模块拆分清理

## 下一个 agent 最少要先读什么

如果要继续接手，建议最少按这个顺序读：

1. [Phase1 契约收口](./2026-03-24-1001-phase1-testchain-v2-contract.md)
2. [Phase2 Build 导出切换](./2026-03-24-1042-phase2-build-testchain-export.md)
3. [Phase3 Runtime Recall 收口](./2026-03-24-1445-phase3-runtime-recall-unification.md)
4. [review-test-data skill V2](./2026-03-24-1700-review-test-data-skill-v2.md)
5. [当前问题产物 `2026-03-24-16-47-11`](../../output/workloads/2026-03-24-16-47-11/workload.json)

可选补充：

6. [p008 中途审阅记录](./2026-03-24-1204-review-test-data-diff-p008.md)
7. `TODO/TODO.md`

## 我本轮跑过的关键验证

### 代码 / 契约侧

```bash
PYTHONPATH=. pytest -q tests/core/test_testchain_v2_contracts.py
PYTHONPATH=. pytest -q tests/evaluation/test_workload_bundle.py
PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py
PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py
PYTHONPATH=. pytest -q tests/evaluation/test_scheduler_weekday_template.py
PYTHONPATH=. pytest -q tests/cli/test_run_eval_cli.py
PYTHONPATH=. pytest -q tests/generateScript/test_schedule_packages.py
PYTHONPATH=. pytest -q tests/generateScript/test_memory_update_answer_store.py
PYTHONPATH=. pytest -q tests/generateScript/test_memory_update_reviewer.py
PYTHONPATH=. pytest -q tests/generateScript/test_memory_update_pipeline.py
PYTHONPATH=. pytest -q tests/evaluation/test_scoring.py
PYTHONPATH=. pytest -q tests/core/test_prompt_contracts.py
```

### 最后一次 phase3 总验证

```bash
PYTHONPATH=. pytest -q \
  tests/core/test_testchain_v2_contracts.py \
  tests/evaluation/test_testcase_allocator.py \
  tests/generateScript/test_memory_update_answer_store.py \
  tests/generateScript/test_memory_update_reviewer.py \
  tests/evaluation/test_scoring.py \
  tests/generateScript/test_memory_update_pipeline.py \
  tests/evaluation/test_compiled_workload.py \
  tests/core/test_prompt_contracts.py
```

结果：

- `94 passed`
- 另有 `TestAssignment` dataclass 被 pytest 当类名扫描的 warning，属于已知非阻塞噪音

## 对下一个 agent 的最后提醒

- 不要再把 `verify` 当新主路径继续扩展了；当前方向已经明确是 recall-only。
- 下一步的核心不是“继续改框架名字”，而是**把静态数据和 `answer_specs` 生成修干净**。
- `2026-03-24-16-47-11` 这份 bundle 就是最好的现成问题样本，适合直接拿来修和复测。
