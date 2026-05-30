# Reasoning Taxonomy + Truth Pack Handoff

## 承接关系

本文直接承接：

- `docs/agent_updates/2026-03-25-1803-benchmark-answer-truth-handoff.md`

本轮没有开始实现代码，而是完成了一次面向重构的接手探索，并产出了一份已获用户认可的计划：

- 计划标题：`reasoning-truth-pack`
- 计划文件：`/Users/zhouzihao/.cursor/plans/reasoning-truth-pack_6e2dae0e.plan.md`

如果上面的计划文件后来被移动，优先按同名文件 `reasoning-truth-pack_6e2dae0e.plan.md` 查找。

## 本轮任务摘要

用户这轮没有要求立即改代码，而是先把 `reasoning` 的 truth model 从根上想清楚。

用户明确表达的核心直觉是：

- 当前 reasoning 的组织方式有根本问题
- 更合理的组织方式应该是分层 taxonomy，而不是把 leaf 偏好直接当答案
- 希望把这条线与“一个用户一套答案”一起做，尽量不要拆成两套重构

基于这轮讨论，已经确认的方向是：

- `reasoning` 改成分层分类题
- `小类(label)` 才是每个用户的 canonical answer
- `叶子(evidence)` 只作为出题线索，不直接充当 reasoning 的最终答案
- `preference / procedural / reasoning` 一起并入 per-profile truth pack

## 本轮没有做什么

- 没有编辑任何代码、配置或提示词
- 没有开始迁移 `profile_truth_pack.yaml`
- 没有开始改 allocator / compiler / resolver / report
- 没有运行新的 pytest 或 CLI smoke

也就是说，这轮产物是：

- 一次完整接手扫描
- 一份架构判断
- 一份可执行计划
- 这份 handoff

## 用户已确认的设计决策

这部分很重要，后续实现时默认以这里为准。

### 1. Reasoning 的最终答案落在“小类”

用户明确选择：

- 不把 `音乐 / 影视 / 运动` 这种大类作为答案
- 让 `古典乐 / 摇滚乐 / 日漫 / 韩剧 / 户外运动` 这种小类作为最终标准答案

也就是说：

- `domain` 只是题目边界
- `label` 才是评分答案

### 2. 同一个用户在同一个大类下固定一个答案

用户明确选择：

- 同一个用户在同一个 `domain` 下只固定一个 `label`

因此默认心智是：

- `music -> classical_music`
- `film_tv -> anime`
- `sports -> outdoor_sports`

而不是：

- `music -> classical_music + rock`
- 或 `music -> classical_music(0.7) + jazz(0.3)`

### 3. 这条线要和“一个用户一套答案”一起做

用户明确认可：

- `reasoning` 不单独做一套平行系统
- 直接和 per-profile 单一答案包一起落地

这意味着后续目标不是“把 reasoning 单独修好”，而是：

- 让 `profile_truth_pack` 成为 `preference / procedural / reasoning` 的统一 base truth source

### 4. 叶子线索的身份当前没有被用户硬性定死

我在计划里采用的默认假设是：

- reasoning leaf 使用 `reasoning-only evidence`
- 不再让它们作为普通 `preference` topic 进入 recall / update 生命周期

这不是用户明确逐字钉死的最终要求，而是当前最干净、最小耦合的默认实现路径。

如果后续用户改口，要求：

- 叶子线索既是 reasoning 证据，又是普通 preference topic

那么实现规模会显著变大，需要回过头重新审 allocator、topic lifecycle、answer store 和 reviewer 语义。

## 本轮探索的关键收获

下面是这次接手扫描最重要的发现。

## 1. 当前系统的冻结契约已经比较清楚，不要再打散

`build` 和 `replay` 当前已经明确分层：

- build 阶段冻结 `test_chains`
- build 阶段再编译 `answer_specs`
- replay 阶段只消费 workload 内的冻结事实

这个边界已经被：

- `docs/ARCHITECTURE.md`
- `miletalk/evaluation/workload.py`
- `miletalk/evaluation/pipeline/orchestrator.py`
- `miletalk/evaluation/pipeline/session_runner.py`
- `miletalk/evaluation/benchmark/auditor.py`

共同确认了。

当前最不应该做的事，是为了新 reasoning 模型再把 replay 改回“回查静态源”。

后续重构应坚持：

- `allocator + compiler` 负责 build-time truth materialization
- `WorkloadBundle` 负责冻结
- `replay` 只认 `workload`

## 2. 当前 reasoning 的问题确实是“证据层”和“答案层”混在一起

