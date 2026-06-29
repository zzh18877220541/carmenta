# 重新生成 schedule overrides 并严格审计 POI

## 任务概述

- 接收到的任务：用户要求重新生成一批 schedule overrides，并审计是否还有类似“真实 POI 名被 LLM 改写”的问题。
- 最终实现的结果：重新生成了 10 个 benchmark profiles × 10 个 schedule topics 的 `data/benchmark/schedule_answer_overrides.yaml`，并把审计扩展到医院、牙科医院、公园、影院、办公室、车商 POI；最终正式文件审计为 0 错误、0 near miss。

## 承接关系

- 前序实现记录：[移除 schedule render_hints 并强化 POI prompt](agent_log/updates/2026-06-26-1501-remove-schedule-render-hints-changelog.md)
- 本次新增内容：验证强化 prompt 后的真实生成质量，并补齐前一次 prompt 没覆盖到的 `office` / `car_dealer` world POI 注入。

## 生成与审计过程

1. 第一批重新生成到临时文件 `output/schedule_answer_overrides.regenerated.tmp.yaml`。
   - 审计发现 40 个问题。
   - 类型：`meeting_location` 追加了 `Conference Room A/B/C`，`service_center` / `showroom_or_experience_center` 没有用真实 `car_dealer` POI。
2. 更新生成上下文。
   - `AnswerGenerator` 的 world POI 注入新增 `office` 和 `car_dealer` 类别。
   - `schedule_answer.md` 增加 `event_ticket_info` / `temporal_team_meeting` / `temporal_car_maintenance` / `test_drive_appointment` 的 exact POI 约束。
   - `schedule_pool.yaml` 对 `meeting_location`、`service_center`、`showroom_or_experience_center`、`venue` 的说明改成 exact POI。
3. 第二批重新生成。
   - 审计剩余 6 个车商问题。
   - 类型：LLM 选择了真实 `car_dealer` POI，但品牌不匹配，或选择了别的城市的同品牌 POI。
4. 再次更新生成上下文。
   - `AnswerGenerator` 新增 `Matching Car Dealer POIs for this user's car brand` 段落，只把当前 profile 城市中匹配品牌的 car dealer POI 单独列给 LLM。
5. 第三批重新生成并覆盖正式文件。
   - 严格审计结果：`audit_error_count=0`，`near_miss_count=0`。

## 修改内容

- `data/benchmark/schedule_answer_overrides.yaml`
  - 覆盖为第三批重新生成结果。
  - 每条仍只包含 `mode` 与 `canonical_slots`，无 `render_hints`。
- `data/schedule_pool.yaml`
  - 强化地点类字段说明，要求 exact POI。
- `prompts/en/AnswerGenerator/schedule_answer.md`
  - 明确影院、办公室、车商、医院、牙科医院、公园等字段的 exact POI 规则。
- `miletalk/evaluation/workload_build/answer_generator.py`
  - world POI 注入增加 `office`、`car_dealer`。
  - schedule 生成时额外注入当前车品牌匹配的 car dealer POI 白名单。

## 验证

- 生成：第三批 10 profiles × 10 schedule topics 全部成功。
- 严格审计：`audit_error_count=0`，`near_miss_count=0`
  - 无 `render_hints`
  - slot keys 精确匹配 `schedule_pool.yaml`
  - 无 `{city}` 残留
  - 无中文文本
  - `hospital_appointment.medical_facility` 命中对应城市 `hospital` POI
  - `temporal_dentist_appointment.dental_clinic` 命中对应城市 `hospital` POI
  - `park_outing_plan.park_name` 命中对应城市 `park` POI
  - `event_ticket_info.venue` 命中对应城市 `cinema` POI
  - `temporal_team_meeting.meeting_location` 命中对应城市 `office` POI
  - `temporal_car_maintenance.service_center` 命中对应城市 `car_dealer` POI 且品牌匹配
  - `test_drive_appointment.showroom_or_experience_center` 命中对应城市 `car_dealer` POI 且品牌匹配
- `python -m py_compile miletalk/evaluation/workload_build/answer_generator.py`：通过
- `PYTHONPATH=. pytest -q tests/evaluation/test_benchmark_answer_bank.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_scheduler_weekday_template.py tests/generateScript/test_schedule_three_times.py tests/generateScript/test_schedule_setup_render.py`：`78 passed`
- `python scripts/benchmark_build.py --benchmark-profile p001 --profile test --audit`：通过，auditor passed

## review-diff 结论

- 本次修正把 POI 约束前移到生成上下文，减少后处理修补。
- 新增 helper 只服务 `AnswerGenerator` 的 schedule prompt context，不改变 benchmark compile/runtime 结构。
- 未新增测试文件；用严格审计脚本和既有近邻测试覆盖风险。

## 剩余风险

- LLM 生成仍有随机性。当前第三批已审计通过；未来再生成仍应跑同一套 POI 审计。
- 严格审计脚本目前是 one-off 命令，尚未固化为正式测试或 CLI。

## 下一位接手人建议顺序

1. 先读 `miletalk/evaluation/workload_build/answer_generator.py` 的 `_build_world_constraint_text()` 与 `_build_matching_car_dealer_text()`。
2. 再读 `prompts/en/AnswerGenerator/schedule_answer.md` 和 `data/schedule_pool.yaml` 的地点类字段描述。
3. 再次生成 schedule overrides 时，先写到临时文件并跑 POI 审计，审计通过后再覆盖正式 YAML。
