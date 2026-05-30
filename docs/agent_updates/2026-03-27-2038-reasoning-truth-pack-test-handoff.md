# Reasoning Truth Pack Test Handoff

## 承接关系

- 前序实现/收尾 handoff：
  [`2026-03-27-2015-reasoning-taxonomy-truth-pack-closeout-handoff.md`](2026-03-27-2015-reasoning-taxonomy-truth-pack-closeout-handoff.md)
- 本说明新增内容：
  前序文档主要记录“改了什么、跑过哪些基本验证”；本说明补的是“测试阶段继续验证时实际遇到的 bug、复现证据、可能原因，以及后续修复入口”。

## 本轮任务摘要

用户要求我接手 `reasoning taxonomy + profile truth pack` 这条线，继续做：

1. 测试
2. 验证结果
3. 根据 replay 过程判断还需要盯哪些指标

这轮我没有继续改代码，重点是做验证和 bug 定位。

## 本轮运行过的验证

### 1. pytest 回归

运行命令：

```bash
PYTHONPATH=. pytest -q \
  tests/evaluation/test_testcase_allocator.py \
  tests/evaluation/test_compiled_workload.py \
  tests/presentation/test_workload_report.py \
  tests/evaluation/test_benchmark_auditor.py \
  tests/evaluation/test_benchmark_answer_bank.py \
  tests/core/test_testchain_v2_contracts.py \
  tests/generateScript/test_memory_update_pipeline.py \
  tests/evaluation/test_scoring.py
```

结果：

- `146 passed, 1 warning`
- warning 是 `TestAssignment` dataclass 被 pytest 误判为 test class，和本轮 correctness 无关

### 2. 复核现成 benchmark-build 产物

复查了已有 fresh smoke workload：

- `output/workloads/2026-03-27-20-00-29/workload.json`
- `output/workloads/2026-03-27-20-00-29/auditor_report.json`

结论：

- `BenchmarkAuditor` 通过
- `validation_errors = 0`
- `answer_specs = 15`
- 其中 reasoning spec = `3`
- workload 中 reasoning 触发链已经冻结为 `domain + label + evidence_spec_ids`

### 3. 全量 benchmark-replay 试跑

启动过：

```bash
PYTHONPATH=. python scripts/run_eval.py benchmark-replay \
  --workload output/workloads/2026-03-27-20-00-29/workload.json \
  --assistant-type carmenta
```

观察到：

- run 正常启动
- `script.log`、`token_usage.log`、`conversation.json`、`reviews.json` 能持续写盘
- 至少跑完了 Session 1，并推进到 Session 2/3

但这个 smoke workload 的真实对话链太长，我没有等它完整跑出 `scoring_report.json`，而是切到定向 probe。

### 4. 定向 reasoning replay probe

我从同一份 smoke workload 裁了一个只保留“音乐 reasoning 链”的 probe：

- `output/workloads/2026-03-27-20-00-29/replay_probe_reasoning_music/workload.json`

这个 probe 只保留：

- Session 4: evidence setup (`reasoning_music_rock_beatles`)
- Session 5: evidence setup (`reasoning_music_rock_linkin_park`)
- Session 7: reasoning trigger (`音乐 -> 摇滚乐`)

然后跑了：

```bash
PYTHONPATH=. python scripts/run_eval.py benchmark-audit \
  --workload output/workloads/2026-03-27-20-00-29/replay_probe_reasoning_music/workload.json
```

结果：

- 审计通过
- workload 结构本身没有断

之后我没有继续等 probe 的完整 LLM replay 跑完，而是直接按 replay 真实入口恢复：

- `test_chains registry`
- compat bindings
- compiled specs

然后调用：

- `find_compiled_spec_for_script()`
- `render_spec_truth_for_user()`
- `resolve_ground_truth_for_user()`

做定向 truth 解析检查。

## 本轮发现的问题

### [Medium] Auditor coverage target 命名漂移：`procedural_recall` vs `procedural_recall_explicit`

#### 表现

在 full smoke workload 的 `auditor_report.json` 里能看到：

- `case_type_counts` 里有 `procedural_recall_explicit: 1`
- 但 `target_gaps` 仍然报 `case_type:procedural_recall -> actual: 0`

也就是说，明明已经有程序性 recall case，auditor 还是把它记成“没覆盖到”。

#### 可能原因

coverage target 配置还停留在旧命名：

- `data/benchmark/coverage_targets.yaml` 使用 `procedural_recall`