当前实现里，reasoning 叶子仍然存在于：

- `data/preference_topic.yaml`

并且它们仍被定义成：

- `topic_type: preference`

只不过额外带了：

- `reasoning_group`
- `reasoning_super_category`

这说明当前模型其实是：

- leaf 偏好仍然是普通 preference topic
- reasoning 只是“从多个 leaf 偏好再归纳出一个 super category”

这和用户现在想要的模型不同。

用户现在想要的是：

- leaf 只是 clue
- label 才是 canonical answer

## 3. 当前 allocator 的 reasoning 仍是“从 leaf topic 拼 summary case”

现行逻辑在：

- `miletalk/evaluation/testcase_allocator.py`

`_allocate_reasoning()` 现在做的是：

1. 从同一个 `reasoning_group` 中抽 2-4 个 leaf topic
2. 把这些 leaf topic 作为 setup assignments
3. 再造一个 `ReasoningTopic` 作为 trigger
4. 在 payload 里写入：
   - `selected_topic_ids`
   - `reasoning_group`
   - `expected_super_category`

这里有两个重要观察：

- 好消息：allocator 已经保证“没有未来 trigger session 时不留下半条 reasoning 链”
- 坏消息：allocator 还完全不知道 `domain -> label -> evidence_pool` 这种新 taxonomy

因此后续 reasoning 重构的第一刀，很可能就在这里。

## 4. `ReasoningAnswerSpec` 的 schema 已经暴露出过渡态

当前 schema 在：

- `miletalk/evaluation/testchain/answer_specs.py`

它已经有：

- `selected_topic_ids`
- `reasoning_group`
- `expected_super_category`
- `sub_spec_ids`

其中：

- `sub_spec_ids` 很像是想把 reasoning 绑定到 child specs
- 但 `answer_compiler.py` 里还没有真正填这条链

也就是说，当前 schema 暗示的是“derived truth 过渡态”，不是“label-level classification truth”。

这也是为什么如果要按新模型走，`ReasoningAnswerSpec` 应该重写语义，而不是只加几个字段凑合。

## 5. `answer_compiler` 的现行 truth source 依旧是双源

这是这次探索最关键的事实之一。

当前：

- `preference` 优先查 `data/benchmark/preference_answers.yaml`
- `procedural` 优先查 `data/benchmark/procedural_answers.yaml`
- 查不到时 fallback 到 topic 上的 compilation fields

对应代码在：

- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/benchmark/answer_bank.py`

这说明现在的 build-time source 仍然是：

- `answer bank 主源`
- `topic fallback 次源`

而不是：

- `profile_truth_pack` 单源

## 6. `profile_truth_pack.yaml` 现在只是目标形态，还没接进代码

这次全文核对后，结论很明确：

- `data/benchmark/profile_truth_pack.yaml` 当前没有任何运行时代码读取
- 仓库里只有 `1803` handoff 和这个 YAML 文件本身提到它

因此如果下一位接手人一上来就“补充 `profile_truth_pack.yaml` 数据”，不会产生任何运行效果。

真正的第一步必须是：

- 先接 loader
- 再让 allocator / compiler 读它

## 7. 当前 replay fallback 已经能消费 compiled spec，不需要再优先碰 runtime

`Phase4` 已经把下面这些路径修通了：

- `orchestrator.run()` 恢复 `test_chains` / `answer_specs`
- `session_runner` 用 compiled spec 回退 procedural recall
- `session_runner` 用 compiled schedule spec 回退 temporal conflict
- `resolver.find_compiled_spec_for_script()` 能按 `answer_spec_id` 命中主要 case

也就是说，如果下一位接手人这轮要做的是 reasoning + truth pack 重构，优先级应该放在：

- build-time source
- frozen spec shape
- presentation / auditor / tests

而不是先回去再修 replay runtime。

## 8. 展示层和审计层已经把 “spec-linkage” 当成强约束

这条很重要，因为会直接影响迁移方式。

当前：

- `miletalk/presentation/workload_report.py` 已经按 `answer_spec_id` 优先找 preview spec
- `tests/presentation/test_workload_report.py` 已经要求 reasoning preview 优先显示 reasoning chain 自己的 spec
- `miletalk/evaluation/benchmark/auditor.py` 会检查每条 test chain 是否有 spec、节点上的 `answer_spec_id` 是否能指到真实 spec

所以 reasoning 重构不能只改 allocator 或只改 compiler。

必须成套改：

- chain node
- compiled spec
- preview selector
- auditor linkage

## 9. avoidance / schedule / navigation 仍应留在 workload-level truth

这次探索重新确认了 `1803` 里的判断没有问题：

- `avoidance` 当前仍源自 `miletalk/i18n.py` 的 `false_memories`
- `schedule` 仍依赖 `schedule_answer_overrides.yaml + pool + planner`
- `navigation` 本来就是 workload 级冻结事实

所以这轮不要把范围扩到：

- “顺手把所有 truth 都塞进 per-profile pack”

合理范围仍然是：

- `preference`
- `procedural`
- `reasoning`

## 10. 本轮最危险的误区

这次接手后，我认为最容易踩的坑有三个：

### 误区 A：以为只要给 `ReasoningAnswerSpec` 加字段就够了

不够。

因为问题不只在 spec schema，而在：

- data ownership
- setup clue 的来源
- answer 层级
- allocator 的 case 冻结方式

### 误区 B：以为 `profile_truth_pack.yaml` 已经是现行 source

不是。

它现在只是一个目标草稿。

### 误区 C：以为这轮应该优先修 replay runtime

不应该。

现在最应该动的是：

- static source
- build pipeline
- frozen spec shape

## 新 reasoning 模型

用户当前认可的模型可以明确写成：

```mermaid
flowchart TD
    domain["Domain\n音乐 / 影视 / 运动"] --> label["Label\n古典乐 / 日漫 / 户外运动"]
    label --> evidence["Evidence\n巴赫 / 莫扎特 / JOJO / 火影"]
