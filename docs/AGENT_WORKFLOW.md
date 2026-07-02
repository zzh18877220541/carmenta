# MileTalk Agent Workflow

本文只负责四件事：

- 默认工作顺序
- 任务路由
- 修改后的联动检查
- 任务记录与索引规则

边界说明：

- `AGENTS.md` 负责门禁、仓库地图和红线
- `docs/README.md` 负责文档索引和分层
- 仓库级 skills 负责具体执行动作

---

## 1. 默认工作流

默认按以下顺序执行：

1. 读 `AGENTS.md`
2. 读 `docs/README.md`
3. 先判断当前任务属于 `调研` 还是 `实现`
4. 执行 `./.cursor/skills/explore-codebase/SKILL.md`，完成接手扫描并输出“接手摘要”
5. 修改代码、文档或其他事实源
6. 如果发生代码改动，执行 `./.cursor/skills/test-changes/SKILL.md`
7. 如果本次任务涉及文档，先执行 `./.cursor/skills/update-docs/SKILL.md`，再修改对应文档
8. 执行 `./.cursor/skills/review-diff/SKILL.md`
9. 修复发现的问题，必要时补跑最小验证
10. 按任务类型把本次记录写入 `agent_log/updates/`，并维护 `agent_log/changelog.md` 或 `agent_log/discovery.md`
11. 如果本次完成了一个独立功能并通过对应验证，可以创建本地 `git commit`；推送远端仍需用户明确要求

补充：

- 纯文档任务通常从第 6 步开始，但仍要核对文中的路径、命令、文件名与当前代码一致。
- 如果代码改动需要同步文档，应在代码验证后再执行 `update-docs` skill，保证文档描述的是最终行为。
- `review-diff` 看的是最终完整 diff，不是中间态。
- 一个 commit 应对应一个已经验证过的独立功能、修复或文档规则变更；未完成的探索、临时 probe、未验证大改不应混入提交。
- `git push`、创建 PR 或发布远端变更仍然只在用户明确要求时执行。

---

## 2. 任务类型与记录

每次任务开工后先分类：

- `调研`：目标是理解现状、定位问题、比较方案、整理外部资料或给出计划，不直接改变运行行为。
- `实现`：目标是修改代码、配置、提示词、数据、文档规则、测试或交付物；文档流程变更也算实现。

混合任务按最终交付归类。先调研再落代码时，最终仍按 `实现` 收尾，并在实现记录里引用实际借鉴的调研材料。

### 2.1 调研记录

**调研开工前必读 `agent_log/discovery.md`，确认是否已有同主题调研，避免重复劳动。**

调研正文放入 `agent_log/discovery/`，推荐命名：

- `YYYY-MM-DD-HHMM-<short-task-slug>.md`

调研正文开头必须写清楚：

- 接收到的调研任务
- 任务目的
- 最终给到的结果

正文至少包含：

- 调研范围
- 关键信息与依据
- 结论
- 可借鉴点
- 风险或不确定项

调研结束后维护 `agent_log/discovery.md`。索引条目使用这种结构：

```markdown
---
本文档的索引：接收到的任务
任务目的
最终的成果
---
```

### 2.2 实现记录

实现正文放入 `agent_log/updates/`，推荐命名：

- `YYYY-MM-DD-HHMM-<short-task-slug>-changelog.md`

实现正文开头必须写清楚：

- 接收到的任务
- 最终实现的结果

正文至少包含：

- 前续实现工作
- 借鉴的调研成果
- 修改计划
- 修改的具体内容
- 验证方式
- 验证或测试结果
- 剩余风险或未完成项

实现结束后维护 `agent_log/changelog.md`。索引条目使用这种结构：

```markdown
---
本文档的索引：接收到的任务
最终的成果
---
```

### 2.3 验证记录

