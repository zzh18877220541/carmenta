# TestChain V2 Spec Consistency Handoff

## 承接关系

本文直接承接前辈留下的 handoff：

- [TestChain V2 Handoff Summary](./2026-03-24-1713-testchain-v2-handoff-summary.md)

前辈 handoff 里明确点了 3 条主问题，这一轮就是围着它们收尾：

1. benchmark 静态数据错配
2. `answer_specs` 的 `base_spec_id` / 唯一性问题
3. `TestChain.nodes[].answer_spec_id` 大量为 `null`

如果你是下一位接手人，建议先把前辈 handoff 再读一遍，再读本文；前者负责解释“为什么会走到这里”，本文只负责解释“我实际改了什么、还差什么”。

## 本轮目标

目标不是继续扩 TestChain V2，而是把前辈 handoff 里列出来的 benchmark/spec 一致性问题尽量收敛到可验状态：

- 修静态 benchmark answer bank 与 topic/profile 约束错配
- 修 `answer_compiler` 的 spec id / base link / reasoning case 编译
- 修 `node.answer_spec_id` 回填链路
- 用 `pytest` + `benchmark-build --audit` 验证修复是否真的落到 frozen workload

## 本轮实际改动

### 1. 静态 benchmark 数据

改动文件：

- `data/benchmark/preference_answers.yaml`
- `data/benchmark/procedural_answers.yaml`
- `data/benchmark/profiles.yaml`
- `miletalk/evaluation/benchmark/profiles.py`

已做的事：

- 把旧 topic key `pref_setup_route_avoid` 改成当前真实 topic `pref_setup_route_preference`
- 把旧 topic key `pref_setup_gas_brand` 改成当前真实 topic `pref_setup_gas`
- 按当前 `car_type` 语义重排 `pref_setup_gas` / `pref_setup_charge_limit`
- 清掉 `proc_setup_school_pickup` 里落在非 parent profile 上的错误条目，只保留 parent profile
- 修正 `profiles.yaml` 里一条 `比亚迪海豹` profile 的 tag，把它从 `fuel` 改成 `electric`
- 在 `profiles.py` 里补了 `比亚迪海豹` / `Seal` 的 electric 关键词，避免 tag 推断继续漂

### 2. `answer_compiler` 收口

改动文件：

- `miletalk/evaluation/testchain/answer_compiler.py`

已做的事：

- 新增 canonical chain test id / linked update test id 计算，修掉 `memory_update.base_spec_id` 错链到 `...:update:...:setup` 的问题
- 把 reasoning supporting setup spec 的 id 改成稳定带 `topic_id` 的形式，避免重复
- 让 `procedural implicit recall` 也能编译出 `ProceduralAnswerSpec`
- 让 reasoning / avoidance 编译读取“当前 binding 的 `case_payload`”，不再只依赖当前 script 的首个 primary binding

这块是本轮最关键的代码收口，因为前两轮 smoke 里剩下的 hard failures 基本都集中在这里。

### 3. 回填链路

改动文件：

- `miletalk/evaluation/workload_builder.py`
- `miletalk/evaluation/testcase_allocator.py`

已做的事：

- `workload_builder` 不再拿 allocator 原始 binding list 回填，而是改为从 resolver registry 里取回“compiler 实际写过 `answer_spec_id` 的 binding copy”再做 sync
- `testcase_allocator.sync_answer_spec_ids_for_session()` 新增一个保守 fallback：
  - 先走原来的 `session_id + topic_id + stage` 精确匹配
  - 若失败，且同一链在该 `session_id + stage` 下只有唯一节点，则退化回填到那个唯一节点

这个 fallback 主要是为 reasoning primary 节点兜底，因为那条链的 node `topic_id` 是 `reasoning_topic:*`，而 supporting setup 节点是具体子偏好 topic。

### 4. Auditor 收紧

改动文件：

- `miletalk/evaluation/benchmark/auditor.py`

新增 hard validation：

- `duplicate_answer_spec_id`
- `node_missing_answer_spec_id`
- `node_answer_spec_not_found`

这一步很重要，因为如果 auditor 不先把坏 spec / 坏 node 报出来，后面 benchmark workload 很容易“看起来能跑，实际上 truth 已经断了”。

