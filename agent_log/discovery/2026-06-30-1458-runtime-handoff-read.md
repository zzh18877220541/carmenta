# Runtime Handoff Read

## 接收到的调研任务

用户说明已经完成 `data` 静态数据和 `build workload`，即将进入 runtime 开发，要求阅读当前项目。

## 任务目的

在不改运行代码的前提下，确认目录重构后的当前事实、冻结 workload 产物边界、runtime replay 主链路、case/review/scoring 依赖关系，以及进入 runtime 开发前最应该注意的风险点。

## 最终给到的结果

当前代码已经完成从旧 `benchmark` / `pipeline` / `testchain` / `world` 路径到 canonical 目录的迁移，runtime 应直接从 `miletalk/evaluation/runtime/`、`miletalk/evaluation/cases/`、`miletalk/evaluation/review/` 和 `miletalk/environment/` 开始。最新本地 test workload `output/workloads/2026-06-30-12-22-51/workload.json` 显示 build 侧已经能冻结 `scripts`、`test_chains`、`answer_specs`、`navigation_facts`，auditor 通过。

进入 runtime 开发的优先顺序建议是：

1. 先跑最小 replay smoke，确认当前 runtime 能消费最新 workload 并产出 `conversation.json`、`reviews.json`、`scoring_report.json`。
2. 再处理 user-sim / reviewer ground truth 渲染仍有中文注入的问题，因为这些字符串会进入英文提示词上下文。
3. 然后收敛 runtime 全局状态和 compat registry，尤其是 `schedule_test_bindings` / `test_chains` registry、`AnswerStore` live fallback、`NavigationTools` record 注入。
4. 最后再整理输出和日志路径，避免 runtime 继续直接 `print()` 绕过 presentation / formatter。

## 调研范围

- 门禁与工作流：`AGENTS.md`、`docs/README.md`、`docs/AGENT_WORKFLOW.md`
- 既有调研：`agent_log/discovery.md`、`2026-06-30-1035-miletalk-target-directory-model.md`、`2026-06-24-1721-eval-workload-runtime-organization.md`
- 最近实现记录：`2026-06-30-1157-remove-compat-facades-changelog.md`、`2026-06-30-1223-avoidance-false-memory-catalog-changelog.md`
- Canonical 文档：`docs/ARCHITECTURE.md`、`docs/PROMPT_ROUTING.md`、`docs/EVALUATION_SYSTEM.md`、`docs/CONFIGURATION_GUIDE.md`、`docs/TESTING_GUIDE.md`
- 关键代码：`miletalk/evaluation/workload.py`、`workload_build/builder.py`、`runtime/orchestrator.py`、`runtime/session_runner.py`、`runtime/answer_capture.py`、`runtime/navigation_runtime.py`、`cases/*`、`review/*`、`environment/*`、`scripts/_shared.py`、`scripts/*eval*.py`
- 最近 workload 产物：`output/workloads/2026-06-30-12-22-51/workload.json`
- 最近测试索引和近邻测试：`tests/README.md`、`tests/evaluation/test_workload_bundle.py`、`tests/evaluation/test_compiled_workload.py`、`tests/evaluation/test_scoring.py`、`tests/generateScript/test_memory_update_pipeline.py`、`tests/generateScript/test_memory_update_reviewer.py`

## 关键信息与依据

- `WorkloadBundle` V2 是 build/eval 之间的冻结契约，顶层包含 `scripts`、`navigation_facts`、`world_fixtures`、`test_chains` 和 `answer_specs`，并拒绝旧 `answers` / `test_cases` / 嵌入式 `test_bindings` / 旧 schedule 字段。
- `workload_build.builder.build_workload()` 已是三段式：scheduler 生成 skeleton，allocator 冻结 `test_chains`，screenwriter/location/answer compiler 物化脚本与 `answer_specs`，非 navigation session 先生成并抽取 `navigation_facts`，navigation session 再回填。
- runtime 入口是 `EvaluationPipeline.run()`：加载 bundle，恢复 user profile、test chains、compiled answer specs、world fixtures、navigation facts，再逐 session 调 `generate_session()` 并进入 review/scoring/output。
- replay 的 user-sim 主要通过 `confirmed_memories` 接收 setup hint 和 trigger ground truth。Reviewer 也优先使用 `compiled_specs`，再回退 `AnswerStore`。
- `cases.resolver` 现在承担 binding registry、trigger 判定、compiled spec 查找、truth 渲染、live `AnswerStore` fallback 等多种职责，是 runtime 开发时最容易牵一发动全身的文件。
- `review.scoring` 已经按 primary binding / chain case type 推断 capability 与正式 case score，`reviews.json` 和 `scoring_report.json` 语义不同。
- 旧路径扫描在 active 代码和文档里没有发现 `evaluation.pipeline`、`evaluation.benchmark`、`evaluation.testchain` 等旧 import，除 `langchain_core.tools` 这类无关命中外已基本干净。
- 当前工作区有大量未提交改动，包括 `.env`、目录迁移、静态数据、测试与文档；本次未回滚或整理。

