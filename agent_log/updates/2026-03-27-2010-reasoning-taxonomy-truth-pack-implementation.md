# Reasoning Taxonomy Truth Pack 实现记录

## 任务摘要

本轮把 benchmark reasoning 从旧的“leaf preference -> super-category”落地成新的
`domain -> label -> evidence` 模型，并把 benchmark build 侧的
`preference / procedural / reasoning` 统一接到 `profile_truth_pack.yaml`。

这次实现的目标不是改 replay 语义，而是让 build 阶段把新的 reasoning canonical truth
冻结进 `WorkloadBundle.answer_specs`，让 replay / reviewer / report 继续只消费 workload 内事实。

## 承接关系

- 前序 handoff：
  [`2026-03-27-1942-reasoning-taxonomy-truth-pack-handoff.md`](2026-03-27-1942-reasoning-taxonomy-truth-pack-handoff.md)
- 本记录新增内容：
  前序文档主要是设计决策与实施顺序；本记录补充了“已经真正改进代码的内容、验证结果、当前可交付状态和剩余风险”。

## 本次改动文件

- `data/benchmark/profile_truth_pack.yaml`
- `data/benchmark/reasoning_taxonomy.yaml`
- `docs/ARCHITECTURE.md`
- `docs/EVALUATION_SYSTEM.md`
- `miletalk/core/models.py`
- `miletalk/evaluation/agents/reviewer.py`
- `miletalk/evaluation/agents/screenwriter.py`
- `miletalk/evaluation/benchmark/answer_bank.py`
- `miletalk/evaluation/benchmark/auditor.py`
- `miletalk/evaluation/benchmark/profile_truth_pack.py`
- `miletalk/evaluation/benchmark/schema.py`
- `miletalk/evaluation/pipeline/session_runner.py`
- `miletalk/evaluation/testcase_allocator.py`
- `miletalk/evaluation/testchain/answer_compiler.py`
- `miletalk/evaluation/testchain/answer_specs.py`
- `miletalk/evaluation/testchain/resolver.py`
- `miletalk/presentation/workload_report.py`
- `tests/core/test_testchain_v2_contracts.py`
- `tests/evaluation/test_compiled_workload.py`
- `tests/evaluation/test_testcase_allocator.py`
- `tests/presentation/test_workload_report.py`

## 关键实现

### 1. 统一 build-time truth source

- 新增 `data/benchmark/reasoning_taxonomy.yaml`，正式定义 `domain -> label -> evidence_pool`
- 扩展 `data/benchmark/profile_truth_pack.yaml`，加入每个 profile 的 `reasoning.domain -> label_id`
- 新增 `miletalk/evaluation/benchmark/profile_truth_pack.py`，提供：
  - `ProfileTruthPack.lookup_preference()`
  - `ProfileTruthPack.lookup_procedural()`
  - `ProfileTruthPack.lookup_reasoning()`
  - `ReasoningTaxonomy.sample_evidence()`
- `BenchmarkAnswerBank` 默认不再把 `preference_answers.yaml` / `procedural_answers.yaml` 视为最终单源，而是优先从 `profile_truth_pack.yaml` 组装 preference / procedural lookup
- `get_answer_bank_version()` 现在把 `profile_truth_pack.yaml` 和 `reasoning_taxonomy.yaml` 计入 provenance hash

### 2. Reasoning 迁移到 domain-label-evidence

- `TestCaseAllocator._allocate_reasoning()` 改为：
  - 从 profile truth pack 读当前 profile 可用的 reasoning domains
  - 读取 domain 对应的 canonical `label_id`
  - 从 taxonomy 的 `evidence_pool` 采样 2-3 条 evidence
  - 把 evidence setup 作为 supporting `PreferenceTopic` 冻结
  - 把 trigger session 作为链级 `ReasoningTopic`
- reasoning setup assignment 的 `case_payload` 现在冻结单条 evidence 的：
  - `reasoning_evidence_id`
  - `reasoning_evidence_value`
  - `reasoning_label_id`
  - `reasoning_domain_id`
- reasoning trigger payload 现在冻结：
  - `domain_id`
  - `domain_name`
  - `label_id`
  - `label_name`
  - `evidence_ids`
- 为了兼容旧读取路径，payload 仍同时回填：
  - `selected_topic_ids`
  - `reasoning_group`
  - `expected_super_category`

### 3. Spec / Topic 模型升级

- `ReasoningTopic` 新增：
  - `domain_id`
  - `domain_name`
  - `label_id`
  - `label_name`
  - `evidence_ids`
- `ReasoningAnswerSpec` 新增：
  - `domain_id`
  - `domain_name`
  - `label_id`
  - `label_name`
  - `evidence_ids`
  - `evidence_spec_ids`
- 两个模型都保留旧字段的兼容入口，并在 validator 中自动把：
  - `selected_topic_ids -> evidence_ids`
  - `expected_super_category -> label_name`
  - `sub_spec_ids -> evidence_spec_ids`