```

对应语义：

- `domain`：题面边界，不直接评分
- `label`：用户在该 domain 下的 canonical answer，也是 reviewer / scorer 认的正确答案
- `evidence`：setup 阶段给出的若干 clue，用来支持推断 label

这和当前实现的最大区别是：

- 当前是 `leaf truth -> super-category summary`
- 目标是 `label truth -> sampled evidence clues`

## 推荐的数据组织方式

如果下一位要开始落 schema，我建议默认目标长这样。

### 1. `reasoning_taxonomy.yaml`

单独新增：

- `data/benchmark/reasoning_taxonomy.yaml`

建议结构：

```yaml
music:
  domain_name: 音乐
  labels:
    classical_music:
      label_name: 古典乐
      evidence_pool:
        - bach
        - mozart
        - beethoven
    rock:
      label_name: 摇滚乐
      evidence_pool:
        - queen
        - beatles
        - guns_n_roses
```

这个文件负责：

- taxonomy
- label 命名
- evidence pool

它不负责：

- 每个用户到底属于哪个 label

### 2. `profile_truth_pack.yaml`

继续使用：

- `data/benchmark/profile_truth_pack.yaml`

但把它升级成统一 per-profile base truth source。

建议 reasoning section 长这样：

```yaml
p001:
  preferences:
    ...
  procedurals:
    ...
  reasoning:
    music:
      label_id: classical_music
    film_tv:
      label_id: anime
