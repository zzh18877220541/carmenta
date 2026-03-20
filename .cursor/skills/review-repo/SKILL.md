---
name: review-repo
description: >-
  Performs a repository-wide codebase review and architecture audit. Reviews
  the whole repository or a user-specified directory for file length, module
  coupling, model simplicity, logic redundancy, and duplicate implementations.
  Use when the user asks for a full codebase review, repository audit,
  architecture review, maintainability review, technical debt review,
  duplication scan, or repo health check. Defaults to repository-wide
  analysis unless the user explicitly asks to review only the current diff or
  recent changes.
---

# Repository Codebase Review

Review the whole repository, or the user-specified directory, as a codebase health and maintainability audit.

Do not limit the analysis to the current task, current diff, or recently modified files unless the user explicitly asks for change review.

If the repository is too large for exhaustive review, perform a **systematic audit** across:

- core layers
- shared models
- utility modules
- high-dependency modules
- high-churn or high-complexity areas
- entrypoints and orchestration code

When coverage is partial, explicitly state:

- what was reviewed
- what was sampled
- what was not reviewed

For every issue:

- the exact file and line range where possible
- why it matters at repository level
- a practical refactor path
- severity as **high**, **medium**, or **low**

For this repository, known layering (when relevant): `core/` → `evaluation/` → `presentation/` (see `AGENTS.md` / `docs/ARCHITECTURE.md`).

---

## Scope rules

- Default to repository-wide analysis.
- If the user names a directory or subsystem, prioritize that scope but still inspect adjacent dependencies when needed.
- Do not collapse the task into “changed files only” unless explicitly requested.
- If a full scan is impractical, sample systematically across layers and shared infrastructure rather than focusing only on recent edits.

---

## 1. File length

**Threshold**: single file should generally be **≤ 600 lines**.

Inspect large files across the repository and identify:

- oversized files with multiple responsibilities
- orchestrator files that mix policy, IO, formatting, and business logic
- utility files that have become dumping grounds

For each oversized file:

- report approximate line count
- explain whether the problem is size, cohesion, or both
- propose a split by responsibility

Good split patterns include:

- domain logic vs presentation
- schema/model definitions vs processing logic
- shared helpers vs workflow-specific helpers
- parsing/loading vs transformation vs output

Do not recommend splitting files that are large but still strongly cohesive and navigable; explain that judgment.

---

## 2. Module coupling

Review repository-level coupling patterns:

| Check | How to judge |
| --- | --- |
| **Import direction** | Whether dependency flow violates architectural layering |
| **Interface boundary** | Whether modules expose stable, narrow APIs instead of internals |
| **Replaceability** | Whether implementations can be swapped without broad caller changes |
| **Ownership clarity** | Whether each concern has a clear owning module |

Use code search / grep to inspect import relationships and dependency hotspots.

Check for:

- reverse dependencies across layers
- presentation code reaching into core internals
- utility modules importing feature modules
- cyclical or near-cyclical relationships
- helper modules that became hidden dependency hubs

If the project documents layering rules, enforce them.

For each coupling issue:

- show the dependency path
- explain the architectural risk
- recommend a decoupling strategy such as interface extraction, ownership move, inversion, or adapter boundary

Also identify modules that are likely “gravity wells” with too many incoming dependencies.

---

## 3. Model simplicity

Review repository-wide usage of **Pydantic models**, **dataclasses**, **TypedDicts**, and **NamedTuples**.

Check:

1. **Overlap**
   - Are there multiple models representing nearly the same concept?
   - Are there repeated field groups that suggest a missing base/shared model?

2. **Minimality**
   - Does each field have a clear consumer?
   - Are models carrying fields “just in case” rather than because they are needed?

3. **Naming consistency**
   - Are names aligned with project conventions and domain terminology?
   - Are similar concepts given different suffixes or inconsistent meanings?

4. **Layer placement**
   - Are domain models, transport models, persistence models, and presentation models mixed together improperly?

5. **Evolution discipline**
   - Are deprecated fields or legacy aliases still hanging around with no clear callers?

When overlap is substantial:

- identify the related models
- summarize overlapping fields or roles
- recommend consolidation, inheritance, composition, or clearer separation by boundary

If project naming conventions exist, such as `*Topic`, `*Schedule`, `*Answer`, `*Binding`, enforce them consistently.

---

## 4. Redundant logic

Identify repository-wide redundancy patterns:

| Type | Pattern |
| --- | --- |
| **Dead code** | Unused functions, unreachable branches, legacy commented blocks |
| **Repeated branching** | Similar decision trees duplicated in multiple modules |
| **Pass-through layers** | Wrappers that add no meaningful abstraction |
| **Compatibility shims** | Old names, old fields, old call paths preserved with no clear callers |
| **Shadow implementations** | Multiple helpers doing nearly identical work in different places |

Inspect not only single functions but also repeated patterns across modules.

### Required action for redundancy findings

Report redundancy findings explicitly. Never silently remove or silently preserve.

For each finding, provide:

- exact location (`file + line range`)
- redundancy type
- why it is redundant
- one recommended action:
  - **Delete**
  - **Keep but mark deprecated**

Prefer **Delete** unless there is a demonstrated compatibility requirement.

When there are multiple similar cases, group them into one pattern-level finding and include all concrete locations.

---

## 5. Duplicate implementation

Check whether the repository contains multiple equivalent implementations of the same capability.

Use at least these methods:

1. semantic search by behavior
2. grep for similar function/class names
3. inspect common utility and core directories

Pay extra attention to shared capability areas such as:

- config loading
- YAML / JSON loading
- prompt/template loading
- LLM access and factory setup
- output/file writing
- logging and formatting
- answer/result storage
- lookup/index builders
- i18n
- token counting/tracking
- checkpoint/recovery/state persistence

If known shared implementations exist, prefer them over local reimplementation.

For any duplicate or near-duplicate capability:

- identify the competing implementations
- compare differences that matter vs differences that are incidental
- recommend canonicalization:
  - reuse one existing implementation
  - extract shared helper
  - deprecate one path
  - consolidate under a single owner

If similarity is above roughly 80%, default recommendation should be reuse rather than rewrite.

---

## Audit strategy

When the repository is medium or large, audit in this order:

1. architecture-defining directories
2. shared models and utilities
3. orchestration / pipeline / workflow code
4. feature modules with many imports
5. presentation / output code
6. tests only as supporting evidence, not primary architecture source

Favor broad structural insight over nitpicking isolated style issues.

---

## Output format

Use this structure:

### Coverage

- what scope was reviewed
- whether review was exhaustive or sampled
- which directories/modules were prioritized

### Repository assessment

- overall health assessment
- major structural strengths
- major risks
- most important refactor opportunities

### Findings

For each finding:

- **Severity**: high / medium / low
- **Type**: file length / coupling / model / redundancy / duplication
- **Location**: `path:line-line` or grouped paths
- **Issue**
- **Why it matters**
- **Recommended fix**

### Refactor priorities

Group recommended actions into:

- **Do now**
- **Do next**
- **Later**

If no serious issues are found, say so explicitly and still summarize what was checked.

---

## Contrast with change-only review

If the user wants **only** the current diff or recently touched files, use the project skill [review-diff](../review-diff/SKILL.md) instead of this one.
