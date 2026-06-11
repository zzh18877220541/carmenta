# Docs system rewrite

## Task

重构文档体系，让 `docs/` 看起来像一次重新设计过的系统，而不是长期补丁叠加的结果。

## Changed files

### Canonical

- `AGENTS.md`
- `docs/README.md`
- `docs/AGENT_WORKFLOW.md`
- `docs/CHANGELOG.md`
- `docs/CONFIGURATION_GUIDE.md`
- `docs/TESTING_GUIDE.md`
- `.cursor/skills/explore-codebase/SKILL.md`

### New guides

- `docs/guides/MileTalk.md`
- `docs/guides/Evaluation.md`
- `docs/guides/BENCHMARK_WEEKDAY_TEMPLATE.md`

### New archive

- `docs/archive/changelog/CHANGELOG_2026_02.md`
- `docs/archive/audits/PROJECT_AUDIT_2026_03_12.md`
- `docs/archive/plans/2026-03-16-navigation-day-aware-refactor-design.md`

### Removed from old locations

- `docs/MileTalk.md`
- `docs/Evaluation.md`
- `docs/BENCHMARK_WEEKDAY_TEMPLATE.md`
- `docs/CHANGELOG_2026_02.md`
- `docs/PROJECT_AUDIT_2026_03_12.md`
- `docs/plans/2026-03-16-navigation-day-aware-refactor-design.md`
- `docs/agent_updates/CHANGELOG.md`
- `docs/agent_updates/CHANGELOG_2026_02.md`
- `docs/agent_updates/PROJECT_AUDIT_2026_03_12.md`

## Key changes

1. 把 `docs/` 根目录重新收束为 `Canonical` 文档入口，恢复 `docs/CHANGELOG.md` 为唯一变更总索引。
2. 新建 `docs/guides/`，把项目概览、评测解读、weekday-template 专题从权威层剥离成补充文档。
3. 新建 `docs/archive/`，把月度总结、审计和设计草案迁出 `docs/agent_updates/`，避免一个目录同时承担 changelog / audit / task note 三种角色。
4. 重写 `docs/CONFIGURATION_GUIDE.md` 和 `docs/TESTING_GUIDE.md`，统一到当前代码真实入口：`scripts/run_eval.py`、`miletalk/configs/`、`OutputManager` 产物。
5. 瘦身 `AGENTS.md`、`docs/AGENT_WORKFLOW.md` 和 `explore-codebase` skill，压掉重复流程说明，明确默认工作流为：
   - `explore -> code/facts -> lint/tests -> docs -> review-diff -> agent_updates -> optional commit`

## Verification

- `ReadLints`：`AGENTS.md`、`docs/`、`.cursor/skills/explore-codebase/SKILL.md` 无新增诊断。
- 路径清扫：对现行文档搜索旧位置与旧入口，未发现仍引用 `docs/MileTalk.md`、`docs/Evaluation.md`、`docs/BENCHMARK_WEEKDAY_TEMPLATE.md`、`docs/CHANGELOG_2026_02.md`、`docs/PROJECT_AUDIT_2026_03_12.md` 等旧路径。
- 旧术语清扫：现行文档中的 `run_pipeline.py` / `checkpoint` / `rewind` / `live-eval` 仅出现在“明确声明已废弃”的说明里，不再作为当前操作指南出现。
- 复用现有全量测试结果：已有终端中的 `python -m pytest tests/ -q --tb=no` 已完成，结果为 `59 failed, 171 passed, 1 warning in 39.15s`；失败集中在当前在途代码重构（topic manager / reporting 等），不是本次文档改动引入。

## review-diff conclusion

本次文档重构的主要目标已经达成：

- 入口层重复显著减少
- `docs/` 根目录的权威文档边界更清楚
- `guides` / `archive` / `agent_updates` 的职责已经拆开
- 最严重的过时命令、配置名和输出文件名已从现行说明中清掉

针对本次任务范围，没有发现必须继续修的新增正确性问题。

## Remaining risks

- `docs/plans/` 空目录仍然留在仓库里，因为本次只迁走了其中的文件；如果后续希望把 `docs/` 根目录进一步收干净，还需要额外清理这个空目录。
- 工作区中仍有多处与本次任务无关的代码改动和测试失败，后续收尾时需要单独处理。
