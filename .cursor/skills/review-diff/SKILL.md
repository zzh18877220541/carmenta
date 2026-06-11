---
name: review-diff
description: >-
  Reviews the current change set after implementation is complete. Checks
  changed files for file length, module coupling, model simplicity, logic
  redundancy, and duplicate implementations. Use when finishing a feature,
  refactor, bug fix, or other code change and the user wants review of the
  current diff, recent edits, or changed files only. Does not expand to a
  repository-wide audit unless the user explicitly asks for a full codebase review.
---

# Change Review

Review only the current change set: the current diff, recently edited files, or files directly involved in the completed task.

Do not turn this into a repository-wide audit unless the user explicitly asks for full codebase review.

For this repository, after the review is complete and any important findings are fixed, write a concise task update note into `agent_log/updates/`.

When reporting findings, prioritize:

1. correctness and maintainability risks
2. structural issues worth fixing now
3. cleanup opportunities that are safe to defer

For every issue:

- cite the exact file and line range
- explain why it is a problem
- propose the smallest reasonable fix
- mark severity as **high**, **medium**, or **low**

---

## Review scope rules

- Review only files changed in the current task, diff, or recent edit set.
- If a dependency outside the changed files must be inspected to judge correctness or coupling, inspect it narrowly and only as supporting context.
- Do not scan the whole repository for unrelated problems.
- If no diff or changed-file list is available, infer the review scope from the files touched in the current task.

For this repository, known layering (when relevant): `core/` → `evaluation/` → `presentation/` (see `AGENTS.md` / `docs/ARCHITECTURE.md`).

---

## 1. File length

**Threshold**: single file should generally be **≤ 600 lines**.

Check each changed file:

- if the file exceeds the threshold, assess whether responsibilities can be split
- suggest concrete split points such as helper module, mixin, serializer, formatter, strategy, or utility extraction
- do not recommend splitting if the file is long but still cohesive and easy to navigate; explain why

Report:

- current line count
- whether split is recommended
- a practical split plan

---

## 2. Module coupling

For each changed module, check:

| Check | How to judge |
| --- | --- |
| **Import direction** | Whether dependencies violate project layering or create reverse dependency flow |
| **Interface boundary** | Whether the module exposes a narrow interface or leaks internals |
| **Replaceability** | Whether implementation can be swapped without changing callers |

Use code search / grep to inspect import chains around the changed modules.

When you find coupling issues:

- identify the concrete dependency path
- explain why it increases fragility
- propose a decoupling approach such as interface extraction, dependency inversion, callback injection, adapter, or moving ownership

If the project documents layering rules, enforce them.

---

## 3. Model simplicity

Review all changed **Pydantic models**, **dataclasses**, **TypedDicts**, and **NamedTuples**.

Check:

1. **Necessity**
   - Does this model overlap with an existing model?
   - If field overlap with an existing model is substantial, suggest merge, inheritance, or reuse.

2. **Minimality**
   - Does each field have a clear consumer?
   - Fields with no clear reader, validator, serializer, or downstream use should be questioned.

3. **Naming consistency**
   - Does the model name match project conventions?
   - Are field names aligned with existing terminology?

4. **Boundary fit**
   - Is the model defined in the right layer?
   - Is a transport/view model being mixed into core domain logic?

When reporting overlap:

- name the overlapping model
- summarize the overlap
- recommend reuse, inheritance, or consolidation

---

## 4. Redundant logic

Inspect changed functions/classes and their nearby callers for these patterns:

| Type | Pattern |
| --- | --- |
| **Dead code** | Unused functions, unreachable branches, `if False`, commented-out legacy code |
| **Repeated branching** | The same decision logic repeated in multiple places |
| **Pass-through layer** | Function only forwards parameters with no meaningful logic |
| **Compatibility shim** | Backward-compat code for old fields or old parameter names that may no longer have callers |

### Required action for redundancy findings

You must explicitly report redundancy findings to the user. Never silently remove or silently preserve them.

For each finding, provide:

- exact location (`file + line range`)
- redundancy type
- why it appears redundant
- one recommended action:
  - **Delete**
  - **Keep but mark deprecated**

Prefer **Delete** unless there is a demonstrated compatibility requirement.

---

## 5. Duplicate implementation

Check whether newly introduced logic duplicates an existing implementation.

Use at least these methods:

1. semantic search by behavior
2. grep for similar function/class names
3. inspect common utility and core locations

Pay special attention to shared utility areas such as:

- `utils/`
- `core/`
- shared output / IO helpers
- config / path loaders
- logging helpers
- i18n helpers
- checkpoint / persistence helpers

If you find an existing implementation with high functional similarity:

- identify the existing implementation
- compare responsibilities
- recommend reuse instead of reimplementation unless there is a clear reason not to

If similarity is partial, recommend extraction into a shared helper.

---

## Output format

Use this structure:

### Summary

- overall assessment of the current change
- top 3 risks or improvement areas

### Findings

For each finding:

- **Severity**: high / medium / low
- **Type**: file length / coupling / model / redundancy / duplication
- **Location**: `path:line-line`
- **Issue**
- **Why it matters**
- **Recommended fix**

### Suggested follow-ups

- concise list of the most worthwhile next edits

If there are no meaningful issues, say so explicitly and still mention what was checked.

---

## Required update note

After completing the review and applying any necessary fixes, create one markdown note in `agent_log/updates/` and update the appropriate task index:

- implementation tasks update `agent_log/changelog.md`
- discovery / research tasks update `agent_log/discovery.md`

If the task continues earlier work, the note must explicitly include:

- `## 承接关系`
- a link to the predecessor handoff / task note in `agent_log/updates/`
- one short explanation of what this note adds beyond the predecessor note

The note must also include a newcomer-ready handoff section such as:

- `## 下一位接手人建议顺序`

That section must tell the next agent at least:

- what to read first
- what command or validation to run first
- what remains unresolved
- which outputs or local changes should not be blindly trusted

Suggested filename pattern:

- implementation: `YYYY-MM-DD-HHMM-<short-task-slug>-changelog.md`
- discovery / research: `YYYY-MM-DD-HHMM-<short-task-slug>-discovery.md`

Include:

- task/request summary
- changed files
- key changes
- verification performed
- `review-diff` conclusion
- remaining risks or follow-ups
- predecessor handoff reference when applicable
- next-agent handoff guidance