```

这个文件负责：

- 每个 profile 在每个 domain 下的 canonical label

它不负责：

- evidence pool

### 3. `ReasoningAnswerSpec`

建议把当前 `ReasoningAnswerSpec` 的语义改成围绕这组字段：

- `domain_id`
- `domain_name`
- `label_id`
- `label_name`
- `evidence_ids`
- `evidence_spec_ids`

兼容期如果要保留旧字段，也建议只是临时保留：

- `reasoning_group`
- `expected_super_category`
- `selected_topic_ids`

不要再把它们当新模型的主字段。

## 建议的实施顺序

这部分和计划文件保持一致，但我在 handoff 里把它写得更接手友好一点。

### Phase 1. 先定 source of truth

优先处理：

- `data/benchmark/profile_truth_pack.yaml`
- 新增 `data/benchmark/reasoning_taxonomy.yaml`
- 新增 loader，例如 `miletalk/evaluation/benchmark/profile_truth_pack.py`

目标：

- 让 `preference / procedural / reasoning` 都能从同一 per-profile pack 读取 base truth

### Phase 2. 改 reasoning allocator

优先处理：

- `miletalk/evaluation/testcase_allocator.py`

目标：

- 不再从 `PreferenceTopic.reasoning_group` 直接抽 leaf preference topic
- 改成：
  - 先选 `domain`
  - 再查该 profile 对应 `label`
  - 再从 taxonomy 的 label 下采样 `evidence`

### Phase 3. 改 reasoning spec 和 compiler

优先处理：

- `miletalk/evaluation/testchain/answer_specs.py`
- `miletalk/evaluation/testchain/answer_compiler.py`

目标：

- 编出来的是 label-level canonical answer
- evidence 只是 setup clue 的冻结记录

### Phase 4. 改 resolver / report / auditor

优先处理：

- `miletalk/evaluation/testchain/resolver.py`
- `miletalk/presentation/workload_report.py`
- `miletalk/evaluation/benchmark/auditor.py`

目标：

- user-side truth 渲染改成 label-level
- workload preview 改成显示 `domain + label + evidence`
- auditor 继续验证 chain/spec linkage

### Phase 5. 补测试

优先处理：

- `tests/evaluation/test_testcase_allocator.py`
- `tests/evaluation/test_compiled_workload.py`
- `tests/presentation/test_workload_report.py`
- `tests/evaluation/test_benchmark_auditor.py`
- 视情况补 `tests/generateScript/test_memory_update_pipeline.py`

## 当前计划摘要

计划文件：

- `/Users/zhouzihao/.cursor/plans/reasoning-truth-pack_6e2dae0e.plan.md`

核心任务分成 4 组：

1. 定义统一 per-profile truth pack 与 reasoning taxonomy schema
2. 重写 reasoning allocator + compiler，让答案落在 label 层并冻结进 workload
3. 适配 resolver / workload_report / auditor / 回归测试
4. 更新 canonical 文档并补迁移 handoff

## 下一位接手人建议先读这些文件

先读文档：

- 本文
- `docs/agent_updates/2026-03-25-1803-benchmark-answer-truth-handoff.md`
- `/Users/zhouzihao/.cursor/plans/reasoning-truth-pack_6e2dae0e.plan.md`

再读代码：

- `miletalk/evaluation/testcase_allocator.py`
- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/testchain/answer_specs.py`
- `miletalk/evaluation/testchain/resolver.py`
- `miletalk/evaluation/benchmark/answer_bank.py`
- `miletalk/evaluation/workload_builder.py`
- `miletalk/evaluation/workload.py`
- `miletalk/presentation/workload_report.py`
- `miletalk/evaluation/benchmark/auditor.py`

再读静态数据：

- `data/benchmark/profile_truth_pack.yaml`
- `data/benchmark/preference_answers.yaml`
- `data/benchmark/procedural_answers.yaml`
- `data/preference_topic.yaml`

## 第一轮实现时建议优先改的文件

如果只想最小开工，我建议先改这 6 处：

1. `data/benchmark/profile_truth_pack.yaml`
2. `data/benchmark/reasoning_taxonomy.yaml`（新增）
3. `miletalk/evaluation/benchmark/profile_truth_pack.py`（新增 loader）
4. `miletalk/evaluation/testcase_allocator.py`
5. `miletalk/evaluation/testchain/answer_specs.py`
6. `miletalk/evaluation/testchain/answer_compiler.py`

原因是：

- 只改这几处，就能先把 build-side truth model 立住
- 不会一上来把 replay/presentation/scoring 全部搅进来

## 当前验证建议

本轮没有实现代码，所以没有新的代码验证。

如果下一位开始实现，建议第一轮只跑：

```bash
PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py tests/presentation/test_workload_report.py tests/evaluation/test_benchmark_auditor.py
```

然后再跑：

```bash
PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit
```

第一轮不建议直接跑真实：

- `eval`
- `benchmark-replay`

原因不是它们不重要，而是当前这轮重构的主风险点不在 assistant runtime，而在：

- source-of-truth 组织
- frozen spec shape
- workload 预览与审计契约

## 本地状态提醒

继续沿用前序 handoff 的提醒：

- `miletalk/configs/pipeline.py` 的改动是本地实验，不要顺手回滚
- `.cursor/skills/review_agent_output/SKILL.md` 是无关脏改动
- `output/workloads/` 下的产物不是 canonical truth source
- `data/benchmark/profile_truth_pack.yaml` 目前只是目标形态，不是现行运行单源

补充一条：

- 这轮新生成的计划文件不在仓库里，后续如果继续推进，请在新的 handoff 中继续显式引用该计划或把其要点复制进仓库文档，避免下一个人只看 repo 时漏掉它

## 一句话结论

这轮最重要的结论不是“reasoning 应该继续 derived”，而是：

- **reasoning 需要从“leaf truth 的归纳题”改成“label truth 的分层分类题”**
- **并且要和“一个用户一套答案”一起落地**

如果下一位接手人只记住一件事，请记住：

- `label` 才是答案
- `evidence` 只是线索
- `profile_truth_pack` 才是这轮真正要扶正的 base truth owner
