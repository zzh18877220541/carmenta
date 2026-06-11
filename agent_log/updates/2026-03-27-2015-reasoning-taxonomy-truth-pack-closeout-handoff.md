# Reasoning Taxonomy Truth Pack Closeout Handoff

## 承接关系

这份 handoff 把这条线的三份关键材料串起来：

1. 前辈 handoff：
   [`2026-03-27-1942-reasoning-taxonomy-truth-pack-handoff.md`](2026-03-27-1942-reasoning-taxonomy-truth-pack-handoff.md)
2. 设计计划：
   `~/.cursor/plans/reasoning-truth-pack_6e2dae0e.plan.md`
3. 本轮实现记录：
   [`2026-03-27-2010-reasoning-taxonomy-truth-pack-implementation.md`](2026-03-27-2010-reasoning-taxonomy-truth-pack-implementation.md)

如果计划文件后来被移动，优先按同名文件 `reasoning-truth-pack_6e2dae0e.plan.md` 查找。

## 这轮我干了什么

简单说，就是把前辈 handoff 里的计划真正落到代码里了：

- 新增 `data/benchmark/reasoning_taxonomy.yaml`
- 扩展 `data/benchmark/profile_truth_pack.yaml`，让 `preference / procedural / reasoning` 共用 per-profile truth source
- 新增 `miletalk/evaluation/benchmark/profile_truth_pack.py` loader
- 把 reasoning 从旧的 `leaf -> super-category` 改成新的 `domain -> label -> evidence`
- 改了 allocator / compiler / spec / resolver / report / auditor，让 workload 冻结和 replay 消费都认新模型
- 补了对应测试和 canonical 文档

## 当前结论

- benchmark build 侧已经正式切到 `domain -> label -> evidence`
- reasoning 的 canonical answer 现在落在 `label`
- `evidence` 只作为 setup clue 冻结在 supporting spec 中
- replay 语义没被改坏，仍然只消费 workload 里的 `answer_specs`
- 旧字段还保留了一层兼容读取，所以短期内不会因为历史 payload 直接崩掉

## 已完成验证

- `PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py tests/presentation/test_workload_report.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_benchmark_answer_bank.py tests/core/test_testchain_v2_contracts.py`
  - 结果：`103 passed`
- `PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit`
  - 结果：通过
  - smoke 中已经能看到 reasoning preview 变成 `domain + label + evidence`

## 还没做的事

- 没跑真实 `benchmark-replay`
- 没清理 `data/preference_topic.yaml` 里遗留的 legacy reasoning leaves
- live answer_store / `PreferenceReasoningAnswer` 仍然沿用 `expected_super_category` 兼容命名，语义上现在其实承载的是 `label_name`

## 下一位接手人建议顺序

1. 先读前辈 handoff，再读计划文件，再读本轮实现记录。
2. 如果只是确认现状，先跑：
   `PYTHONPATH=. pytest -q tests/evaluation/test_testcase_allocator.py tests/evaluation/test_compiled_workload.py tests/presentation/test_workload_report.py`
3. 如果要继续看 build 侧产物，先跑：
   `PYTHONPATH=. python scripts/run_eval.py benchmark-build --benchmark-profile p008 --profile smoke --audit`
4. 如果要继续推进这条线，优先处理：
   - `benchmark-replay` 的真实回放验证
   - legacy reasoning leaves 的退场方案
   - live reasoning answer 命名从兼容字段切到新字段

## 本地状态提醒

- 工作区本来就有无关脏改动，不要顺手回滚
- 特别是 `miletalk/configs/pipeline.py` 不是这轮改动的一部分
- `output/workloads/` 里的旧 workload 不能默认当成新模型样本，优先看本轮 smoke 新生成的产物
