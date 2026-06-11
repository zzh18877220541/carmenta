# ARCHITECTURE.md — Model Redesign V2 doc sync

## Task

Update `docs/ARCHITECTURE.md` for Model Redesign V2: sequential build/eval pipeline, SoT table, benchmark-build wording, memory-type labels, trigger rules.

## Changed files

- `docs/ARCHITECTURE.md`

## Key changes

- §2: Replaced producer-consumer / live-eval description with workload-driven sequential pipeline (build-workload → frozen `WorkloadBundle` → eval replay).
- §3: Dropped preference/procedural manager rows; script factory row now `workload_builder → scheduler` / build phase; added `WorkloadBundle.test_chains` row.
- §4.1: Removed `live-eval` contrast; stated weekday-template for benchmark-build vs `legacy-flat` for non-benchmark.
- §6 memory table: Navigation / Avoidance / Reasoning trigger column labels (Topic naming).
- §6.6: Trigger row uses `payload_kind == "reasoning"` / `primary_case_type == "reasoning"`; `is_trigger_stage` reference points to `testchain/resolver.py`.

## Verification

- Manual read-through of edited sections; aligned trigger wording with `is_trigger_stage()` in `miletalk/evaluation/testchain/resolver.py`.

## review-diff conclusion

Doc-only edits; no code coupling or duplication concerns.

## Follow-ups

- Optional: document full-session trigger for `payload_kind == "navigation"` in the same table if readers need parity with code.