- 能做验证时，优先做与改动范围最接近的验证，不只写“已完成”。
- 如果做了端到端验证，要写清楚验证路径与结果。
- 如果没有做端到端验证，要写清楚原因、替代验证和剩余风险。
- 如果任务只是调研、规划或文档整理，应明确写“本次未做代码执行类验证”。

---

## 3. Skills 在工作流中的位置

| 阶段 | 触发 skill | skill 负责什么 |
| --- | --- | --- |
| 接手新任务 | `./.cursor/skills/explore-codebase/SKILL.md` | 读取门禁与索引、识别相关模块、阅读最近代码和测试、输出接手摘要 |
| 文档修改 | `./.cursor/skills/update-docs/SKILL.md` | 识别文档层级和 source of truth，决定是更新、重写、迁移还是删除，并清理 active references |
| 代码改动后的验证 | `./.cursor/skills/test-changes/SKILL.md` | 根据本次改动选择最小有效验证集合，并执行 lints / tests / smoke 命令 |
| 收尾审查 | `./.cursor/skills/review-diff/SKILL.md` | 只审当前 diff，给出收尾问题并写入任务更新记录 |

工作流只决定**什么时候**调用 skill。
skill 自己负责**怎么做**。

---

## 4. 测试阶段的默认顺序

如果本次任务包含代码改动，默认按这个顺序验证：

1. 先看最近改动文件的诊断或 lints
2. 再跑与本次改动最贴近的 `pytest` 套件
3. 如果改动影响 CLI、workload、runtime、presentation 或运行时接线，再补对应独立脚本或 `run_all.py` 的 smoke 命令
4. 只有 benchmark 相关改动，才补 `benchmark-build`、`benchmark-replay` 或 `benchmark-audit`

具体命令清单看 `docs/TESTING_GUIDE.md`。
具体选择与执行动作交给 `./.cursor/skills/test-changes/SKILL.md`。

---

## 5. 任务路由表

| 任务域 | 先读代码 | 相关文档 | 最近测试 |
| --- | --- | --- | --- |
| CLI / workload / benchmark | `scripts/run_all.py`, `scripts/build_workload.py`, `scripts/benchmark_build.py`, `scripts/benchmark_audit.py`, `miletalk/evaluation/workload_build/builder.py`, `miletalk/evaluation/workload_build/scheduler.py`, `miletalk/evaluation/workload_build/testcase_allocator.py`, `miletalk/evaluation/workload_build/navigation_fill.py`, `miletalk/data_catalog/` | `docs/ARCHITECTURE.md`, `docs/CONFIGURATION_GUIDE.md`, `docs/TESTING_GUIDE.md` | `tests/cli/`, `tests/evaluation/` |
| Runtime 回放 | `miletalk/evaluation/runtime/orchestrator.py`, `miletalk/evaluation/runtime/session_runner.py`, `miletalk/evaluation/runtime/answer_capture.py`, `miletalk/evaluation/runtime/navigation_runtime.py` | `docs/ARCHITECTURE.md` | `tests/generateScript/`, `tests/evaluation/` |
| Screenwriter / 时间 / 位置规划 | `miletalk/evaluation/workload_build/screenwriter.py`, `location_planner.py`, `time_planner.py`, `validators.py`, `navigation_fill.py` | `docs/ARCHITECTURE.md`, `docs/PROMPT_ROUTING.md` | `tests/generateScript/`, `tests/evaluation/` |
| Reviewer / scoring / truth 解析 | `miletalk/evaluation/review/reviewer.py`, `miletalk/evaluation/review/scoring.py`, `miletalk/evaluation/cases/resolver.py`, `miletalk/core/answer_store.py` | `docs/EVALUATION_SYSTEM.md`, `docs/ARCHITECTURE.md` | `tests/evaluation/test_scoring.py` |
| Assistant / 协议接入 | `miletalk/assistants/`, `miletalk/assistants/interface.py`, `server_launcher.py`, `generic/adapter.py` | `docs/ASSISTANT_PROTOCOL.md`, `docs/CONFIGURATION_GUIDE.md`, `docs/ARCHITECTURE.md` | 对应 adapter / server 测试 |
| Core 模型 / 静态数据 / registry | `miletalk/core/models.py`, `miletalk/data_catalog/registry.py`, `data/*.yaml` | `docs/ARCHITECTURE.md`, `docs/CONFIGURATION_GUIDE.md` | 相关模型和 workload 测试 |
| 输出 / CLI / HTML 报告 | `miletalk/presentation/output_manager.py`, `html_report.py`, `workload_report.py`, `presentation/formatters/console.py` | `docs/EVALUATION_SYSTEM.md`, `docs/TESTING_GUIDE.md` | `tests/presentation/`, `tests/cli/` |
| 提示词 / i18n | `prompts/en/`, `miletalk/configs/paths.py`, `miletalk/i18n.py` | `docs/PROMPT_ROUTING.md`, `docs/CONFIGURATION_GUIDE.md` | 相关 prompt / agent 行为测试 |

