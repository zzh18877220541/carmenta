# Phase 5 review-diff + fix: config shim 迁移 + registry 拼写修复 + 文档同步 + 死代码清理

## Task

Review-diff for commit `7545844` (Phase 5), followed by fixing all discovered issues.

## Changed files

**Phase 5 原始变更 (47 files)**:
- `miletalk/resgistry.py` → `miletalk/registry.py` (rename)
- `miletalk/config.py` (deleted — backward-compat shim)
- 30+ modules: `miletalk.config` → `miletalk.configs` / `miletalk.resgistry` → `miletalk.registry`
- 6 docs/skills: path & wording updates

**本次修复 (5 files)**:
- `scripts/run_eval.py` — 移除 `_run_pipeline()` 中 9 个死 kwargs 和 3 个死参数，清理 `_save_run_manifest` 的 `checkpoint_parent`
- `miletalk/configs/pipeline.py` — 删除整个 "Live-eval 配置" 块和 3 个无人消费的固定配置（共 ~30 行死代码）
- `miletalk/configs/__init__.py` — 同步移除 12 个已删除符号的导出
- `docs/AGENT_WORKFLOW.md` — 删除 checkpoint/replay 行、live-eval 命令行、checkpoint 引用
- `.cursor/skills/explore-codebase/SKILL.md` — 删除 checkpoint 文件行

## Key changes

1. **[HIGH fix]** `_run_pipeline()` 不再向 `generate_pipeline()` 传递 `memory_ratio`、`navigation_ratio`、`insert_range`、`topic_counts`、`checkpoint_*`、`rewind_target`、`workload_only` — 修复了 eval/batch-eval/benchmark-replay 子命令的运行时 TypeError
2. **[MEDIUM fix]** 文档和 skill 中引用已删除 checkpoint/replay 文件的过时条目已移除
3. **[LOW fix]** 删除 12 个无人消费的 pipeline 配置值及其导出

## Verification

- `rg` 确认 `.py` 文件中零残留已删除符号
- `python -c "from miletalk.configs import ..."` 全量验证通过
- `pytest tests/evaluation/ tests/cli/ tests/core/test_prompt_contracts.py` — 74 passed, 0 failed

## review-diff conclusion

Phase 5 迁移本身干净完整；本次追加修复消除了遗留的运行时崩溃和死代码。

## Remaining risks

- Pre-existing: `miletalk/registry.py` imports `miletalk.evaluation.benchmark.compilation_spec` — 层反转（root → evaluation），非本次引入。
