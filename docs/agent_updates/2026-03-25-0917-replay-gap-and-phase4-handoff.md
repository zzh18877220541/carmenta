# Replay Gap And Phase4 Handoff

## 承接关系

本文直接承接昨日收尾的多份 handoff：

- [Branch Integration And Landing](./2026-03-24-2113-branch-integration-and-landing.md)
- [Short Smoke Feedback Loop](./2026-03-24-2030-short-smoke-feedback-loop.md)
- [TestChain V2 Spec Consistency Handoff](./2026-03-24-1905-testchain-v2-spec-consistency-handoff.md)
- [TestChain V2 Handoff Summary](./2026-03-24-1713-testchain-v2-handoff-summary.md)

这份记录**不新增实现改动**，只新增一件事：

- 把上述 handoff 与当前 `master` 的真实代码、测试、git 状态做了一次交叉核对，区分出“已经落地的主线”和“仍未收尾的 replay / compat 债”。

## 任务摘要

- 请求：从 `2026-03-24-2030-short-smoke-feedback-loop.md` 开始往前溯源，理解 2026-03-24 这一天的重构主线，并识别当前还没做完的部分。
- 本次工作范围：
  - 阅读 `docs/agent_updates/` 承接链
  - 对照 canonical 文档、代码、测试、git 状态
  - 写一份给下一位 agent 的 newcomer-ready handoff
- 本次**没有修改生产代码**；只新增本 handoff 文档。

## 变更文件

- `docs/agent_updates/2026-03-25-0917-replay-gap-and-phase4-handoff.md`

## 我确认过的重构主线

### 1. `177b3bf`：TestChain V2 + recall-only 主路径扶正

这一步的核心不是 benchmark polish，而是架构迁移：

- `WorkloadBundle` 升级为 V2-only
- 冻结真相从旧 `test_cases` 转到 `test_chains + answer_specs`
- runtime / reviewer / scoring 开始按 recall-only 语义消费链路

对应的阶段性材料是：

- `2026-03-24-1713-testchain-v2-handoff-summary.md`
- 以及它索引的 `phase1` / `phase2` / `phase3` 记录

### 2. `503bc52`：benchmark spec correctness + smoke feedback loop

这一步是真正把 benchmark correctness 收口到“可审计状态”：

- 修静态 benchmark answer bank 与 profile/topic 约束
- 修 `answer_compiler` 的 `base_spec_id` / 唯一 spec id / reasoning payload 读取
- 修 `node.answer_spec_id` 回填
- 给 `BenchmarkAuditor` 增加 hard validation
- 把 `smoke` 缩成短反馈 correctness sentinel

也就是说，这一步解决的是：

- bundle 不只是“能 build”
- 而是“build 出来的 frozen truth 至少可被 auditor 信任”

### 3. `78dcfec`：CLI Rich 输出主路径 polish

这是一条并行线：

- `workload_builder.py` 的 build-time 输出换成 Rich
- `workload_report.py` 的 CLI summary / HTML 视图同步 polish
- `run_eval.py` 开始共享 console surface

这一条线提升的是可读性和 build feedback 体验，不是 benchmark truth contract 本身。

### 4. `f6f2ef4`：landing note / skill / task note 收尾

这一步主要是：

- 把前序 handoff、landing note、skill 更新补齐
- 让后续 agent 更容易从 task note 接手

## 当前真实状态

### 已被代码、测试、提交共同印证的事实

下面这些不是 handoff 口头描述，而是当前代码中确实成立的事实：

1. `WorkloadBundle` 当前是 V2-only，冻结真相是：
   - `test_chains`
   - `answer_specs`
   - 不再把 `answers` / `test_cases` 写入 bundle

2. build/export 主路径当前确实以 `test_chains + answer_specs` 为中心：
   - `workload_builder.py` 负责构建脚本、编译 specs、回填节点
   - `testcase_allocator.py` 负责 `sync_answer_spec_ids_for_session()`
   - `BenchmarkAuditor` 会直接检查 duplicate / missing / dangling spec refs

3. `smoke` 当前已被重新定义为短反馈 correctness sentinel：
   - 重点看 `validation errors`
   - `coverage gaps` 不能直接视为构建失败

4. build/report 主路径的 CLI 输出已经 Rich 化：
   - `miletalk/evaluation/workload_builder.py`
   - `miletalk/presentation/workload_report.py`

### 当前最重要的真实未完成项

#### 1. replay 路径仍残留 V1 字段读取，这是当前最需要优先处理的问题

`WorkloadBundle` 已不再提供：

- `answers`
- `test_cases`

但 `EvaluationPipeline.run()` 仍在读取：

- `_workload_bundle.answers`
- `_workload_bundle.test_cases`

这不是“风格债”，而是**可复现的运行时错误**。

我做了一个最小探针：

- 先构造一个只有 `test_chains + answer_specs` 的纯 V2 bundle
- 再直接调用 `EvaluationPipeline.run()`

