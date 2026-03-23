---
name: explore-codebase
description: Explore the `agent_memory_evaluation` repository before a new agent starts work. Use when taking over an existing task in this repo, onboarding to the codebase, continuing unfinished work, or when `AGENTS.md` asks for a repository handoff scan. Reads `AGENTS.md` first, then `docs/README.md` and `docs/AGENT_WORKFLOW.md`, checks local git and TODO context, maps the relevant architecture slices, inspects related docs/tests, and produces a short handoff brief before editing.
---

# MileTalk Repo Handoff Exploration

Use this skill when a new agent starts working in this repository. The goal is not generic repo sightseeing. The goal is to become safe and productive on the current task before making changes.

## Non-Negotiable First Step

1. Read `AGENTS.md` fully before any implementation, refactor, review, or debugging work.
2. Read `docs/README.md` to find the canonical document for the topic you are about to touch.
3. Read `docs/AGENT_WORKFLOW.md` immediately after `AGENTS.md` to load the detailed workflow, routing table, and validation rules.
4. Treat `AGENTS.md` as the compact repo map, `docs/README.md` as the docs source-of-truth index, and `docs/AGENT_WORKFLOW.md` as the detailed execution guide.
5. Do not start editing until you have finished the handoff scan below and written a short handoff brief.

## Handoff Checklist

Copy this and track progress:

```text
Repo handoff checklist
- [ ] Read `AGENTS.md`
- [ ] Read `docs/README.md`
- [ ] Read `docs/AGENT_WORKFLOW.md`
- [ ] Inspect the current user request and any open/recent files
- [ ] Inspect local git state and identify unrelated dirty files
- [ ] Read `TODO/TODO.md`
- [ ] Identify the subsystem(s) touched by the task
- [ ] Read the relevant docs and prompts for those subsystems
- [ ] Read the key code entrypoints and ownership files
- [ ] Read the closest tests that define expected behavior
- [ ] Write a handoff brief before editing
```

## Required Workflow

### 1. Ground yourself in the current task

Read:
- the user's latest request
- any attached, open, or recently viewed files
- `TODO/TODO.md`
- local git state and diff summary when relevant

Goal:
- understand what the user wants now
- separate task-relevant dirty files from unrelated local changes
- avoid disturbing work you did not make

### 2. Load the repo map and workflow docs

Extract at least:
- from `AGENTS.md`: the top-level directory map, key entrypoints, and the highest-priority warnings
- from `docs/README.md`: which document is canonical for the topic you are touching, and which files are only supplemental or historical
- from `docs/AGENT_WORKFLOW.md`: task routing, impact checklist, validation entrypoints, and mandatory skill workflow
- from `docs/ARCHITECTURE.md` when relevant: the three-stage workload flow, testchain, answer capture, reviewer, scoring, and assistant boundaries

### 3. Map the task to concrete modules

Start with this routing table, then verify by reading code:

| Task area | Start here |
| --- | --- |
| CLI / workload generation | `scripts/run_eval.py`, `miletalk/evaluation/workload_builder.py`, `miletalk/evaluation/scheduler.py`, `miletalk/evaluation/testcase_allocator.py` |
| Pipeline runtime | `miletalk/evaluation/pipeline/orchestrator.py`, `miletalk/evaluation/pipeline/session_runner.py`, `miletalk/evaluation/pipeline/answer_capture.py`, `miletalk/evaluation/pipeline/navigation_runtime.py` |
| Screenwriter / script generation | `miletalk/evaluation/agents/screenwriter.py`, `miletalk/evaluation/agents/location_planner.py`, `miletalk/evaluation/benchmark/time_planner.py` |
| Reviewer / scoring / truth resolution | `miletalk/evaluation/agents/reviewer.py`, `miletalk/evaluation/scoring.py`, `miletalk/core/answer_store.py`, `miletalk/evaluation/testchain/resolver.py` |
| Benchmark | `miletalk/evaluation/benchmark/`, `data/benchmark/` |
| Assistants / adapters | `miletalk/assistants/`, `miletalk/assistants/interface.py`, `miletalk/assistants/server_launcher.py` |
| Core models / registry / static data | `miletalk/core/models.py`, `miletalk/resgistry.py`, `data/*.yaml` |
| Reports / CLI / HTML output | `miletalk/presentation/output_manager.py`, `miletalk/presentation/html_report.py`, `miletalk/presentation/workload_report.py`, `miletalk/presentation/formatters/console.py` |
| Prompts / i18n | `prompts/zh/`, `prompts/en/`, `miletalk/configs/paths.py`, `miletalk/i18n.py` |
| Replay / checkpoints | `miletalk/utils/checkpoint.py`, `miletalk/utils/memory_tracker.py`, `miletalk/utils/rewind.py`, `miletalk/utils/pipeline_controller.py` |

### 4. Read the closest tests before changing behavior

Before editing logic, inspect tests nearest to the affected area.

Prioritize:
- `tests/evaluation/`
- `tests/generateScript/`
- any test named in `docs/AGENT_WORKFLOW.md` or located next to the relevant subsystem

Use tests to infer:
- lifecycle ordering
- serialized shape
- workload and checkpoint compatibility
- expected reviewer and scoring behavior

### 5. Expand only where the task needs depth

Always do the fixed handoff scan above. Then deepen the exploration only in the affected slice:

- prompt changes: inspect both `prompts/zh/` and `prompts/en/`
- model or workload schema changes: inspect `workload.py`, checkpoint persistence, and matching tests
- reviewer or scoring changes: inspect reviewer, scoring, presentation aggregation, and evaluation docs together
- CLI or HTML changes: inspect all affected `presentation/` files together
- assistant protocol changes: inspect adapters, server launcher, protocol docs, and replay/import-export compatibility

### 6. Write a handoff brief before editing

Before the first edit, send a brief summary covering:
- current task understanding
- relevant architecture slice
- files most likely to change
- local dirty-state cautions
- tests and docs you will use to validate the change

Keep it short but concrete.

## Repo-Specific Rules To Remember

- `AGENTS.md` is mandatory first reading for this repo.
- `docs/README.md` is the docs source-of-truth index for this repo.
- `docs/AGENT_WORKFLOW.md` is the detailed companion guide for this skill.
- This repo is evaluation-framework-heavy. Decide whether the task belongs to `core/`, `evaluation/`, `assistants/`, or `presentation/` before editing.
- Changes often require synchronized updates across code, prompts, tests, docs, and reports.
- If behavior touches CLI, HTML, or report output, inspect `presentation/` files together.
- If prompt or user-visible LLM behavior changes, check prompt mirrors and `i18n`.
- If data models or workload or testcase structures change, verify serialization and replay or checkpoint compatibility.
- Prefer workload, binding, and testchain evidence over assumptions. Many behaviors are driven by frozen workload data and explicit bindings.
- Respect dirty working tree boundaries. Never revert unrelated user changes.
- After the implementation is complete, run the project `review-diff` skill before ending the turn.

## Expected Output

Use a short handoff brief like this:

```markdown
## 接手摘要
- 当前任务：
- 相关模块：
- 已确认约束：
- 需要避开的本地改动：
- 下一步要读或改的文件：
- 之后要跑的验证：
```