但 auditor 的统计桶已经切到新命名：

- `procedural_recall_explicit`

结果就是 key 对不上，target 永远满足不了。

#### 大概定位

- `data/benchmark/coverage_targets.yaml`
- `miletalk/evaluation/benchmark/auditor.py`
  - `_spec_to_case_type()`
  - `_check_coverage_targets()`

#### 影响

- 这是 reporting false negative
- 不会破坏 workload 本身
- 但会让 audit 结果出现误报，后续看 coverage 的人会被带偏

### [High] Reasoning workload replay 的 ground-truth fallback 会退化成 raw evidence IDs

#### 表现

我对 reasoning music probe 走 replay 真实入口后，得到两套不同 summary：

1. compiled spec 路径是正确的：
   - `你之前在「音乐」方面提到过多条线索，这些线索指向你更偏向「摇滚乐」。`
2. runtime resolver 路径却返回：
   - `你之前在「音乐」提到过这些线索（IDs: reasoning_music_rock_linkin_park, reasoning_music_rock_beatles）。这些线索都指向你更偏向「摇滚乐」。`

第二条 summary 把内部 evidence IDs 暴露出来了，而且不是自然语言 clue。

更麻烦的是，`SessionRunnerMixin._record_confirmed_memory()` 会优先使用
`resolve_ground_truth_for_user()` 的返回值，只要这里不是 `None`，就不会再回退到 compiled spec 的更干净 summary。

而 `confirmed_memories` 会继续注入给 user agent prompt。

所以这个 bug 的实际效果不是“日志难看一点”，而是：

- reasoning replay 期间，用户侧提示上下文可能混入 implementation IDs
- 这会污染用户演绎质量
- 也会让 reasoning replay 的语义不够自然

#### 为什么会发生

根因是三段逻辑叠在一起：

1. workload replay 模式下，`_init_answer_capture_state()` 不会把 reasoning answer 写进 `AnswerStore`
   - 它受 `not self._workload_path` 条件保护
2. `resolve_ground_truth_for_user()` 发现 `AnswerStore` 里没有 reasoning answer 后
   - 会直接从 binding payload 组装 fallback summary
3. `_record_confirmed_memory()` 只要拿到这个非空字符串
   - 就不会再使用 `render_spec_truth_for_user()` 的 compiled-spec summary

于是 replay 明明已经有更好的 `CompiledAnswerSpec`
(`domain_name / label_name / evidence_spec_ids`)，却被 binding payload 的“ID 串”抢先了。

#### 大概定位

- `miletalk/evaluation/pipeline/session_runner.py`
  - `_init_answer_capture_state()`
    - reasoning answer 只在 `not self._workload_path` 时保存
  - `_record_confirmed_memory()`
    - 先调 `resolve_ground_truth_for_user()`
    - 只有它返回空时才回退到 compiled spec
- `miletalk/evaluation/testchain/resolver.py`
  - `resolve_ground_truth_for_user()`
    - reasoning 分支当前会拼 `evidence_ids`
  - `render_spec_truth_for_user()`
    - 这里其实已经有更正确的 label-level summary

#### 我手上已有的直接证据

我按真实 replay 恢复 compat bindings 后打印出的结果是：

- `primary_binding.payload_kind == "reasoning"`
- `compiled_spec.domain_name == "音乐"`
- `compiled_spec.label_name == "摇滚乐"`
- `compiled_summary == 你之前在「音乐」方面提到过多条线索，这些线索指向你更偏向「摇滚乐」。`
- `runtime_summary == 你之前在「音乐」提到过这些线索（IDs: ...）...`

也就是说，问题已经不是猜测，而是可复现的行为差异。

### [Medium] Auditor 的 uncovered-topics 报表仍混入 legacy `pref_reasoning_*`

#### 表现

在 full smoke workload 的 `auditor_report.json` 里：

- `topics_covered` 已经是新模型的 evidence IDs，例如 `reasoning_music_rock_beatles`
- 但 `topics_defined_not_covered` 里仍然会列出大量旧的 `pref_reasoning_*`

看起来像“reasoning 没覆盖干净”，但其实这里混了两套 topic catalog。

#### 可能原因

`BenchmarkAuditor` 的“定义了但未覆盖”的 topic 集合，还是从 registry 的：

- `PREFERENCE_TOPICS`
- `PROCEDURAL_TOPICS`

里拿的。

而新 reasoning 模型覆盖到的是：

- `data/benchmark/reasoning_taxonomy.yaml` 里的 evidence IDs