### 5. 测试补强

改动文件：

- `tests/evaluation/test_compiled_workload.py`
- `tests/evaluation/test_benchmark_answer_bank.py`
- `tests/evaluation/test_benchmark_auditor.py`
- `tests/evaluation/test_testcase_allocator.py`（本轮未新增用例，但回归过）

新增或补强的断言重点：

- `base_spec_id` 必须回指原链 setup spec
- reasoning supporting setup spec 必须唯一
- `procedural implicit recall` 必须能产出 spec
- reasoning spec 必须读取当前 reasoning binding 的 payload，而不是误读 session 里别的 primary binding
- answer bank topic/profile/requires 关系必须和当前 registry / profile tags 对齐
- auditor 必须能直接报重复 spec id、坏 node 引用、空 node spec

## 验证结果

### 代码级验证

已通过：

- `PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py` -> `23 passed`
- `PYTHONPATH=. pytest -q tests/evaluation/test_benchmark_answer_bank.py` -> `32 passed`
- `PYTHONPATH=. pytest -q tests/evaluation/test_benchmark_auditor.py` -> `16 passed`
- `PYTHONPATH=. pytest -q tests/evaluation/test_workload_bundle.py` -> `12 passed`
- `PYTHONPATH=. pytest -q tests/evaluation/test_scoring.py` -> `35 passed`
- `PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py` -> `10 passed, 1 warning`

补充：

- `ReadLints` 检查过本轮改动文件，无新增 lints
- `tests/evaluation/test_testcase_allocator.py` 的 warning 还是那个已知的 `TestAssignment` dataclass 被 pytest 误扫，不是本轮新增问题

### Smoke 验证轨迹

#### 第一轮 smoke

命令：

```bash
PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit
```

产物：

- `output/workloads/2026-03-24-17-38-58/`

结果：

- 审计失败
- `12` 个 validation errors
- 主要错误：
  - reasoning setup spec 重复
  - `implicit_recall` 没有 compiled spec
  - reasoning recall node 没有 `answer_spec_id`

#### 第二轮 smoke

命令同上。

产物：

- `output/workloads/2026-03-24-17-54-11/`
- 审计结果：`output/workloads/2026-03-24-17-54-11/auditor_report.json`

结果：

- 审计仍失败，但只剩 `2` 个 validation errors
- 这 `2` 个错误都指向 reasoning recall node 缺 `answer_spec_id`
- 同时可以确认这些问题已经被收敛到最后一小步：
  - 静态数据错配已经不再是 hard failure
  - `base_spec_id` 错链已经不再出现
  - reasoning supporting setup spec 重复已经消失
  - `implicit_recall` spec 缺失已经消失

#### 第三轮 smoke

我在补完“reasoning 必须读取当前 binding payload”之后，尝试再次运行同一条 `benchmark-build --audit`，但 shell 返回：

```text
Command failed to spawn: Aborted
```

所以：

- 最后一补是否彻底消掉那 `2` 个 reasoning node error，**我没有拿到 workload-level 最终实证**
- 但对应单测已经补上并通过

## 当前真实状态

### 我认为已经基本解决的点

和前辈 handoff 对照：

1. `benchmark 静态数据错配`
   - 已做大部分实修
   - 至少前辈 handoff 里点名的 `route/gas/school_pickup` 三类错配已经改过

2. `memory_update.base_spec_id` 错链
   - 已修

3. `reasoning setup spec` 重复
   - 已修

4. `implicit_recall` 无 spec
   - 已修

5. `node.answer_spec_id` 大量为 `null`
   - 已从“很多”收敛到第二轮 smoke 的 `2` 条 reasoning recall 节点

### 最后一个未完成确认点

最后一个未完成确认点是：

- reasoning recall 节点的 `answer_spec_id` 回填

我最后补的代码在：

- `miletalk/evaluation/testchain/answer_compiler.py`

核心修正是：

- reasoning spec 现在优先读“当前 binding 的 `case_payload`”
- 不再只依赖 session 里第一个 primary binding

从第二轮 smoke 的现象看，这正是最后 `2` 个 error 的最可能根因。

