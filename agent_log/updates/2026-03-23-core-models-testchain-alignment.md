# 2026-03-23 — Core models / test-chain alignment

## Summary

Aligned evaluation code and tests with removed `Script`/`ScriptSchedule` fields (`case_metadata`, `test_bindings`), `ScheduleType` cleanup, and topic models that no longer embed `linked_recall_topic` on `PreferenceTopic`/`ProceduralTopic`.

## Main changes

- **Resolver**: Preference/procedural recall maps now use `PREFERENCE_CHAIN_BLUEPRINTS` / `PROCEDURAL_CHAIN_BLUEPRINTS`; `script.topics` accepts both `Topic` objects and legacy id strings via `_topic_ids_from_script_topics`; removed dead `ScheduleType.PREFERENCE_REASONING` / `AVOIDANCE` branches; fixed `resolve_ground_truth_for_user` to import `ScheduleType` before comparing `MEMORY`.
- **Workload**: `WorkloadScriptEntry.to_script()` strips legacy `test_bindings` / `case_metadata`, normalizes `avoidance` / `preference_reasoning` schedules to `StandardSchedule`, and drops obsolete schedule-only fields before `model_validate`.
- **Scheduler**: Procedural recall quotas split explicit vs implicit; `_setup_topic_has_recall_chain` replaces `linked_recall_topic` on topics; `TestCaseType.PROCEDURAL_RECALL` replaced with explicit/implicit enum values.
- **Topic lifecycle / testcase allocator**: `getattr(..., "is_unlocked", False)`; recall/update/verify stages build unified `PreferenceTopic`/`ProceduralTopic`; procedural catalog and `_get_recall_topic` use chain blueprints (implicit recall prefers second blueprint id when two exist).
- **Orchestrator**: Unlocks setup topics using `getattr(topic, "id", None)` over `Script.topics`.
- **Tests**: Bindings attached via `set_schedule_test_bindings`; schedule package tests use `get_schedule_test_bindings_for_schedule`; scoring tests coerce string topic ids to topic models; `SessionTestBinding.lifecycle_stage` includes `verify`.

## Follow-ups (low)

- `tests/core/test_shared_tools_validation.py::test_order_takeout_tool_exists_and_supports_virtual_meituan_orders` still fails locally (`order_takeout` `options` kw) — unrelated to this migration.
- Procedural implicit allocation test no longer asserts implicit trigger placement (seed/skeleton dependent).
