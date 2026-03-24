# MileTalk Agent Workflow

本文只负责三件事：

- 默认工作顺序
- 任务路由
- 修改后的联动检查

边界说明：

- `AGENTS.md` 负责门禁、仓库地图和红线
- `docs/README.md` 负责文档索引和分层
- 仓库级 skills 负责具体执行动作

---

## 1. 默认工作流

默认按以下顺序执行：

1. 读 `AGENTS.md`
2. 读 `docs/README.md`
3. 执行 `./.cursor/skills/explore-codebase/SKILL.md`，完成接手扫描并输出“接手摘要”
4. 修改代码或其他事实源
5. 如果发生代码改动，执行 `./.cursor/skills/test-changes/SKILL.md`
6. 如果本次任务涉及文档，先执行 `./.cursor/skills/update-docs/SKILL.md`，再修改对应文档
7. 执行 `./.cursor/skills/review-diff/SKILL.md`
8. 修复发现的问题，必要时补跑最小验证
9. 把本次修改摘要写入 `docs/agent_updates/`
10. 只有在用户明确要求时，才创建 `git commit` 或推送远端

补充：

- 纯文档任务通常从第 6 步开始，但仍要核对文中的路径、命令、文件名与当前代码一致。
- 如果代码改动需要同步文档，应在代码验证后再执行 `update-docs` skill，保证文档描述的是最终行为。
- `review-diff` 看的是最终完整 diff，不是中间态。

---

## 2. Skills 在工作流中的位置

| 阶段 | 触发 skill | skill 负责什么 |
| --- | --- | --- |
| 接手新任务 | `./.cursor/skills/explore-codebase/SKILL.md` | 读取门禁与索引、识别相关模块、阅读最近代码和测试、输出接手摘要 |
| 文档修改 | `./.cursor/skills/update-docs/SKILL.md` | 识别文档层级和 source of truth，决定是更新、重写、迁移还是删除，并清理 active references |
| 代码改动后的验证 | `./.cursor/skills/test-changes/SKILL.md` | 根据本次改动选择最小有效验证集合，并执行 lints / tests / smoke 命令 |
| 收尾审查 | `./.cursor/skills/review-diff/SKILL.md` | 只审当前 diff，给出收尾问题并写入任务更新记录 |

工作流只决定**什么时候**调用 skill。
skill 自己负责**怎么做**。

---

## 3. 测试阶段的默认顺序

如果本次任务包含代码改动，默认按这个顺序验证：

1. 先看最近改动文件的诊断或 lints
2. 再跑与本次改动最贴近的 `pytest` 套件
3. 如果改动影响 CLI、workload、pipeline、presentation 或运行时接线，再补 `run_eval.py` 的 smoke 命令
4. 只有 benchmark 相关改动，才补 `benchmark-build`、`benchmark-replay` 或 `benchmark-audit`

具体命令清单看 `docs/TESTING_GUIDE.md`。
具体选择与执行动作交给 `./.cursor/skills/test-changes/SKILL.md`。

---

## 4. 任务路由表

