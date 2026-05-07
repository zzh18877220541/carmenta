# Reasoning Truth And Phase4 Handoff

## 承接关系

本文直接承接：

- [CLI Chain Display Bug Localization](./2026-03-25-0926-cli-chain-display-bug-localization.md)
- [Replay Gap And Phase4 Handoff](./2026-03-25-0917-replay-gap-and-phase4-handoff.md)

这份记录新增的内容不是再次复述定位结论，而是补上三件事：

- 在 `0926` 的纯定位基础上，实际落了一轮代码修复与验证
- 把“答案应该放在哪一层、reasoning 是否应拥有独立答案源”的讨论沉淀为接手结论
- 明确当前仍未完成的两条主线：
  - Phase4 / replay gap
  - benchmark 答案层重构

## 任务摘要

- 初始请求：接手 `2026-03-25-0926-cli-chain-display-bug-localization.md` 继续工作。
- 中途实际做过的事：
  - 修 allocator / answer compiler / CLI preview 的一轮代码
  - 跑最近测试
  - 两次 `benchmark-build --benchmark-profile p008 --profile smoke`
- 后续用户要求：
  - 不继续实现答案重构
  - 把“这次做了什么、讨论了什么、核心争议是什么、还有什么没做”写成 handoff 给下一位

## 变更文件

本次我实际改动过这些代码文件：

- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/testcase_allocator.py`
- `miletalk/presentation/workload_report.py`
- `miletalk/evaluation/workload_builder.py`
- `tests/evaluation/test_compiled_workload.py`
- `tests/evaluation/test_testcase_allocator.py`
- `tests/presentation/test_workload_report.py`

本次新增的 handoff：

- `docs/agent_updates/2026-03-25-1010-reasoning-truth-and-phase4-handoff.md`

当前工作区里另外还有我没有处理、也不应被顺手带走的本地改动：

- `miletalk/configs/pipeline.py`
  - 用户自己的 profile 缩档实验
- `.cursor/skills/review_agent_output/SKILL.md`
  - 任务中途出现的非我改动
- `docs/agent_updates/2026-03-25-0917-replay-gap-and-phase4-handoff.md`
- `docs/agent_updates/2026-03-25-0926-cli-chain-display-bug-localization.md`

## 我实际做了什么

### 1. 接手与定位核对

我先按仓库门禁和 handoff 链核对了这些材料：

- `AGENTS.md`
- `docs/README.md`
- `docs/AGENT_WORKFLOW.md`
- `docs/ARCHITECTURE.md`
- `docs/TESTING_GUIDE.md`
- `TODO/TODO.md`
- `2026-03-25-0917-*.md`
- `2026-03-25-0926-*.md`

并确认了本次问题主要分布在：

- allocator：`miletalk/evaluation/testcase_allocator.py`
- compiled truth：`miletalk/evaluation/testchain/answer_compiler.py`
- CLI / report 展示：`miletalk/evaluation/workload_builder.py`、`miletalk/presentation/workload_report.py`

### 2. 落下的代码修复

#### 2.1 `answer_compiler.py`

本次修了“recall/update 话题 ID 没归一到 setup topic”这一层：

- `preference` 的 recall / update / verify 不再只拿 recall/update topic id 查 bank
- `procedural` 的 recall / implicit recall / update / verify 也会先回指 setup topic
- 这一步已经让编译出来的 `answer_specs[*].topic_id` 更接近真正的 base truth topic

这轮修复的直接作用是：

- CLI preview 不再因为 `pref_recall_*` / `proc_recall_*` 自身查不到 bank 而天然失真
- `workload.json` 里的 recall/update spec 现在更稳定地指向 setup topic 作为 truth owner

#### 2.2 `testcase_allocator.py`

本次修了 reasoning allocator 会留下“只有 setup、没有 recall”的半条链：

- 旧逻辑在确认 recall 候选前就把 setup assignments 写进 slot
- 新逻辑改成只有在能拿到 trigger session 时，才真正注册 reasoning case 并提交 setup assignments

这一步的直接作用是：

- reasoning 不再因为“没找到未来 trigger session”而留下半条链
- `Stage 2` 里不再出现这类 reasoning `Trigger ?` 的结构性坏链

#### 2.3 `workload_report.py`

本次修了链路视图的代表 spec 选择逻辑：

- 不再按 `test_id` 取第一条 spec
- 改成优先按当前 chain 节点上的 `answer_spec_id` 选 spec
- reasoning 链优先展示链级 reasoning spec
- 普通 recall/update 链优先展示 trigger/update/verify 对应 spec，而不是 setup 的第一条

这一步的直接作用是：

- reasoning 面板开始显示 `超类别: 「...」(...)`
- 多 spec 同 `test_id` 的链，不再天然偏向第一条 setup spec

#### 2.4 `workload_builder.py`

本次只做了一个展示口径收敛：

- `Session-native Chains` -> `Additional Test Chains`

这表示：

- 当前不再用旧时代术语把 `schedule_recall` / `navigation_recall` / `avoidance` / `reasoning` 重新包装成另一种模型
- 但这只是展示命名修正，不是数据模型变更

### 3. 补的测试

本次额外加了这些回归覆盖：

- `tests/evaluation/test_compiled_workload.py`
  - preference recall / update 会回指 setup topic
  - procedural recall / update 会回指 setup topic
- `tests/evaluation/test_testcase_allocator.py`
  - reasoning 在没有未来 trigger session 时不能留下半条链
- `tests/presentation/test_workload_report.py`
  - reasoning 链预览应优先选 reasoning spec
  - recall 链预览应优先选 trigger spec，而不是第一条 setup spec

## 我们讨论了什么

本轮讨论的重心从“某个 bug 怎么修”逐渐转成了“benchmark 答案到底该放在哪一层”。

核心讨论点有两个：

### 1. per-profile 完整答案是否应该存在

用户指出当前 `(topic_id, profile_id) -> answer` 的稀疏 answer bank 很别扭，我同意这个直觉。

我给出的判断是：

- `preference` / `procedural` 这类长期 persona truth，适合拥有 per-profile 的完整 truth
- 但这份完整 truth 不应该直接塞回 `profiles.yaml`
- 更合理的是把它设计成与 `profiles.yaml` 分层的 truth pack

### 2. reasoning 是否应该有独立答案源

这部分是本次讨论最核心、也是后续重构最重要的结论。

我的建议是：

- `reasoning` 不应该有一份独立 authored answer
- 它应该是 derived truth，不是 base truth
- 真正唯一的内容源应该是 child preference truths

换句话说：

- `preference` 子偏好回答内容才是事实
- `reasoning` 只保存关系和标签：
  - `selected_topic_ids`
  - `expected_super_category`
  - `sub_spec_ids`
- script 只承载“这里发生一次 setup / reasoning trigger”的舞台语义
- 不应再让 script 同时承担具体子偏好文本的真值责任

## 讨论的核心结论

### 结论 1. `schedule_overrides` 不应并入 per-profile 完整 truth pack

这条是我一开始想得过宽，后续与用户讨论后收窄的结果。

原因：

- schedule 更像 workload 级事件真值
- 它不是 persona 的长期常驻 memory truth
- 因此不应该和 `preference` / `procedural` 混在同一层的“人设真值包”里

### 结论 2. navigation 也不应并入 per-profile 完整 truth pack

原因：

- navigation truth 本身就是 workload / event 级冻结产物
- 它已有 `navigation_facts` / `NavigationAnswerSpec`
- 它不是 persona 常量，而是一次 benchmark workload 的历史事实

### 结论 3. `preference` / `procedural` 才是应进入 per-profile truth pack 的 base truths

这两类是 persona 级、可长期复用的 truth：

- 偏好值
- 程序性步骤
- 更新替换值

它们最适合被整理成完整 per-profile truth，而不是长期散落在稀疏 answer bank 里

### 结论 4. reasoning 应改造成 derived truth，不应保有独立内容源

这是本次最重要的结论。

推荐的目标状态是：

- child `PreferenceAnswerSpec` 是唯一内容源
- `ReasoningAnswerSpec` 只保存：
  - `selected_topic_ids`
  - `expected_super_category`
  - `sub_spec_ids`
- reviewer / replay prompt / presentation 全都通过 child specs 反推 reasoning truth
- script 不再直接写出具体子偏好 canonical 文本

## 当前已经收敛的部分

下面这些在本次代码和验证里已经能看到明显改善：

### 1. 旧标题 `Session-native Chains` 已消失

在我最后一次 `smoke` 中，`Stage 2` 已变成：

- `Additional Test Chains`

### 2. reasoning 不再表现为 setup-only 坏链

我最后一次 `smoke` 里 reasoning 表现为：

- 有 setup 节点
- 有 reasoning recall 节点
- 没再看到 `Trigger ?`

这对应 allocator 的事务式提交修复已经生效。

### 3. reasoning 预览已不再错拿 setup spec

最后一次 `smoke` 中，reasoning 面板已经显示：

- `超类别: 「日漫」(3 个子偏好)`
- `超类别: 「古典音乐」(2 个子偏好)`

这说明：

- preview 选 spec 的逻辑已明显改善
- reasoning chain 已优先使用链级 reasoning spec，而不是第一条 setup preference spec

### 4. recall / update spec 的 `topic_id` 已回指到 setup topic

我核过 `output/workloads/2026-03-25-09-46-01/workload.json`：

- `pref-chain-...:preference:recall` 的 `topic_id` 已是 `pref_setup_breakfast`
- `proc-chain-...:procedural:recall` 的 `topic_id` 已是 `proc_setup_road_trip`
- `...:update:preference:update` 的 `topic_id` 也已是 setup topic

这表示“truth owner”这一步至少已经开始统一。

## 现在还没做的事

### A. 空 spec 问题没有被彻底解决

这点非常重要。

本次修的是：

- 取对 spec
- 取对 topic_id

但并没有完成：

- base truth 完整覆盖
- compiler fallback 重构

当前仍能在最终 `smoke` 中看到：

- `pref_setup_breakfast (无候选值)`
- `proc_setup_road_trip (无候选步骤)`

我核过最后一次 workload：

- `pref_setup_breakfast`
  - `canonical_value = null`
  - `data/benchmark/preference_answers.yaml` 中没有该条目
- `proc_setup_road_trip`
  - `canonical_steps = []`
  - `data/benchmark/procedural_answers.yaml` 中虽然有 topic
  - 但没有 `p008` 条目

这说明当前剩下的空值已经更偏向：

- 静态数据覆盖缺口
- truth 建模仍不够完整

而不是单纯 preview 选错 spec。

### B. reasoning child truth 仍有 coverage 缺口

最后一次 workload 里依然能看到部分 reasoning 子偏好 spec 为 `null`，例如：

- `pref_reasoning_anime_naruto`
- `pref_reasoning_classical_beethoven`
- `pref_reasoning_classical_mozart`

这说明：

- reasoning 链级 summary 已经正确
- 但其子偏好 base truths 仍是稀疏覆盖状态

### C. benchmark 答案层重构完全没有落地

我们只讨论了方向，没有开始真正实现：

- 没有新增 per-profile truth pack 格式
- 没有把 `answer_bank` 从“唯一真值源”降级成模板层
- 没有把 `answer_compiler` 改成先读 resolved truth pack
- 没有把 `script` 从 reasoning concrete content 中抽离
- 没有给 `ReasoningAnswerSpec` 真正填入 `sub_spec_ids`

### D. Phase4 / replay 主线没有处理

`0917` 里提到的 replay/Phase4 问题，这次完全没有动：

- `EvaluationPipeline.run()` 的 V2 replay gap 没处理
- legacy compat 清理没做
- `_LEGACY_*`
- `SessionTestBinding`
- `TestCaseDefinition`
- `legacy-flat`
- 旧 procedural / compat shim 的清理都没动

## 我本次做过的验证

### 1. 最近测试

我跑过：

```bash
PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py tests/evaluation/test_testcase_allocator.py tests/presentation/test_workload_report.py
```

结果：

- `47 passed`

### 2. `smoke` 构建

我跑过两次：

```bash
PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke
```

第一次产物：

- `output/workloads/2026-03-25-09-42-12/`

第二次产物（最终应优先信这次）：

- `output/workloads/2026-03-25-09-46-01/`

第二次关键观测：

- `Stage 2` 不再显示 `Session-native Chains`
- reasoning 不再显示 `Trigger ?`
- reasoning 链预览开始显示链级 summary
- 仍残留：
  - `pref_setup_breakfast (无候选值)`
  - `proc_setup_road_trip (无候选步骤)`

## review-diff 结论

### 总结

- 这轮修改已经把“展示口径错 / reasoning 半条链 / spec owner 错位”这几类问题往前推了一步
- 但它没有完成 benchmark truth model 的收口
- 当前最大的风险不再是“preview 选错 spec”，而是“base truth 仍稀疏、ownership 仍混层”

### 我检查后认为最值得提醒的点

- `miletalk/evaluation/testchain/answer_compiler.py`
  - 仍然是长文件
  - 当前修补在正确方向上，但 fallback 体系还没升级为真正的 truth layer
- `miletalk/presentation/workload_report.py`
  - 也是长文件
  - 本次 preview 逻辑继续堆在同一文件里，后续若继续演化最好拆 helper
- `tests/evaluation/test_compiled_workload.py`
  - 已经很长
  - 如果继续推进 truth pack / reasoning derived-truth，建议单独拆出 compiler + reasoning 相关测试文件

### 风险排序

- **medium**：空 spec 仍大量存在，data coverage / truth model 未真正收口
- **medium**：reasoning 仍处于“部分 derived、部分靠 script 承载内容”的过渡态
- **high**：Phase4 / replay gap 仍未处理（来自 `0917`，本次未动）

## 当前最该记住的几句话

- 我这次修的是“选对 spec / 选对 topic owner / 避免 reasoning 半条链”，不是“彻底修完空 spec”。
- `Session-native Chains` 已经不是当前问题。
- reasoning preview 选错 spec 这条，已经明显改善。
- 现在最大的结构性问题是：
  - benchmark base truth 稀疏覆盖
  - reasoning 仍未彻底降级成 derived truth
  - Phase4 / replay 仍然悬空

## 下一位接手人建议顺序

1. 先读：
   - 本文
   - `docs/agent_updates/2026-03-25-0926-cli-chain-display-bug-localization.md`
   - `docs/agent_updates/2026-03-25-0917-replay-gap-and-phase4-handoff.md`

2. 先决定你接哪条线：
   - 如果接“benchmark 空 spec / truth ownership”，优先走答案层重构
   - 如果接“Phase4 / replay”，优先回到 `0917` 的 replay gap

3. 如果接答案层问题，先跑：

```bash
PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke
```

优先看最终产物：

- `output/workloads/2026-03-25-09-46-01/workload.json`

重点盯：

- `pref_setup_breakfast`
- `proc_setup_road_trip`
- reasoning child specs 是否仍为 `null`

4. 如果接 reasoning truth model，优先读这些文件：

- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/testchain/answer_specs.py`
- `miletalk/evaluation/testchain/resolver.py`
- `miletalk/evaluation/pipeline/session_runner.py`
- `miletalk/core/answer_store.py`
- `miletalk/evaluation/agents/reviewer.py`
- `miletalk/evaluation/agents/screenwriter.py`

5. 如果接 Phase4 / replay，优先回到这些文件：

- `miletalk/evaluation/pipeline/orchestrator.py`
- `miletalk/evaluation/workload.py`
- `miletalk/evaluation/testchain/resolver.py`
- `tests/generateScript/test_memory_update_pipeline.py`
- `tests/evaluation/test_workload_bundle.py`
- `tests/evaluation/test_compiled_workload.py`

6. 不要盲信下面这些东西：

- `script` 里的 reasoning setup 具体文本
  - 它当前还不是干净的唯一真值源
- `answer_bank` 当前的覆盖状态
  - 它仍是稀疏的
- `miletalk/configs/pipeline.py`
  - 这是用户自己的本地实验
- `.cursor/skills/review_agent_output/SKILL.md`
  - 这是任务中途出现的非我改动

7. 如果你继续做答案重构，我建议默认方向是：

- `profiles.yaml` 继续只管 persona
- per-profile truth pack 只收 `preference` / `procedural`
- `schedule` / `navigation` 继续留在 workload 级冻结层
- `reasoning` 改成 derived truth：
  - 不保有独立内容源
  - 只引用 child specs
  - `script` 只做舞台，不再做答案库
