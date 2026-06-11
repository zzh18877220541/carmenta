# CLI Chain Display Bug Localization

## 承接关系

本文承接：

- [Replay Gap And Phase4 Handoff](./2026-03-25-0917-replay-gap-and-phase4-handoff.md)
- [Branch Integration And Landing](./2026-03-24-2113-branch-integration-and-landing.md)
- [CLI Rich Phase 2 — workload_builder.py build-time 输出](./2026-03-24-1930-cli-rich-phase2-build-output.md)

前一份 handoff 解决的是“TestChain V2 / replay gap / phase4 债”的整体状态盘点。

本文只新增一件事：

- 精确定位当前 CLI 前端链路展示里的 2 类问题：
  - 为什么 `Stage 2` 里还会出现 `Session-native Chains`
  - 为什么链路视图里大量预存答案显示成“无候选值 / 无候选步骤”

## 任务摘要

- 请求：不要修复，只要精确定位 bug，并把定位结果写进 handoff。
- 观测症状来自用户当前终端中的一次真实 `benchmark-build --profile test` 输出：
  - `Stage 2` 出现 `Session-native Chains`
  - reasoning 链出现 `Trigger ?`
  - `Test Chain 链路视图` 中大量出现：
    - `(无候选值)`
    - `(无候选步骤)`

## 变更文件

- `docs/agent_updates/2026-03-25-0926-cli-chain-display-bug-localization.md`

## 观测到的现象

### 1. Stage 2 仍显示 `Session-native Chains`

用户当前终端输出里，`Stage 2: TestCase Allocator` 明确显示：

- `3 Session-native Chains`
- 其中 reasoning 条目还出现 `Trigger ?`

这与当前 `TestChain V2` 的心智模型冲突：

- 现在已经没有独立于 `test_chains` 的“session-native test”
- 即便是 `schedule_recall` / `navigation_recall` / `avoidance` / `reasoning`
- 也都是 `TestChain` 节点，不应再用旧术语单独包装成另一类 test

### 2. 链路视图里大量显示“无候选值 / 无候选步骤”

用户当前终端的链路视图中，典型异常包括：

- `procedural_recall_implicit` 面板显示：
  - `[程序性] [recall] proc_recall_school_pickup_implicit (无候选步骤)`
- 多个 reasoning 面板显示：
  - `[偏好] [setup] pref_reasoning_* (无候选值)`
- 同时 reasoning 面板里还有“只有 setup、没有 recall”的链

这说明问题不是单一的展示 bug，而是至少有：

- 展示层选错 spec
- 数据层本来就生成了空 spec
- reasoning 分配本身还可能留下半条链

## 精确定位

### Bug 1. `Session-native Chains` 是过期展示口径，不是当前数据模型

定位：

- `miletalk/evaluation/workload_builder.py`
- `_print_allocator_results()`
- 当前行段约 `463-532`

关键逻辑：

- `test_chains` 已经是最终输入
- 但这里仍人工切出一组：
  - `schedule_recall`
  - `navigation_recall`
  - `avoidance`
  - `reasoning`
- 然后把它们命名成 `Session-native Chains`

也就是说：

- 这张表不是在展示另一种数据结构
- 而是在**把 `test_chains` 中的一部分 case_type 用旧时代术语重新命名**

直接证据：

- `non_chain = [chain for chain in test_chains if chain.case_type.value in (...)]`
- `title=f"{len(non_chain)} Session-native Chains"`

结论：

- 这是**展示逻辑过期**
- 不是 allocator 真的还产出了独立于 `test_chains` 的旧模型

### Bug 2. reasoning allocator 可能留下“只有 setup、没有 recall”的半条链

定位：

- `miletalk/evaluation/testcase_allocator.py`
- `_allocate_reasoning()`
- 当前行段约 `700-770`

根因：

1. reasoning case 先注册 test case
2. 再给多个子偏好分配 setup
3. 然后才尝试寻找 `recall_sid`
4. 如果 `recall_candidates` 为空，就直接 `continue`

问题在于：

- 这个 `continue` 之前，setup assignments 已经写入了 `_slots`
- 后面 `_rebuild_test_chains()` 会从 assignments 重新物化 `TestChain`
- 因此最终 bundle 里会出现：
  - 有若干 `setup` 节点
  - 但没有 `recall` 节点

定位补充：

- `_rebuild_test_chains()`：`miletalk/evaluation/testcase_allocator.py` 当前行段约 `999-1029`

这正好解释了两个症状：

1. `Stage 2` 表格中 reasoning 显示 `Trigger ?`
   - 因为 `_print_allocator_results()` 在 `workload_builder.py` 里是靠 `recall / implicit_recall / verify` 节点找 trigger session
   - 如果链里没有这些节点，就只能显示 `?`

2. 链路视图里 reasoning 面板只显示 setup 节点

影响判断：

- 这不是纯展示 bug
- 这是 allocator 层会产出**结构不完整的 reasoning chain**