| 任务域 | 先读代码 | 相关文档 | 最近测试 |
| --- | --- | --- | --- |
| CLI / workload / benchmark | `scripts/run_eval.py`, `miletalk/evaluation/workload_builder.py`, `miletalk/evaluation/scheduler.py`, `miletalk/evaluation/testcase_allocator.py`, `miletalk/evaluation/benchmark/` | `docs/ARCHITECTURE.md`, `docs/CONFIGURATION_GUIDE.md`, `docs/TESTING_GUIDE.md` | `tests/cli/`, `tests/evaluation/` |
| Pipeline 运行时 | `miletalk/evaluation/pipeline/orchestrator.py`, `session_runner.py`, `answer_capture.py`, `navigation_runtime.py` | `docs/ARCHITECTURE.md` | `tests/generateScript/`, `tests/evaluation/` |
| Screenwriter / 时间 / 位置规划 | `miletalk/evaluation/agents/screenwriter.py`, `location_planner.py`, `time_scheduler.py`, `benchmark/time_planner.py` | `docs/ARCHITECTURE.md`, `docs/PROMPT_ROUTING.md` | `tests/generateScript/`, `tests/evaluation/` |
| Reviewer / scoring / truth 解析 | `miletalk/evaluation/agents/reviewer.py`, `miletalk/evaluation/scoring.py`, `miletalk/evaluation/testchain/resolver.py`, `miletalk/core/answer_store.py` | `docs/EVALUATION_SYSTEM.md`, `docs/ARCHITECTURE.md` | `tests/evaluation/test_scoring.py` |
| Assistant / 协议接入 | `miletalk/assistants/`, `miletalk/assistants/interface.py`, `server_launcher.py`, `generic/adapter.py` | `docs/ASSISTANT_PROTOCOL.md`, `docs/CONFIGURATION_GUIDE.md`, `docs/ARCHITECTURE.md` | 对应 adapter / server 测试 |
| Core 模型 / 静态数据 / registry | `miletalk/core/models.py`, `miletalk/registry.py`, `data/*.yaml` | `docs/ARCHITECTURE.md`, `docs/CONFIGURATION_GUIDE.md` | 相关模型和 workload 测试 |
| 输出 / CLI / HTML 报告 | `miletalk/presentation/output_manager.py`, `html_report.py`, `workload_report.py`, `presentation/formatters/console.py` | `docs/EVALUATION_SYSTEM.md`, `docs/TESTING_GUIDE.md` | `tests/presentation/`, `tests/cli/` |
| 提示词 / i18n | `prompts/zh/`, `prompts/en/`, `miletalk/configs/paths.py`, `miletalk/i18n.py` | `docs/PROMPT_ROUTING.md`, `docs/CONFIGURATION_GUIDE.md` | 相关 prompt / agent 行为测试 |

---

## 5. 修改影响面检查

### 5.1 Presentation 联动

- 如果修改影响 CLI 输出、HTML 报告、workload 展示或 review/scoring 可视化，必须一起检查 `miletalk/presentation/`。
- 不能只改后端数据结构，不同步检查展示层。

### 5.2 Prompt 与 i18n 联动

- 任何影响 LLM 行为的改动，都要检查 `prompts/zh/` 与 `prompts/en/` 是否需要镜像更新。
- 新增面向 LLM 的硬编码字符串时，优先走 `miletalk/i18n.py` / `t()`。

### 5.3 Workload / 序列化兼容

- 如果修改 `scheduler.py`、`screenwriter.py`、`time_scheduler.py`、`location_planner.py` 或 `workload.py` 的产物结构，必须检查 workload 序列化兼容。
- 如果修改 `test_chains`、`primary_case_type`、binding payload 或 workload 序列化结构，必须联动检查 `miletalk/evaluation/workload.py`、`miletalk/evaluation/testchain/` 与对应 round-trip 测试。

### 5.4 评审体系联动

- 如果修改 reviewer、ground truth、expected action、case score 或聚合指标，必须一起检查 `miletalk/evaluation/agents/reviewer.py`、`miletalk/evaluation/scoring.py`、`miletalk/presentation/output_manager.py`、相关 Reviewer 提示词和 `docs/EVALUATION_SYSTEM.md`。

### 5.5 新 Agent / 新记忆类型

- 新 Agent：检查 `miletalk/assistants/`、`miletalk/configs/assistant.py`、`miletalk/configs/llm.py`、提示词与协议文档。
- 新记忆类型：至少检查 `data/`、`core/models.py`、`scheduler.py`、`screenwriter.py`、`answer_store.py`、`pipeline/answer_capture.py`、`reviewer.py`、`scoring.py`。

### 5.6 文档同步

- 代码事实变更后，文档同步前先执行 `./.cursor/skills/update-docs/SKILL.md`。
- 当前规则、架构和行为只更新对应 `Canonical` 文档。
- 只有在需要额外解释时，才同步 `docs/guides/`。
- 月度总结、审计、设计草案应进入 `docs/archive/`。

---

## 6. 文档分层提醒

- 当前规则和工程事实：更新 `docs/` 根目录里的 `Canonical` 文档
- 解释型补充：放进 `docs/guides/`
- 历史材料：放进 `docs/archive/`
- 单次任务记录：放进 `docs/agent_updates/`
