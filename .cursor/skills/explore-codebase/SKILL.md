---
name: explore-codebase
description: Explore the `agent_memory_evaluation` repository before a new agent starts work. Use when taking over an existing task in this repo, onboarding to the codebase, continuing unfinished work, or when `AGENTS.md` asks for a repository handoff scan. Reads `AGENTS.md` first, then `docs/README.md` and `docs/AGENT_WORKFLOW.md`, checks local git and TODO context, maps the relevant architecture slices, inspects related docs/tests, and produces a short handoff brief before editing.
---

# MileTalk Repo Handoff Exploration

Use this skill when a new agent starts working in this repository.

The goal is not generic repo sightseeing.
The goal is to become safe and productive on the current task before making changes.

## Non-Negotiable First Step

1. Read `AGENTS.md` fully before any implementation, refactor, review, or debugging work.
2. Read `docs/README.md` to find the canonical document for the topic you are about to touch.
3. Read `docs/AGENT_WORKFLOW.md` immediately after `AGENTS.md` to load the default work order, routing table, impact checklist, and validation rules.
4. Treat `AGENTS.md` as the compact repo map, `docs/README.md` as the docs index, and `docs/AGENT_WORKFLOW.md` as the single detailed workflow source.
5. Use this skill as an execution checklist after reading those three documents; do not restate their policy text in long form.
6. Do not start editing until you have finished the handoff scan below and written a short handoff brief.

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
- [ ] Read the latest relevant `docs/agent_updates/` handoff/note for this task
- [ ] Identify which predecessor handoff or task note this work continues from
- [ ] Identify the subsystem(s) touched by the task using `docs/AGENT_WORKFLOW.md`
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
- the latest relevant `docs/agent_updates/` handoff note(s) when this task is a continuation
- local git state and diff summary when relevant

Goal:
- understand what the user wants now
- identify what earlier handoff / task note this task builds on
- separate task-relevant dirty files from unrelated local changes
- avoid disturbing work you did not make

### 2. Load the repo map and workflow docs

Extract at least:
- from `AGENTS.md`: the top-level directory map and highest-priority red lines
- from `docs/README.md`: which document is canonical for the topic you are touching
- from `docs/AGENT_WORKFLOW.md`: the default work order, task routing, impact checklist, and validation entrypoints
- from `docs/ARCHITECTURE.md` when relevant: the build -> eval flow, testchain, answer capture, reviewer, scoring, and assistant boundaries

### 3. Map the task to concrete modules

Use the routing table in `docs/AGENT_WORKFLOW.md` as your first cut.
Then verify by reading the actual code entrypoints and nearby tests.

### 4. Read the closest tests before changing behavior

Before editing logic, inspect tests nearest to the affected area.

Prioritize:
- `tests/evaluation/`
- `tests/generateScript/`
- any test named in `docs/AGENT_WORKFLOW.md` or located next to the relevant subsystem

Use tests to infer:
- lifecycle ordering
- serialized shape
- workload compatibility
- expected reviewer and scoring behavior

### 5. Expand only where the task needs depth

Always do the fixed handoff scan above.
Then deepen the exploration only in the affected slice:

- prompt changes: inspect both `prompts/zh/` and `prompts/en/`
- model or workload schema changes: inspect `workload.py`, matching tests, and affected canonical docs
- reviewer or scoring changes: inspect reviewer, scoring, presentation aggregation, and evaluation docs together
- CLI or HTML changes: inspect all affected `presentation/` files together
- assistant protocol changes: inspect adapters, server launcher, protocol docs, and import/export compatibility

### 6. Write a handoff brief before editing

Before the first edit, send a brief summary covering:
- predecessor handoff / task note chain, if any
- current task understanding
- relevant architecture slice
- files most likely to change
- local dirty-state cautions
- tests and docs you will use to validate the change

Keep it short but concrete.

## Expected Output

Use a short handoff brief like this:

```markdown
## 接手摘要
- 前序 handoff：
- 当前任务：
- 相关模块：
- 已确认约束：
- 需要避开的本地改动：
- 下一步要读或改的文件：
- 之后要跑的验证：
```