### Bug 3. 链路视图按 `test_id` 取第一条 spec，导致 reasoning / procedural 经常展示错 spec

定位：

- `miletalk/presentation/workload_report.py`
- 当前行段约 `1041-1091`

根因：

1. 先构造：
   - `spec_by_test_id: Dict[str, dict]`
2. 对同一个 `test_id`，只保留遇到的第一条 spec
3. 链路视图渲染时：
   - `spec = spec_by_test_id.get(test_id)`
   - 然后直接 `_render_spec_preview_cli(spec)`

这在 `test_id -> 多个 spec` 的链上会天然失真。

受影响最明显的两类：

1. reasoning chain
   - 同一条 reasoning 链通常既有：
     - 多个子偏好 setup `PreferenceAnswerSpec`
     - 也有一个链级 `ReasoningAnswerSpec`
   - 现在链路视图常常拿到的是第一个 setup preference spec
   - 所以面板显示成：
     - `[偏好] [setup] pref_reasoning_* ...`
   - 而不是本该更符合链含义的：
     - `超类别: 「...」(N 个子偏好)`

2. procedural chain
   - 同一条 procedural 大链下会有：
     - setup spec
     - explicit recall spec
     - implicit recall spec
     - update spec
   - 按 `test_id` 取第一条，会让 preview 对哪条节点说话完全依赖 `answer_specs` 顺序

结论：

- 这是**链路视图代表 spec 选择逻辑错误**
- 不是 answer spec 本身唯一性问题

### Bug 4. procedural recall spec 会按 recall topic id 查 answer bank，导致 recall/implicit spec 天然容易为空

定位：

- `miletalk/evaluation/testchain/answer_compiler.py`
- `_compile_procedural()`
- 当前行段约 `600-649`

根因：

1. procedural spec 编译时，直接拿当前 `topic_id` 查：
   - benchmark answer bank
   - fallback `topic.benchmark_steps`

2. 但 procedural 的 benchmark answer bank 是按 **setup topic id** 建的，例如：
   - `proc_setup_school_pickup`
   - 位置：`data/benchmark/procedural_answers.yaml`

3. procedural recall / implicit recall 节点使用的是 **recall topic id**，例如：
   - `proc_recall_school_pickup_explicit`
   - `proc_recall_school_pickup_implicit`
   - 位置：`data/procedural_topic.yaml`

4. 因此：
   - setup spec 可以命中 answer bank
   - recall / implicit recall spec 查不到 answer bank

5. fallback 也不可靠：
   - `ProceduralTopic` 运行时模型并不携带 `benchmark_steps`
   - `miletalk/core/models.py` 里的 `ProceduralTopic` 只有：
     - `linked_scenario_ids`
     - `is_updatable`
     - `update_mode`
   - benchmark 编译字段在 registry 拆分时已经被剥离到 compilation spec，不在 runtime topic 模型上

最终结果：

- recall / implicit recall 的 `ProceduralAnswerSpec.canonical_steps` 很容易变成空列表
- CLI preview 就会显示：
  - `(无候选步骤)`

这条 bug 的影响不止展示：

- `miletalk/evaluation/testchain/resolver.py`
- `render_spec_truth_for_user()`
- 当前行段约 `566-570`

这里只有 `canonical_steps` 非空时，才会给 procedural truth 渲染文字。

因此：

- procedural recall spec 为空，不只是 CLI 预览丑
- 它还可能影响 replay / user truth 渲染路径

### Bug 5. 很多 reasoning setup spec 为空，是真实静态数据覆盖缺口，不只是 preview 选错了

定位：

- `data/preference_topic.yaml`
- `data/benchmark/preference_answers.yaml`
- `miletalk/evaluation/testchain/answer_compiler.py`
- `_compile_preference()`

根因分两步：

1. reasoning 子偏好 topic 在 catalog 中是存在的，例如：
   - `pref_reasoning_classical_beethoven`
   - `pref_reasoning_classical_chopin`
   - `pref_reasoning_outdoor_hiking`
   - `pref_reasoning_outdoor_camping`
   - `pref_reasoning_outdoor_cycling`

2. 但 benchmark answer bank 中并没有对应条目
   - 当前我确认存在的只有部分动漫组，例如：
     - `pref_reasoning_anime_sao`
     - `pref_reasoning_anime_jojo`
     - `pref_reasoning_anime_spy_family`
   - classical / outdoor 这些组没有命中

3. `_compile_preference()` 的 fallback 是：
   - answer bank miss 后，退到 `topic.candidate_values`

4. 但 `PreferenceTopic` 运行时模型也不携带 `candidate_values`
   - `miletalk/core/models.py` 中 `PreferenceTopic` 当前字段只有：
     - `expected_action`
     - `reasoning_group`
     - `reasoning_super_category`
     - `requires`
     - `is_updatable`
     - `update_mode`

因此：

- 这些 reasoning setup preference specs 会真实生成：
  - `canonical_value=None`
- 不是单纯因为链路视图选错了 spec 才“看起来空”

这解释了为什么 reasoning 面板里会看到：

