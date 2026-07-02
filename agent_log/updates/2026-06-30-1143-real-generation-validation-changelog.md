# Real Generation Validation

## 接收到的任务

用户要求真实运行一轮“生成答案、生成世界、生成 workload”，并判断结果是否正确。

## 最终实现的结果

完成真实闭环验证：

- 调用 LLM 为 `p001` 生成 benchmark answers，并写回 `data/benchmark/profile_truth_pack.yaml`。
- 用 `seed=42` 强制重生成全量 world 数据。
- 基于新 answers 和 world 数据分别构建 `smoke` 与 `test` profile workload，并运行 BenchmarkAuditor。
- 跑近邻合同测试和全量 pytest。

## 承接关系

- 前序实现记录：`agent_log/updates/2026-06-30-1134-directory-refactor-phase2-changelog.md`

本记录补充 phase 2 之后的真实运行验证，不再改目录结构。

## 修改的具体内容

- `data/benchmark/profile_truth_pack.yaml`
  - `p001` 的 preferences / procedurals / reasoning / schedules 由真实 `benchmark_generate_answers.py` 重新生成。
  - 生成结果数量：preferences 23、procedurals 3、reasoning 3、schedules 10。
- `data/world/`
  - 执行全量重生成后无 git diff，说明当前 world 生成与已提交数据一致。

## 执行命令

- `PYTHONPATH=. python scripts/benchmark_generate_answers.py --profiles-ids p001`
- `PYTHONPATH=. python scripts/world_build.py --city all --seed 42 --force`
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`
- `PYTHONPATH=. python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`
- `PYTHONPATH=. pytest tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_static_data_contracts.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_benchmark_auditor.py tests/evaluation/test_scheduler_weekday_template.py tests/core/test_sandbox_map.py tests/world/test_generator.py -q`
- `PYTHONPATH=. pytest -q`

## 验证或测试结果

- answer generation 成功：`p001` 生成 `pref=23, proc=3, reasoning=3, schedule=10`。
- world generation 成功：14 个城市全部生成；`data/world` 没有 diff。
- smoke workload：`output/workloads/2026-06-30-11-40-37/workload.json`，auditor `passed: ✅`。
- test workload：`output/workloads/2026-06-30-11-40-53/workload.json`，auditor `passed: ✅`，`total specs: 76`。
- test workload 分布：
  - scripts 27
  - test chains 39
  - answer specs 76
  - navigation facts 14
  - schedule types：standard 21、pre 2、memory 2、navigation 2
  - case types：preference 23、avoidance 3、procedural explicit 3、procedural implicit 2、schedule 2、navigation 2、reasoning 3、procedural update 1
- 自定义语义检查 problems 0：
  - pre session 有 `schedule_setup:`
  - memory session 有 `schedule_recall:`
  - procedural implicit 在 session opening
  - stage location 和 coordinates 完整
  - navigation recall 有 destination / actual date / time expression，`correct=True` 时 user time 与 actual time 一致
  - node 的 `answer_spec_id` 都能找到对应 spec
- 近邻测试通过：`139 passed`
- 全量测试通过：`394 passed`

## 发现与判断

- 功能正确：答案、world、workload 生成链路都能跑通，auditor 和 pytest 都通过。
- `data/world` 重生成无 diff，world 生成是确定性的。
- `profile_truth_pack.yaml` 的 p001 被真实 LLM 改写，且新输出不再带旧的 `render_hints` 字段；当前 schema 和测试允许这一点。如果希望保留 `render_hints`，需要后续把它写入 answer generator 合同。
- world build 输出里 `Dunhallow -> data/world/sedgemoor`、`Presfield -> data/world/wrenfield` 来自 `CITY_REGISTRY` 的 slug/name 映射；不影响加载和测试，但显示名与目录名不同，后续可单独决定是否收口命名。

## 剩余风险或未完成项

- 本次只真实生成 `p001` answers，没有批量生成全部 profiles，以避免一次性 LLM 成本和大范围静态数据漂移。
- 最新 test workload 输出位于 `output/workloads/2026-06-30-11-40-53/`，属于验证产物。
