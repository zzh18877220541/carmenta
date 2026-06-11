# Docs boundary reset + scoring doc realignment

## Task summary

用户要求继续清理文档冗余，并明确分工边界：

- `AGENTS.md` 不再抢 `docs/AGENT_WORKFLOW.md` 的工作
- workflow 不再抢 skill 的具体执行步骤
- `docs/ARCHITECTURE.md` 整篇删除后重写
- 检查当前代码与 `docs/EVALUATION_SYSTEM.md` 是否对齐
- 删除过时的 `docs/KNOWN_ISSUES.md`
- 把“怎么选测试 / 怎么跑验证”的动态逻辑下沉为新的测试 skill

## Changed files

- `AGENTS.md`
- `docs/README.md`
- `docs/AGENT_WORKFLOW.md`
- `docs/TESTING_GUIDE.md`
- `docs/ARCHITECTURE.md`
- `docs/EVALUATION_SYSTEM.md`
- `docs/PROMPT_ROUTING.md`
- `.cursor/skills/test-changes/SKILL.md`
- deleted: `docs/KNOWN_ISSUES.md`

## Key changes

1. 重新切清入口边界
   - `AGENTS.md` 只保留门禁、地图、红线和下一步入口。
   - `docs/AGENT_WORKFLOW.md` 只保留默认顺序、任务路由、影响面检查与测试阶段顺序。
   - 新增 `./.cursor/skills/test-changes/SKILL.md` 承接“怎么选择和执行验证”的具体动作。

2. 静态化测试文档
   - `docs/TESTING_GUIDE.md` 改成纯参考手册，只列当前存在的 CLI 入口、pytest 套件、输出产物和调试命令。
   - 移除了“推荐验证顺序”“按改动类型选测试”这类动态执行指导。

3. 架构文档从头重写
   - `docs/ARCHITECTURE.md` 改写为当前代码真实架构：冻结 workload、build/eval 两阶段、runtime 状态、review/scoring 链路、assistant 边界与 prompt/stage 前缀的数据流。

4. 评分系统文档与代码重新对齐
   - 重新核对了 `reviewer.py`、`scoring.py`、`output_manager.py`、`orchestrator.py` 与 `tests/evaluation/test_scoring.py`。
   - `docs/EVALUATION_SYSTEM.md` 现在明确区分：
     - `reviews.json` 的 session 级 reviewer 统计
     - `scoring_report.json` 的正式 case 级 `C1-C7` 评分
   - 同步修正了 `save_review_results()`、`session_id >= 1`、`procedural_recall_explicit/implicit` 等当前实现细节。

5. 清理旧文档残留
   - 删除 `docs/KNOWN_ISSUES.md`。
   - 清掉 active docs 对该文件的引用。
   - 更新 `docs/PROMPT_ROUTING.md`，不再引用旧架构章节号。

## Verification performed

- `rg "KNOWN_ISSUES\\.md|docs/KNOWN_ISSUES"`：active docs 无残留引用，历史归档中保留旧路径说明。
- `rg "推荐验证顺序|按改动类型选测试" docs/`：确认这些动态指导已从静态测试文档移除。
- `pytest -q tests/evaluation/test_scoring.py` → `35 passed`
- `pytest -q tests/cli/test_run_eval_cli.py` → `11 passed`
- `ReadLints`：本次修改的文档和新 skill 无新增诊断。

## review-diff conclusion

- 本轮 diff 主要是文档和 skill 结构重切，没有发现需要继续返工的结构性问题。
- 代码与 `docs/EVALUATION_SYSTEM.md` 之前确实不对齐；现在文档已按当前实现重新校正。
- 这次 review 中唯一实际发现并修复的问题，是 `docs/README.md` 在写入过程中被重复追加，已清理为单份内容。

## Remaining risks / follow-ups

- 用户已明确要求忽略当前工作区中其他在途代码改动；本次没有碰那些文件，只把它们当作只读事实来校正文档。
- `docs/archive/` 下的历史材料仍可能提到已删除的旧文件路径；这些内容保留为历史快照，不应再当作现行规则。