- `[偏好][setup] pref_reasoning_* (无候选值)`

需要区分：

- **Bug 3** 会让 reasoning 面板“展示错 spec”
- **Bug 5** 说明被展示出来的 setup spec 很多本身也确实是空的

## 当前影响判断

### 纯展示层问题

1. `Session-native Chains` 这张表的命名与分组逻辑过期
2. 链路视图按 `test_id` 取第一条 spec，导致 preview 经常说错对象

### 数据/编译层问题

1. reasoning allocator 会产出不完整链
2. procedural recall spec 可能真实为空
3. reasoning setup spec 的静态答案覆盖不完整

### 风险等级建议

- **medium**：reasoning 半条链
- **medium**：procedural recall spec 为空（可能影响 replay truth）
- **low**：`Session-native Chains` 旧口径展示
- **low**：链路视图 preview 选错 spec
- **low**：reasoning answer bank 覆盖缺口（若只看 CLI 体验）

如果后续证实 reasoning / procedural 空 spec 已影响 reviewer / replay truth，这两项风险应上调。

## 当前测试覆盖缺口

### 1. allocator 缺少 reasoning 完整链断言

当前 `tests/evaluation/test_testcase_allocator.py` 有：

- schedule recall
- preference recall
- procedural implicit / post-update recall

但没有一个测试明确断言：

- reasoning chain 必须同时有 setup 和 recall
- 不能留下只有 setup 的半条链

### 2. presentation 缺少多 spec 链路 preview 回归

当前 `tests/presentation/test_workload_report.py` 只覆盖：

- 统计项是否出现
- template day 统计是否出现

没有覆盖：

- `Session-native Chains` 旧口径
- multi-spec same `test_id` 时 preview 该选哪条
- reasoning chain 应显示 reasoning summary 还是 setup preference

### 3. compiled workload 缺少“implicit procedural spec 非空步骤”断言

当前相关测试会断言：

- implicit recall 也会产出 `ProceduralAnswerSpec`

但没有断言：

- `canonical_steps` 必须非空

因此当前 procedural recall 空 spec 可以轻易漏过去。

## 我本次做过的验证

### 读过的关键代码

- `miletalk/evaluation/workload_builder.py`
- `miletalk/evaluation/testcase_allocator.py`
- `miletalk/presentation/workload_report.py`
- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/testchain/resolver.py`
- `miletalk/core/models.py`
- `miletalk/registry.py`

### 读过的关键数据

- `data/procedural_topic.yaml`
- `data/benchmark/procedural_answers.yaml`
- `data/preference_topic.yaml`
- `data/benchmark/preference_answers.yaml`

### 读过的相关测试

- `tests/evaluation/test_testcase_allocator.py`
- `tests/presentation/test_workload_report.py`
- `tests/evaluation/test_compiled_workload.py`

### 当前结论

- 本次问题不是一个单点 bug
- 至少包含：
  - 2 个 presentation bug
  - 2 个 data/compiler bug
  - 1 个 reasoning answer bank 覆盖缺口

## review-diff 结论

- 本次任务只新增定位 handoff，没有改生产代码。
- 当前最值得优先修的不是“把 CLI 文案改一下”，而是先决定：
  - reasoning 链是否允许半条链存在
  - procedural recall spec 是否应该回指 setup topic 的 canonical steps
- 如果不先收这两个点，CLI 只修展示也会继续把坏数据渲染出来。

## 下一位接手人建议顺序

1. 先读：
   - 本文
   - `docs/agent_updates/2026-03-25-0917-replay-gap-and-phase4-handoff.md`
   - `docs/agent_updates/2026-03-24-1930-cli-rich-phase2-build-output.md`
   - `docs/agent_updates/2026-03-24-2113-branch-integration-and-landing.md`

2. 如果你要先复现当前症状，优先跑用户当前这条命令：

```bash
PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile test
```

重点看：

- `Stage 2` 是否仍出现 `Session-native Chains`
- reasoning 条目是否仍有 `Trigger ?`
- `Test Chain 链路视图` 中是否仍有：
  - setup-only reasoning chain
  - procedural recall `(无候选步骤)`
  - reasoning setup `(无候选值)`

3. 如果你要先修“数据正确性”，优先看：

- `miletalk/evaluation/testcase_allocator.py`
- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/testchain/resolver.py`

4. 如果你要先修“CLI 展示正确性”，优先看：

- `miletalk/evaluation/workload_builder.py`
- `miletalk/presentation/workload_report.py`

5. 不要把所有“无候选值”都当成一种问题：

- 有的是 preview 选错 spec
- 有的是静态 answer bank 缺条目
- 有的是 recall spec 编译逻辑本来就会空

6. 当前最不该盲信的两个表象：

- `Session-native Chains`
  - 这是旧口径展示，不是当前真实数据模型
- reasoning panel 里展示的 `[偏好][setup] ...`
  - 这不等于链级 reasoning spec 缺失，很多时候只是 preview 选错了 spec
