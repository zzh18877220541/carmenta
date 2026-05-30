---
name: test-changes
description: Choose and run the smallest useful validation set after code changes in agent_memory_evaluation. Use after modifying code, prompts, configs, schemas, or runtime behavior. Skip for pure docs-only edits unless you are verifying documented commands or paths.
---

# MileTalk Change Validation

Use this skill after code changes.

This skill decides **what to validate now**.
`docs/TESTING_GUIDE.md` remains the static reference for available commands, suites, outputs, and debugging entrypoints.

## Non-Negotiable First Step

Before running anything:

1. Read `AGENTS.md` and `docs/AGENT_WORKFLOW.md` if they are not already loaded.
2. Read `docs/TESTING_GUIDE.md`.
3. Inspect the current request, changed files, and dirty worktree.
4. Read the closest tests for the subsystem you changed.

Do not jump straight to a broad test sweep.
Pick the smallest validation set that can actually falsify your change.

## Validation Order

Default order:

1. file-level diagnostics or lints for the files you edited
2. nearest `pytest` suites for the touched subsystem
3. `run_eval.py` smoke commands when the change touches CLI, workload, pipeline, presentation, or runtime wiring
4. benchmark commands only when the change touches benchmark generation, weekday-template scheduling, benchmark replay, or benchmark audit behavior

If the task is docs-only:

- usually do not run repo tests
- do verify that document paths, command names, output filenames, and referenced symbols still exist

## What To Run By Change Type

| Change type | Minimum validation |
| --- | --- |
| `scripts/run_eval.py`, CLI flags, help text | `pytest -q tests/cli/test_run_eval_cli.py` |
| workload building, scheduler, testcase allocation, serialization | `pytest -q tests/evaluation/test_compiled_workload.py` |
| weekday-template, benchmark scheduling | `pytest -q tests/evaluation/test_scheduler_weekday_template.py` |
| reviewer, scoring, testchain truth resolution | `pytest -q tests/evaluation/test_scoring.py` |
| answer capture, memory update, pipeline turn flow | `pytest -q tests/generateScript/test_memory_update_pipeline.py` |
| workload HTML / console / output contracts | `pytest -q tests/presentation/test_workload_report.py` and, when output paths or filenames changed, `pytest -q tests/presentation/test_output_contract.py` |
| prompt routing, stage prefixes, AnswerStore trigger semantics | nearest evaluation or generateScript tests plus direct prompt/path verification |

## When A CLI Smoke Run Is Required

Run at least one CLI command from `scripts/run_eval.py` when the change affects:

- workload generation or exported workload contents
- pipeline orchestration or replay loading
- output artifact writing
- CLI argument parsing or subcommand wiring
- benchmark build / replay behavior

Choose the narrowest useful command:

- `python scripts/run_eval.py build-workload --profile smoke`
- `python scripts/run_eval.py eval --workload <path> --assistant-type <type>`
- `python scripts/run_eval.py benchmark-build --benchmark-profile p001 --profile smoke --audit`
- `python scripts/run_eval.py benchmark-replay --workload <path> --assistant-type <type>`
- `python scripts/run_eval.py benchmark-audit --workload <path>`

## How To Decide Scope

Use this rule of thumb:

- single-module refactor: one nearest `pytest` suite plus lints
- cross-layer behavior change: nearest `pytest` suite plus one CLI smoke run
- scoring or truth changes: `tests/evaluation/test_scoring.py` is mandatory
- workload shape change: round-trip validation is mandatory
- benchmark-only change: prefer benchmark-specific tests/commands instead of generic eval

Avoid:

- running unrelated full-repo suites without a reason
- skipping tests just because docs were also edited
- treating an old successful run as proof for a new code path

## Required Output

When validation is done, report:

```markdown
## 验证摘要
- 改动范围：
- 已运行：
- 结果：
- 未运行及原因：
- 需要用户知晓的风险：
```