结果稳定报错：

```text
AttributeError: 'WorkloadBundle' object has no attribute 'answers'
```

因此：

- `2026-03-24-21-07-48` 这类 `benchmark-build --audit` 成功产物，能证明 **build/audit 主线是通的**
- 但**不能证明 benchmark replay / eval 主线已经完全落地**

#### 2. Phase4 的 compat / legacy 清理还没做完

当前仍保留的迁移期兼容层包括：

- `SessionTestBinding`
- `TestCaseDefinition`
- `_LEGACY_*` stage prefixes
- `legacy-flat`
- scoring / resolver / tests 中的旧 procedural 前缀兼容

所以当前状态更准确的描述是：

- **新主路径已经成立**
- 但**旧兼容面远未清干净**

#### 3. `procedural_recall` coverage bucket 口径仍未统一

当前存在以下不一致：

- `coverage_targets.yaml` 使用 `case_type:procedural_recall`
- `BenchmarkAuditor` 实际统计的是 `procedural_recall_explicit`
- `reviews.json` / presentation / scoring 又已经拆成 explicit / implicit 两桶

这会让 `coverage gaps` 在 procedural bucket 上继续出现偏差。

这是**低风险指标债**，不是 hard validation blocker。

#### 4. CLI 只是“主路径 Rich 化”，不是“全仓输出统一”

仍保留较多裸 `print()` 的位置包括：

- `scripts/run_eval.py`
- `miletalk/evaluation/pipeline/orchestrator.py`
- `miletalk/evaluation/agents/director.py`

所以当前可读性提升主要集中在：

- benchmark/build 入口
- workload summary / report

而不是整个 CLI 生态。

#### 5. 当前工作区还有一个未提交、未写入 handoff 的进行中本地实验

当前 `git status` 只有一个脏文件：

- `miletalk/configs/pipeline.py`

它不是继续调整 `smoke`，而是把 `test` profile 也缩了一档：

- `DAY_COUNT: 30 -> 10`
- `MEMORY_COUNT: 7 -> 2`
- `NAVIGATION_COUNT: 7 -> 2`
- `MEMORY_GAP_DAY_RANGE: (0, 15) -> (0, 5)`

这说明用户当前可能正在继续探索“更短的反馈环”，但这部分：

- 还没写进 task note
- 也还没形成正式提交

不要把它误当成 2026-03-24 已经落地完成的重构结论。

## 我本次做过的核对与验证

### 文档与提交链核对

已串读并交叉核对：

- `AGENTS.md`
- `docs/README.md`
- `docs/AGENT_WORKFLOW.md`
- `docs/ARCHITECTURE.md`
- `docs/CONFIGURATION_GUIDE.md`
- `docs/TESTING_GUIDE.md`
- `docs/EVALUATION_SYSTEM.md`
- `docs/agent_updates/2026-03-24-1713-*.md`
- `docs/agent_updates/2026-03-24-1905-*.md`
- `docs/agent_updates/2026-03-24-1930-*.md`
- `docs/agent_updates/2026-03-24-2030-*.md`
- `docs/agent_updates/2026-03-24-2113-*.md`

并核对了当前关键提交：

- `177b3bf`
- `503bc52`
- `78dcfec`
- `f6f2ef4`

### 代码与测试核对

重点核对了这些入口与测试：