### 4. Compiler / Resolver / 展示 / Auditor 对齐

- `BenchmarkAnswerCompiler` 现在可以：
  - 从 reasoning evidence setup binding 的 `case_payload` 直接编译 `PreferenceAnswerSpec`
  - 从 reasoning trigger payload 编译新的 `ReasoningAnswerSpec`
  - 自动回填 `evidence_spec_ids`
- `resolver.py`：
  - reasoning payload 读取优先使用 `domain + label + evidence_ids`
  - ground truth 文案改为围绕 `domain -> label` 渲染
- `workload_report.py`：
  - CLI / HTML preview 改为展示 `domain + label + evidence`
  - 会通过 `evidence_spec_ids` 找到 setup clue 的预存答案
- `BenchmarkAuditor`：
  - 新增 reasoning `evidence_spec_ids` 存在性校验
  - coverage 统计会把 reasoning `evidence_ids` 记入 topics covered

### 5. Live / reviewer 兼容

- `screenwriter.py` 的 reasoning prompt label 优先读 `domain_name`
- `session_runner.py` 和 `reviewer.py` 在 live fallback 路径上优先读 `label_name`，但仍兼容 `expected_super_category`

## 验证

### 已运行

- `PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py tests/presentation/test_workload_report.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_benchmark_answer_bank.py tests/core/test_testchain_v2_contracts.py`
  - 结果：`103 passed`
- `PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit`
  - 结果：成功生成 workload / html / auditor report
  - smoke 输出里能看到 reasoning chain 已按新模型冻结为：
    - `影视: 日漫`
    - `运动: 户外运动`
    - `音乐: 摇滚乐`
    且 preview 会显示 sampled evidence 文本

### 未运行

- `tests/generateScript/test_memory_update_pipeline.py`
  - 原因：本轮没有改 memory update 主路径，只做了 reasoning live fallback 的兼容读取
- `benchmark-replay`
  - 原因：本轮先确认 build-side 冻结与 audit 通过，未继续跑真实 assistant replay

## review-diff 结论

- 结论：本轮没有发现需要立刻回退或阻断交付的 correctness 问题
- 已检查：
  - 新模型是否落在 `evaluation/benchmark` 和 `evaluation/testchain` 这些正确层级
  - 新增 schema / loader 是否与现有 `PreferenceCanonicalAnswer` / `ProceduralCanonicalAnswer` 重复造轮子
  - reasoning evidence 编译是否重复实现已有 preference/procedural update 逻辑
  - 展示层是否直接回查静态 YAML
- 当前保留的低风险问题：
  - `miletalk/evaluation/testcase_allocator.py`
  - `miletalk/evaluation/testchain/answer_compiler.py`
  - `miletalk/presentation/workload_report.py`
  这些文件本身已是仓库里的长文件；这次只在原职责内继续扩展，没有再引入新的跨层耦合。若后续 reasoning 继续增维，优先考虑把 reasoning helper 抽到独立模块。

## 剩余风险 / 后续建议

- `data/preference_topic.yaml` 里的 legacy reasoning leaf 仍然存在，但 benchmark build 主路径已经不依赖它们来决定 canonical truth；后续如果确认没有其它 runtime owner，再考虑清理
- `PreferenceReasoningAnswer` / live answer_store 仍沿用 `expected_super_category` 命名；现在实际存的是 `label_name` 语义，属于兼容期字段
- smoke audit 通过了，但 coverage targets 在 smoke 档位仍会提示缺少 `memory / navigation / avoidance`，这不是这次改动引入的失败，而是 smoke 样本规模不足
- 当前没有跑真实 `benchmark-replay`，因此 assistant 端对新的 reasoning 文案是否完全自然，还需要一次真实 replay 观察

## 下一位接手人建议顺序

1. 先读：
   - `docs/agent_updates/2026-03-27-1942-reasoning-taxonomy-truth-pack-handoff.md`
   - 本文件
   - `miletalk/evaluation/benchmark/profile_truth_pack.py`
   - `miletalk/evaluation/testcase_allocator.py`
   - `miletalk/evaluation/testchain/answer_compiler.py`
2. 先跑：
   - `PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py tests/presentation/test_workload_report.py`
3. 如果要继续验证 runtime / replay：
   - 优先跑 `PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit`
   - 再决定是否补 `benchmark-replay`
4. 当前未完全解决的问题：
   - live answer_store 的 reasoning 命名仍是兼容态
   - 旧 `preference_topic.yaml` reasoning leaves 尚未完全退场
5. 不要盲信的本地产物 / 改动：
   - `output/workloads/` 里的旧 workload 仍可能是旧 reasoning shape
   - 工作区本来就有其他脏改动，尤其是 `miletalk/configs/pipeline.py`，不要顺手回滚