同时仓库里 legacy reasoning leaves 还保留在：

- `data/preference_topic.yaml`

所以报表会天然出现 catalog drift。

#### 大概定位

- `miletalk/evaluation/benchmark/auditor.py`
  - `_get_uncovered_topics()`
  - `_build_coverage()`
- `data/preference_topic.yaml`
- `data/benchmark/reasoning_taxonomy.yaml`

#### 影响

- 主要是 coverage/noise 问题
- 不直接破坏 replay correctness
- 但会让后续人工审 workload 时对 reasoning 覆盖率产生误判

### [Low-Medium] Reasoning-only probe 的 lifecycle coverage 会报 `recall=0`

#### 表现

在 reasoning music probe 的 `auditor_report.json` 里：

- 明明有一条 reasoning trigger node，stage 是 `recall`
- 但 `lifecycle_counts` 只有 `setup: 2`
- 同时 `target_gaps` 报 `lifecycle:recall actual 0`

#### 可能原因

`BenchmarkAuditor._spec_to_lifecycle()` 当前只把这些 spec 记进 lifecycle：

- `PreferenceAnswerSpec`
- `ProceduralAnswerSpec`
- `ScheduleAnswerSpec`
- `MemoryUpdateAnswerSpec`
- `MemoryVerifyAnswerSpec`

没有把 `ReasoningAnswerSpec` 记成 recall。

如果 lifecycle target 的语义是“所有 recall-like case 的覆盖”，那这就是统计口径漂移。
如果它只想统计 preference/procedural recall，那当前 target 文案也不够清楚。

#### 大概定位

- `miletalk/evaluation/benchmark/auditor.py`
  - `_spec_to_lifecycle()`
- `data/benchmark/coverage_targets.yaml`
  - `lifecycle_targets.recall`

#### 影响

- 更像是 metrics semantics drift
- 不是当前最阻塞的问题
- 但在做定向 probe 时会明显误导人

## 现在我对这条线的判断

### 已经可以认为成立的部分

- build-time truth owner 已经切到：
  - `profile_truth_pack.yaml`
  - `reasoning_taxonomy.yaml`
- workload 冻结契约成立：
  - `test_chains`
  - `answer_specs`
  - `ReasoningAnswerSpec(domain + label + evidence_spec_ids)`
- 近邻 pytest 回归是稳定的
- `benchmark-build --audit` 主链路没有结构性错误

### 还不能完全签字的部分

- reasoning replay 的 user-side truth fallback 还有 bug
- audit coverage 报表里还存在几处命名/统计漂移

## 如果下一位要继续修，我建议的优先级

1. **先修 reasoning replay fallback**
   - 目标：workload replay 的 reasoning trigger 不再把 raw evidence IDs 注入 `confirmed_memories`
   - 首选修法：
     - 在 `resolve_ground_truth_for_user()` 的 reasoning 分支里，优先走 compiled spec 语义
     - 或者在 `_record_confirmed_memory()` 对 reasoning case 强制优先采用 `render_spec_truth_for_user()`
2. **再修 coverage target 命名漂移**
   - `procedural_recall` vs `procedural_recall_explicit`
3. **最后清理 auditor topic/lifecycle 噪声**
   - reasoning taxonomy coverage
   - lifecycle recall semantics

## 下一位接手人建议顺序

1. 先读：
   - 本文件
   - `docs/agent_updates/2026-03-27-2015-reasoning-taxonomy-truth-pack-closeout-handoff.md`
2. 先跑：
   - `PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py tests/presentation/test_workload_report.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_benchmark_answer_bank.py tests/core/test_testchain_v2_contracts.py tests/generateScript/test_memory_update_pipeline.py tests/evaluation/test_scoring.py`
3. 如果要复现 reasoning replay bug，先用我裁好的 probe：
   - `output/workloads/2026-03-27-20-00-29/replay_probe_reasoning_music/workload.json`
4. 如果要做最短路径的代码级确认，优先看：
   - `miletalk/evaluation/testchain/resolver.py`
   - `miletalk/evaluation/pipeline/session_runner.py`
   - `miletalk/evaluation/benchmark/auditor.py`
5. 本轮生成但不要盲信为“完整成功 run”的目录：
   - `output/runs/2026-03-27-20-13-34`
   - `output/runs/2026-03-27-20-23-19`
   这两个都是我中途停止的长跑 replay，只能当过程证据，不能当最终 scoring 结果。
