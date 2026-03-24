---
name: update-docs
description: Maintain MileTalk documentation boundaries and source-of-truth rules. Use when editing docs, moving or deleting docs, rewriting canonical docs, or syncing documentation after code, prompt, config, or workflow changes.
---

# MileTalk Documentation Editing

Use this skill whenever the task changes repository documentation.

Goal:

- make docs read like current source-of-truth documents
- avoid patch piles, duplicated workflow text, and stale references
- keep each document in the right layer with the right job

## Non-Negotiable First Step

Before editing any doc:

1. Read `AGENTS.md`.
2. Read `docs/README.md`.
3. Read `docs/AGENT_WORKFLOW.md`.
4. Identify the target doc's layer: `Canonical`, `Supplemental`, `Historical`, or `Task Updates`.
5. Read the code, tests, prompts, or configs that define the facts you are about to document.

If the task changes code and docs together, document the **final code behavior**, not the intended plan.

## Boundary Rules

| File / area | Owns | Must not absorb |
| --- | --- | --- |
| `AGENTS.md` | 门禁、仓库地图、最高优先级红线 | 详细 workflow、测试细则、skill 内部执行步骤 |
| `docs/AGENT_WORKFLOW.md` | 默认顺序、任务路由、联动检查 | skill 的具体操作清单、静态命令百科 |
| 仓库级 skills | 具体执行动作和决策步骤 | Canonical 工程事实的长期存档 |
| `docs/README.md` | 文档索引和分层规则 | 具体子系统事实、长篇操作说明 |
| `docs/TESTING_GUIDE.md` | 测试入口、命令、产物、调试参考 | 动态“这次该怎么测”的执行策略 |
| `docs/ARCHITECTURE.md` | 当前系统结构、主流程、状态边界、数据流 | 历史修复流水账、零散补丁说明 |
| `docs/EVALUATION_SYSTEM.md` | Reviewer 输出、正式 scoring、评测产物 | 与代码不一致的旧口径 |
| `docs/guides/` | 解释型补充 | 当前规则单源 |
| `docs/archive/` | 历史材料 | 当前行为规范 |
| `docs/agent_updates/` | 单次任务记录 | 长期 source of truth |

Two hard rules:

- workflow 只决定 **什么时候** 调用 skill；skill 自己负责 **怎么做**
- 静态参考文档只保留稳定事实；动态执行策略放在 workflow 或 skill

## How To Decide What To Edit

1. Determine the owner:
   - 当前规则或事实变更：改对应 `Canonical`
   - 解释背景或设计意图：改 `docs/guides/`
   - 历史回顾、审计、草案：放 `docs/archive/`
   - 本次任务记录：写 `docs/agent_updates/`

2. Determine the operation:
   - 文档在对的位置，但事实过时：更新
   - 文档内容在错的位置：迁移或重写
   - 文档既过时又没有现行职责：删除

3. Determine the rewrite depth:
   - 只是少量事实漂移：局部改
   - 结构职责已经漂移：整节重写
   - 旧骨架本身就是问题：整篇删除后重写

Do not preserve bad structure just because a few sentences are still true.

## Editing Rules

When rewriting docs:

- prefer fresh wording over layering more disclaimers on top of stale structure
- remove deleted file paths, dead commands, legacy terminology, and duplicate sections
- keep terminology consistent with code
- cite the current code path, not the historical one
- do not copy the same workflow into `AGENTS.md`, `docs/AGENT_WORKFLOW.md`, and a skill

For this repo, pay extra attention to:

- `scripts/run_eval.py` as the unified CLI entry
- `miletalk/configs/` as current configuration source
- `OutputManager` artifact names and locations
- `reviewer.py` + `scoring.py` + `output_manager.py` as the evaluation truth chain
- `prompts/zh/`, `prompts/en/`, and `miletalk/i18n.py` when LLM behavior wording changes

## Reference Cleanup Rules

If you rename, move, or delete docs:

1. update active references in `AGENTS.md`, `docs/README.md`, `docs/AGENT_WORKFLOW.md`, and other active docs
2. keep historical mentions only when they are clearly archival
3. do not leave active docs pointing at deleted files

If you delete a stale doc, also decide whether:

- its useful facts should be merged into a current `Canonical` doc
- it should be archived instead of deleted
- it has no lasting value and can disappear entirely

## Verification

For docs-only tasks, usually do **not** run broad repo tests.

Do:

1. verify documented paths, commands, and symbols against current code with targeted reads and `rg`
2. run `ReadLints` on the docs you edited
3. check that active cross-references still resolve
4. if the docs describe outputs or scoring behavior, verify against code and nearest tests

If the task changed code and docs together:

- finish code validation first
- then make sure docs describe the validated final behavior

## Common Failure Modes

Watch for these smells:

- `AGENTS.md` starts explaining workflow details
- `docs/AGENT_WORKFLOW.md` starts teaching a skill how to do its job
- `docs/TESTING_GUIDE.md` starts telling the agent which tests to choose for the current task
- `docs/README.md` starts carrying subsystem facts instead of indexing them
- `docs/ARCHITECTURE.md` becomes a patch log instead of a current system map
- `docs/EVALUATION_SYSTEM.md` describes reviewer/session stats but ignores formal case scoring
- the same rule appears in three different active docs

## Required Output

When you finish a doc task, summarize it like this:

```markdown
## 文档修改摘要
- 本次修改的文档角色：
- 已更新或删除的文件：
- 对齐到的代码事实：
- 清理掉的旧路径 / 冗余 / 错位内容：
- 已做验证：
- 剩余风险：
```