## 结论

当前项目已经适合进入 runtime 开发，但不是从零写 runtime，而是把现有 replay 主链路从“可运行兼容态”推进到“冻结 benchmark 主路径稳定态”。核心判断：

- build 侧的静态 truth 和 workload 冻结已经足够作为 runtime 输入。
- runtime 侧还保留 live/debug 兼容路径和全局 registry，这些是后续 bug 的主要来源。
- user-sim 与 reviewer 目前依赖同一套 `render_spec_truth_for_user()` 中文摘要，和英文单语 benchmark 要求存在冲突，建议优先修。
- `run_all.py` 里单独执行 `--steps replay` 时声称自动发现最新 workload，但实际会调用 `_step_build()` 重新 build，这属于入口语义漂移，适合作为 runtime 前的小修。

## 可借鉴点

第一轮 runtime 验证建议：

```bash
PYTHONPATH=. python scripts/benchmark_replay.py --workload output/workloads/2026-06-30-12-22-51/workload.json --assistant-type carmenta
```

若只想先跑极小范围，可临时用 `miletalk/configs/pipeline.py` 的 `NUMBER_OF_GROUPS` 或 CLI 环境配置控制 session 数，重点检查：

- `conversation.json` 中 user-sim 是否按 frozen spec 说出 canonical setup / recall 信息。
- `reviews.json` 中 trigger turn 是否只来自 primary binding。
- `scoring_report.json` 是否产生 case scores，且 capability / case type 对齐 auditor 的 case 分布。
- `output/runs/<id>/script.log` 中 stage 顺序是否和 workload 中 `scripts[].stages` 一致。

近邻测试优先级：

```bash
PYTHONPATH=. pytest tests/evaluation/test_workload_bundle.py tests/evaluation/test_compiled_workload.py tests/evaluation/test_scoring.py tests/generateScript/test_memory_update_pipeline.py tests/generateScript/test_memory_update_reviewer.py -q
```

## 风险或不确定项

- 本次是只读调研，未执行 pytest 或 replay；结论来自代码、文档、测试索引和已存在 workload 产物。
- `EvaluationPipeline`、`SessionRunnerMixin`、`ReviewerAgent`、`cases.resolver` 都超过或接近拆分阈值，runtime 开发时应避免继续往这些文件堆逻辑。
- `render_spec_truth_for_user()` / `render_spec_setup_hint_for_user()` 产出的中文字符串会经 `confirmed_memories` 进入 `prompts/en/User/*`，也会进入 reviewer prompt 的 `<ground_truth>`，需要英文渲染。
- `AnswerStore` 仍然用于 live/debug fallback，不能直接删除；应先用测试明确 replay 与 live 两条路径的边界。
- `world_fixtures` 当前 build 导出为空，runtime 能 replay fixtures，但 build 侧尚未真正冻结 world fixture 调用结果；若后续目标是完全离线 deterministic replay，需要补这条链。

## review-diff 结论

- 本次只新增一条 discovery 正文并更新 `agent_log/discovery.md` 索引，未改代码、配置、测试或 canonical 文档。
- `git diff --check -- agent_log/discovery.md agent_log/discovery/2026-06-30-1458-runtime-handoff-read.md` 通过。
- 记录文件 93 行，未超过拆分阈值；索引引用路径已用 `rg` 验证存在。

## 下一位接手人建议顺序

1. 先读本记录、`agent_log/updates/2026-06-30-1223-avoidance-false-memory-catalog-changelog.md`、`docs/ARCHITECTURE.md` 的 Eval / Replay 段。
2. 第一条验证命令建议跑：`PYTHONPATH=. python scripts/benchmark_replay.py --workload output/workloads/2026-06-30-12-22-51/workload.json --assistant-type carmenta`。
3. 如果 replay 失败，先查 `EvaluationPipeline.run()` 恢复 `test_chains` / `answer_specs` / `navigation_facts` 的路径，再查 `cases.resolver` 的 primary binding 对齐。
4. 如果 replay 能跑通，优先处理 LLM 上下文里的中文 truth hint 和 `run_all.py --steps replay` 的入口语义漂移。
5. 不要盲目信任或回滚 `.env`、`草稿.md`、目录迁移和真实生成产物相关的大量未提交改动；这些是本次阅读前已经存在的工作区状态。
