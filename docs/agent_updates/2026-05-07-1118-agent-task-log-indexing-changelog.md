# Agent Task Log Indexing

## 任务摘要

接收到的任务：用户同意把 agent changelog / discovery 维护规则收到当前仓库文档结构里，并要求把刚刚的 reasoning truth replay 更改也记录一层。

最终实现的结果：沿用现有 `docs/agent_updates/` 作为单次任务记录目录，明确 `docs/CHANGELOG.md` 作为实现总索引，新增 `docs/DISCOVERYLOG.md` 作为调研总索引，并把 `6386d56 Stabilize reasoning truth replay` 写入 `docs/CHANGELOG.md`。后续又补充本地提交规则：独立功能完成并通过对应验证后可以 commit，push 仍需用户明确要求。

## 前续实现工作

- `docs/agent_updates/2026-05-07-1057-reasoning-truth-pack-review-commit.md`
- 提交 `6386d56 Stabilize reasoning truth replay`

## 借鉴的调研成果

- 用户提供的 harness / changelog 规则草案。
- `AGENTS.md` 当前边界：只负责门禁、仓库地图和红线。
- `docs/README.md` 当前文档分层：`Canonical` / `Supplemental` / `Historical` / `Task Updates`。
- `.cursor/skills/update-docs/SKILL.md` 的边界要求：不要把同一套 workflow 复制进多个 active docs。

## 修改计划

1. 在 `AGENTS.md` 增加门禁级任务分类和索引维护要求。
2. 在 `docs/AGENT_WORKFLOW.md` 增加 `调研` / `实现` 分类、记录模板和验证记录规则。
3. 在 `docs/README.md` 标出 `docs/DISCOVERYLOG.md` 和 `Task Updates` 的索引关系。
4. 去重并维护 `docs/CHANGELOG.md`，补入刚才 reasoning truth replay 的实现索引。
5. 新增 `docs/DISCOVERYLOG.md`。
6. 同步 `.cursor/skills/review-diff/SKILL.md` 的收尾记录要求。
7. 补充本地提交规则，明确完成独立功能并验证后可以 commit。

## 修改的具体内容

- `AGENTS.md`
  - 增加“每次任务先判定为 `调研` 或 `实现`”的门禁要求。
  - 增加 `docs/DISCOVERYLOG.md` 入口。
- `docs/AGENT_WORKFLOW.md`
  - 新增“任务类型与记录”章节。
  - 明确调研正文、实现正文、索引条目和验证记录要求。
- `docs/README.md`
  - 在 canonical 表中增加 `docs/DISCOVERYLOG.md`。
  - 明确 `docs/agent_updates/` 与 `docs/CHANGELOG.md` / `docs/DISCOVERYLOG.md` 的关系。
- `docs/CHANGELOG.md`
  - 去掉重复的旧格式内容。
  - 增加 `2026-05-07` 的 reasoning truth replay 稳定化条目。
  - 增加本次 agent task log indexing 条目。
- `docs/DISCOVERYLOG.md`
  - 新增调研总索引文件和条目格式说明。
- `.cursor/skills/review-diff/SKILL.md`
  - 收尾 note 要求同步扩展为维护实现或调研索引。
- `AGENTS.md` / `docs/AGENT_WORKFLOW.md`
  - 本地提交规则从“只在用户明确要求时 commit”调整为“独立功能完成并验证后可以 commit”。
  - 远端 push、PR 或发布仍要求用户明确授权。

## 验证方式

- 核对 `AGENTS.md`、`docs/README.md`、`docs/AGENT_WORKFLOW.md`、`.cursor/skills/update-docs/SKILL.md` 的现有边界。
- 用 `rg` 检查新增 `DISCOVERYLOG` 引用。
- 用 `git diff --check` 检查 Markdown whitespace。

## 验证或测试结果

本次是文档流程修改，未做代码执行类验证。

## review-diff 结论

未发现新的文档边界问题。`AGENTS.md` 仍只承载门禁级规则，细则集中在 `docs/AGENT_WORKFLOW.md`；`docs/CHANGELOG.md` 已去重并补入刚刚的 reasoning truth replay 条目，`docs/DISCOVERYLOG.md` 作为调研索引单独存在。

用户随后补充的提交规则已沉淀到 `AGENTS.md` 和 `docs/AGENT_WORKFLOW.md`：完成一个独立功能并完成对应验证后可以本地提交；push 仍需显式授权。

## 剩余风险或未完成项

- 现有旧 `docs/agent_updates/` 文件不会自动回填到 `docs/CHANGELOG.md` 或 `docs/DISCOVERYLOG.md`，本轮只记录当前任务和刚刚提交的 reasoning truth replay。
- 后续如果希望更严格地区分小修和里程碑，可以再把 `docs/CHANGELOG.md` 的收录粒度细化成“所有实现任务”或“影响行为的实现任务”。

## 下一位接手人建议顺序

1. 先读 `AGENTS.md`、`docs/README.md`、`docs/AGENT_WORKFLOW.md`。
2. 如果是调研任务，结束时写 `docs/agent_updates/*-discovery.md` 并更新 `docs/DISCOVERYLOG.md`。
3. 如果是实现任务，结束时写 `docs/agent_updates/*-changelog.md` 或等价任务记录，并更新 `docs/CHANGELOG.md`。
4. 独立功能完成并验证后可以创建本地 commit；不要把根目录未跟踪截图纳入无关提交。
