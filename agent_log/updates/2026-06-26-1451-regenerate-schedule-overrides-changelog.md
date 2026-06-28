# 重新生成 schedule_answer_overrides

## 任务概述

- 接收到的任务：用户要求重新生成 `data/benchmark/schedule_answer_overrides.yaml`。
- 最终实现的结果：已调用 `AnswerGenerator.generate_schedule_answers()` 为 `p001` 到 `p010` 逐个 profile 重新生成全部 10 个 schedule topic 的 overrides，并覆盖 `data/benchmark/schedule_answer_overrides.yaml`。

## 承接关系

- 前序实现记录：[Schedule schema pool 与冻结 schedule truth 分层](agent_log/updates/2026-06-26-1442-schedule-schema-pool-changelog.md)
- 本次新增内容：前序任务完成了 schema 与 truth 分层，但当时只做结构迁移；本次实际调用 LLM 重新生成 schedule overrides。

## 修改内容

- 重新生成 `data/benchmark/schedule_answer_overrides.yaml`
  - 每个 profile 生成 10 个 schedule topics。
  - 每个 topic 的 `canonical_slots` 都按 `data/schedule_pool.yaml` 的 `required_slots` 精确输出。
  - 未重生成 `profile_truth_pack.yaml`，也未改 preference / procedural / reasoning truth。
- 生成后做了确定性清理：
  - LLM 对部分 `dental_clinic` 追加了 `Dental` 后缀。
  - 如果该值形如“真实医院名 + Dental”，且真实医院名存在于对应城市 world POI，则还原为真实医院名。
  - 牙科语义保留在 `dental_visit_reason`。

## 验证

- schedule schema integrity：`pool_topics=10 override_topics=10 slot_error_count=0`
- 泛化字段检查：无旧字段 `identifier` / `location` / `person` / `note`
- 语义校验：
  - 无空 slot
  - 无 `{city}` 残留
  - 无中文文本
  - `temporal_car_maintenance.car_brand` 与 profile 车型品牌一致
  - `service_center` 包含对应车型品牌
  - `hospital_appointment.medical_facility`、`temporal_dentist_appointment.dental_clinic`、`park_outing_plan.park_name` 均命中对应城市 `data/world/<city>/pois.json`
- `PYTHONPATH=. pytest -q tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_scheduler_weekday_template.py tests/generateScript/test_schedule_three_times.py tests/generateScript/test_schedule_setup_render.py`：`78 passed`
- `python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`：通过，auditor passed
- `python scripts/benchmark_build.py --benchmark-profile p001 --profile smoke --audit`：通过，auditor passed
- `git diff --check -- data/benchmark/schedule_answer_overrides.yaml`：通过

## review-diff 结论

- 本次 diff 只涉及 `data/benchmark/schedule_answer_overrides.yaml` 的生成内容变化。
- 未发现 schema mismatch、旧泛化字段残留、未填充占位符或 world POI 违例。
- 生成结果里 flight number / person 等自然语言值由 LLM 产生，后续如需完全可复现，需要给生成链路增加固定模型输出快照或离线生成模式。

## 剩余风险

- 本次是 LLM 生成，具体人名、航班号、座位号等内容会随模型输出变化。
- 现有 `benchmark_generate_answers.py` 没有 schedule-only 参数；本次用 one-off Python 调用 `AnswerGenerator.generate_schedule_answers()`，只覆盖 schedule overrides。

## 下一位接手人建议顺序

1. 先读 `data/benchmark/schedule_answer_overrides.yaml` 与 `data/schedule_pool.yaml`。
2. 如果要再次生成 schedule-only，优先考虑给 `scripts/benchmark_generate_answers.py` 增加正式 `--only-schedule` 参数。
3. 首条验证命令建议跑 schema integrity 和 `PYTHONPATH=. pytest -q tests/evaluation/test_compiled_workload.py tests/evaluation/test_scheduler_weekday_template.py`。