- `miletalk/evaluation/workload.py`
- `miletalk/evaluation/workload_builder.py`
- `miletalk/evaluation/testcase_allocator.py`
- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/benchmark/auditor.py`
- `miletalk/evaluation/pipeline/orchestrator.py`
- `miletalk/evaluation/scoring.py`
- `scripts/run_eval.py`
- `tests/evaluation/test_workload_bundle.py`
- `tests/evaluation/test_compiled_workload.py`
- `tests/evaluation/test_benchmark_auditor.py`
- `tests/cli/test_run_eval_cli.py`

### 直接运行过的最小探针

我额外做了两类直接探针：

1. `WorkloadBundle()` 当前确实**没有** `answers` / `test_cases` 属性
2. 使用纯 V2 bundle 调用 `EvaluationPipeline.run()`，可稳定复现：

```text
AttributeError: 'WorkloadBundle' object has no attribute 'answers'
```

## review-diff 结论

- 本次任务只新增 handoff 文档，没有生产代码改动。
- 当前最值得优先修的不是 benchmark build correctness，而是 replay 侧仍残留的 V1 字段读取。
- `2026-03-24-2113-branch-integration-and-landing.md` 对 build/audit + CLI integration 的描述基本可信，但**不能外推成“冻结 workload replay 已经完全落地”**。

## 剩余风险 / 后续

### 高优先级

- 修 `EvaluationPipeline.run()` 中对 `_workload_bundle.answers` / `.test_cases` 的直接访问
- 给 replay / `benchmark-replay` 增加真实 V2 bundle 覆盖测试，而不是只停在 argparse 或 build-side round-trip

### 中优先级

- 做真正的 Phase4 legacy 清理：
  - `_LEGACY_*`
  - `SessionTestBinding`
  - `TestCaseDefinition`
  - `legacy-flat`

### 低优先级

- 统一 `procedural_recall` coverage bucket 口径
- 继续把 `scripts/run_eval.py` / `orchestrator.py` / `director.py` 的控制台输出收敛到 Rich
- 再决定当前本地 `test` profile 缩档是否应正式纳入文档与提交

## 工作区提醒

- 当前分支：`master`
- 当前相对远端状态：`origin/master` 之前方，且本地已领先较多提交
- 当前唯一脏文件：`miletalk/configs/pipeline.py`

这个脏改动看起来是用户当前正在进行中的实验，不要擅自：

- 回滚
- 顺手文档化
- 混进别的提交

除非用户明确要求。

## 下一位接手人建议顺序

1. 先读：
   - 本文
   - `docs/agent_updates/2026-03-24-2113-branch-integration-and-landing.md`
   - `docs/agent_updates/2026-03-24-2030-short-smoke-feedback-loop.md`
   - `docs/agent_updates/2026-03-24-1905-testchain-v2-spec-consistency-handoff.md`
   - `docs/agent_updates/2026-03-24-1713-testchain-v2-handoff-summary.md`

2. 先决定你是接哪条线：

   - 如果你要确认 build/audit 主线没坏，先跑：

   ```bash
   PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit
   ```

   重点看：

   - `BenchmarkAuditor.passed`
   - `validation errors == 0`

   不要先拿 `coverage gaps` 判失败。

   - 如果你要继续收 replay / phase4，先复现 replay gap：

   ```bash
   python - <<'PY'
   from pathlib import Path
   from tempfile import TemporaryDirectory
   from miletalk.evaluation.workload import WorkloadBundle, WorkloadMetadata, WorkloadScriptEntry
   from miletalk.core.testchain_types import TestChain, TestNode, TestCaseType
   from miletalk.evaluation.pipeline import EvaluationPipeline
   from tests.generateScript.test_memory_update_pipeline import DummyAssistant

   with TemporaryDirectory() as td:
       path = Path(td) / "workload.json"
       bundle = WorkloadBundle(
           metadata=WorkloadMetadata(description="probe"),
           user_profile={
               "name": "张三",
               "gender": "男",
               "age": 30,
               "city": "杭州",
               "home_address": "某路1号",
           },
           scripts=[
               WorkloadScriptEntry(
                   session_id=1,
                   script_json={
                       "schedule": {
                           "schedule_type": "standard",
                           "scenario": {"id": "s1", "name": "日常通勤", "interval": 30},
                       },
                       "topics": [],
                       "stages": [{"description": "普通阶段"}],
                   },
               )
           ],
           test_chains=[
               TestChain(
                   test_id="tc_pref_1",
                   case_type=TestCaseType.PREFERENCE_RECALL,
                   nodes=[
                       TestNode(
                           session_id=1,
                           topic_id="pref_setup_user_nickname",
                           stage="recall",
                           answer_spec_id="tc_pref_1:preference",
                       )
                   ],
               )
           ],
           answer_specs=[
               {
                   "answer_spec_id": "tc_pref_1:preference",
                   "kind": "preference",
                   "test_id": "tc_pref_1",
                   "topic_id": "pref_setup_user_nickname",
                   "lifecycle_stage": "recall",
                   "canonical_value": "叫我老王",
                   "render_hints": [],
               }
           ],
       )
       bundle.save(path)
       EvaluationPipeline(assistant=DummyAssistant(), enable_console=False).run(str(path))
   PY
   ```

   你应该先看到当前报错：

   ```text
   AttributeError: 'WorkloadBundle' object has no attribute 'answers'
   ```

3. 如果你继续修 replay gap，先盯这些文件：

- `miletalk/evaluation/pipeline/orchestrator.py`
- `miletalk/evaluation/testchain/resolver.py`
- `miletalk/evaluation/workload.py`
- `tests/generateScript/test_memory_update_pipeline.py`
- `tests/evaluation/test_workload_bundle.py`
- `tests/evaluation/test_compiled_workload.py`

4. 只有在 replay 路径真正补绿之后，再考虑继续做 Phase4 删除：

- `_LEGACY_*`
- `SessionTestBinding`
- `TestCaseDefinition`
- `legacy-flat`
- 旧 procedural 前缀兼容分支

5. 不要盲目信任下面这些东西：

- `docs/agent_updates/2026-03-24-2113-branch-integration-and-landing.md`
  - 它证明的是 build/audit + CLI integration，不是 replay 全路径
- `coverage gaps`
  - 在当前 `smoke` 语义下不是 hard failure
- 当前工作区里的 `miletalk/configs/pipeline.py`
  - 这是尚未入文档、尚未提交的本地实验
