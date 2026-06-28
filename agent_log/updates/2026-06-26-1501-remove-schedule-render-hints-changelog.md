# 移除 schedule overrides 的 render_hints 并强化 POI prompt

## 任务概述

- 接收到的任务：用户要求删除 schedule 的 `render_hints`，并在 prompt 中强调只能填写真实 POI 名。
- 最终实现的结果：schedule override 数据、生成器输出、benchmark schema 和 compiler/scheduler 链路都不再携带 schedule `render_hints`；schedule prompt 明确要求地点类 slot 使用 World POI Database 中的 exact POI name。

## 承接关系

- 前序实现记录：[重新生成 schedule_answer_overrides](agent_log/updates/2026-06-26-1451-regenerate-schedule-overrides-changelog.md)
- 本次新增内容：在重新生成后的 schedule overrides 基础上删掉冗余 `render_hints` 字段，并把之前发现的 POI 名改写问题前移到 prompt 约束里。

## 修改内容

- `data/benchmark/schedule_answer_overrides.yaml`
  - 删除 100 个 schedule override entry 里的 `render_hints`。
  - 保留 `mode` 和 `canonical_slots`。
- `prompts/en/AnswerGenerator/schedule_answer.md`
  - 输出格式不再要求 `render_hints`。
  - 明确地点类 slot 必须从 World POI Database 复制 exact name。
  - 明确禁止 invent / translate / abbreviate / decorate / append POI name。
  - 对牙科场景补充：如果医院名不含 `Dental`，不要追加 `Dental`，牙科用途写进 `dental_visit_reason`。
- `miletalk/evaluation/workload_build/answer_generator.py`
  - schedule answer 验证结果不再返回 `render_hints`。
  - schedule generation context 不再要求 render hints，并强调 POI exact name。
- `miletalk/evaluation/benchmark/schema.py`
  - `ScheduleOverrideAnswer` 移除 `render_hints` 字段。
- `miletalk/evaluation/workload_build/answer_compiler.py`
  - schedule override 解析只返回 `canonical_slots`。
  - schedule specs 的 `render_constraints` 对 schedule override 保持空列表。
- `miletalk/evaluation/workload_build/scheduler.py`
  - 调用 `resolve_schedule_canonical_slots()` 时只接收 canonical slots。
- `tests/evaluation/test_benchmark_answer_bank.py`
  - schedule override 单测断言不再有 `render_hints` 属性。

## 验证

- `python -m py_compile miletalk/evaluation/workload_build/answer_generator.py miletalk/evaluation/workload_build/answer_compiler.py miletalk/evaluation/workload_build/scheduler.py miletalk/evaluation/benchmark/schema.py`：通过
- schedule override 结构与语义校验：`validation_error_count=0`
  - 无 schedule `render_hints`
  - slot keys 精确匹配 `schedule_pool.yaml`
  - 医院 / 牙科医院 / 公园字段命中对应城市 world POI
  - car maintenance brand 与 profile 车型一致
- `PYTHONPATH=. pytest -q tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_scheduler_weekday_template.py tests/generateScript/test_schedule_three_times.py tests/generateScript/test_schedule_setup_render.py`：`78 passed`
- `python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`：通过，auditor passed

## review-diff 结论

- 变更范围清晰，schedule override 的数据模型和生成器输出已经与 YAML 结构一致。
- `render_hints` 仍保留在 preference / procedural / reasoning 链路，本次只删除 schedule override 的字段。
- 未发现新的跨层依赖或重复逻辑。

## 剩余风险

- 当前 prompt 只能约束下一次 LLM 生成；已有 schedule overrides 已通过脚本校验 POI 名。
- `benchmark_generate_answers.py` 仍没有正式 schedule-only 模式，后续再生成 schedule-only 时建议补一个 CLI 参数。

## 下一位接手人建议顺序

1. 先读 `prompts/en/AnswerGenerator/schedule_answer.md` 和 `data/schedule_pool.yaml`。
2. 再读 `data/benchmark/schedule_answer_overrides.yaml`，确认 entry 只含 `mode` 与 `canonical_slots`。
3. 首条验证建议跑 schedule override 结构校验和 `PYTHONPATH=. pytest -q tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py`。