但我没有跑出第三轮成功 smoke，因此这里必须留给下一个 agent 做最后确认。

## 仍需注意的非 blocker 问题

### 1. coverage gap 还在

第二轮 smoke 的 `auditor_report.json` 里还有：

```json
"target_gaps": {
  "case_type:procedural_recall": {
    "required": 1,
    "actual": 0
  }
}
```

这不是 hard validation error，但它说明还有一个 coverage bucket 命名/归类问题没收口：

- 当前 `case_type_counts` 里有 `procedural_recall_explicit`
- 但 `coverage_targets.yaml` / auditor bucket 还在看 `procedural_recall`

这件事本轮没处理。

### 2. `sync_answer_spec_ids_for_session()` 的 fallback 是战术性修复

我加的 fallback 规则是：

- 若同链同 session 同 stage 下只有唯一节点，就允许不靠 `topic_id` 直接回填

这对 reasoning primary 节点是有效的，但它仍然是一个“战术兜底”，不是最漂亮的长期结构。

如果后面出现“同一链同 session 同 stage 多节点”的新 case，这条 fallback 就不能再偷懒了。

## review-diff 结论

我对本轮自己涉及的 diff 做了收尾检查，结论如下：

- 没有发现新的高严重度结构性问题
- 本轮风险主要集中在“最后一次 benchmark smoke 没跑完”，不是代码层面明显走歪
- 目前最需要补的不是继续改实现，而是把第三轮 smoke 补跑出来

保留的风险：

- **medium**：`miletalk/evaluation/testcase_allocator.py` 里的回填 fallback 目前是战术性修复，长期更理想的做法是让 reasoning primary node 拥有更稳定的 canonical 匹配键
- **medium**：最后一补只经过单测，没有经过完整 `benchmark-build --audit` 最终确认
- **low**：coverage target 对 `procedural_recall` 的 bucket 口径还没统一

## 下一位接手人建议顺序

### 第一步：先确认最后一补是否真的把 reasoning 收干净

直接重跑：

```bash
PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit
```

重点看最新输出目录下的：

- `auditor_report.json`
- `workload.json`

如果你想快速判断结果，只要先看：

- `validation_errors` 是否已经从 `2` 变成 `0`

### 第二步：如果还剩 reasoning 错误，就只盯这两个点

1. `miletalk/evaluation/testchain/answer_compiler.py`
   - reasoning spec 是否真的为每个 reasoning trigger binding 生成了 `kind="reasoning"` 的 spec

2. `miletalk/evaluation/testcase_allocator.py`
   - `sync_answer_spec_ids_for_session()` 是否拿到了带 `answer_spec_id` 的 reasoning binding
   - 如果拿到了，fallback 是否命中了 reasoning recall node

### 第三步：若第三轮 smoke 通过，再处理 coverage bucket

建议再决定下列哪种方案更合理：

1. auditor 侧把 `procedural_recall_explicit` / `procedural_recall_implicit` 归一到 `procedural_recall`
2. 或者 `coverage_targets.yaml` 改成显式针对 explicit / implicit 两个 bucket

这件事不影响当前 hard validation，但会影响 benchmark coverage 指标读数。

## 这次 handoff 覆盖的文件

我本轮实际触达并应由下一位重点关注的文件：

- `data/benchmark/preference_answers.yaml`
- `data/benchmark/procedural_answers.yaml`
- `data/benchmark/profiles.yaml`
- `miletalk/evaluation/benchmark/profiles.py`
- `miletalk/evaluation/benchmark/auditor.py`
- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/testcase_allocator.py`
- `miletalk/evaluation/workload_builder.py`
- `tests/evaluation/test_compiled_workload.py`
- `tests/evaluation/test_benchmark_answer_bank.py`
- `tests/evaluation/test_benchmark_auditor.py`

## 工作区提醒

当前仓库里还有不少与本任务无关的脏改动，我没有碰，也没有回滚。

至少包括：

- `.cursor/skills/review-test-data/`
- `miletalk/presentation/`
- `scripts/run_eval.py`
- `requirements.txt`
- 以及其他 agent_updates / skill 相关文件

下一个 agent 继续接手时，不要把这些无关变更误当成这次 spec consistency 修复的一部分。