---

## 6. 修改影响面检查

### 6.1 Presentation 联动

- 如果修改影响 CLI 输出、HTML 报告、workload 展示或 review/scoring 可视化，必须一起检查 `miletalk/presentation/`。
- 不能只改后端数据结构，不同步检查展示层。

### 6.2 Prompt 与 i18n 联动

- 任何影响 LLM 行为的改动，都要检查 `prompts/en/` 是否需要同步更新；进入 LLM 上下文或评测产物的字符串必须是英文（日志与代码注释可用中文）。
- 新增面向 LLM 的硬编码字符串时，优先走 `miletalk/i18n.py` / `t()`。

### 6.3 Workload / 序列化兼容

- 如果修改 `scheduler.py`、`screenwriter.py`、`time_planner.py`、`location_planner.py`、`navigation_fill.py`、`validators.py` 或 `workload.py` 的产物结构，必须检查 workload 序列化兼容。
- 如果修改 `test_chains`、`primary_case_type`、binding payload 或 workload 序列化结构，必须联动检查 `miletalk/evaluation/workload.py`、`miletalk/evaluation/cases/` 与对应 round-trip 测试。

### 6.4 评审体系联动

- 如果修改 reviewer、ground truth、expected action、case score 或聚合指标，必须一起检查 `miletalk/evaluation/review/reviewer.py`、`miletalk/evaluation/review/scoring.py`、`miletalk/presentation/output_manager.py`、相关 Reviewer 提示词和 `docs/EVALUATION_SYSTEM.md`。

### 6.5 新 Agent / 新记忆类型

- 新 Agent：检查 `miletalk/assistants/`、`miletalk/configs/assistant.py`、`miletalk/configs/llm.py`、提示词与协议文档。
- 新记忆类型：至少检查 `data/`、`miletalk/core/models.py`、`miletalk/evaluation/workload_build/scheduler.py`、`miletalk/evaluation/workload_build/screenwriter.py`、`miletalk/core/answer_store.py`、`miletalk/evaluation/runtime/answer_capture.py`、`miletalk/evaluation/review/reviewer.py`、`miletalk/evaluation/review/scoring.py`。

### 6.6 文档同步

- 代码事实变更后，文档同步前先执行 `./.cursor/skills/update-docs/SKILL.md`。
- 当前规则、架构和行为只更新对应 `Canonical` 文档。
- 只有在需要额外解释时，才同步 `docs/guides/`。
- 月度总结、审计、设计草案应进入 `docs/archive/`。

---

## 7. 文档分层提醒

- 当前规则和工程事实：更新 `docs/` 根目录里的 `Canonical` 文档
- 解释型补充：放进 `docs/guides/`
- 历史材料：放进 `docs/archive/`
- 单次任务记录：放进 `agent_log/updates/`
- 调研索引：更新 `agent_log/discovery.md`
- 实现索引：更新 `agent_log/changelog.md`
