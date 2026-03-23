# MileTalk Agent Workflow

本文承接 `AGENTS.md` 中不再保留的细节。`AGENTS.md` 只负责仓库地图和最高优先级警醒；具体的接手、修改、联动检查和验证流程统一放在这里。

## 1. 强制 Skill 工作流

1. 接手任何任务时，先读 `AGENTS.md`。
2. 接着读取 `docs/README.md`，先确认相关主题的 `Canonical` 文档在哪里。
3. 接着读取并执行 `./.cursor/skills/explore-codebase/SKILL.md`，在开始编辑前完成充分探索。
4. 编辑前至少要完成这些动作：
   - 理解当前用户请求和附带上下文
   - 检查本地 `git` 脏工作区，区分任务相关与无关改动
   - 阅读 `TODO/TODO.md`
   - 读取相关代码、文档和最近的测试
   - 输出一份简短的“接手摘要”
5. 完成任何代码或文档修改后，必须读取并执行 `./.cursor/skills/review-diff/SKILL.md`，对当前 diff 做一次收尾审查。
6. 收尾时，必须把本次修改摘要写入 `docs/agent_updates/`。
7. 如果 `review-diff` 发现实质问题，先修复，再结束本轮。
8. 只有在用户明确要求时，才创建 `git commit` 或推送远端。

## 2. 文档单源规则

- `docs/README.md` 是文档入口和单源索引。
- 工程事实优先维护在对应的 `Canonical` 文档中，不要把同一规则散落到多个文档里。
- `Supplemental` 文档只能做概览、专题解释或对外介绍，不能取代 `Canonical`。
- `Historical` 文档只用于回溯，不作为当前行为规范。
- `docs/agent_updates/` 是任务级更新归档，不是工程规则 source of truth。

## 3. 任务路由表

| 任务域 | 先读代码 | 相关文档 | 优先测试 |
| --- | --- | --- | --- |
| CLI / workload / benchmark | `scripts/run_eval.py`, `miletalk/evaluation/workload_builder.py`, `miletalk/evaluation/scheduler.py`, `miletalk/evaluation/testcase_allocator.py`, `miletalk/evaluation/benchmark/` | `docs/ARCHITECTURE.md`, `docs/TESTING_GUIDE.md` | `tests/evaluation/`, `tests/cli/` |
| Pipeline 运行时 | `miletalk/evaluation/pipeline/orchestrator.py`, `session_runner.py`, `answer_capture.py`, `navigation_runtime.py` | `docs/ARCHITECTURE.md` | `tests/generateScript/`, `tests/evaluation/` |
| Screenwriter / 时间 / 位置规划 | `miletalk/evaluation/agents/screenwriter.py`, `location_planner.py`, `time_scheduler.py`, `benchmark/time_planner.py` | `docs/ARCHITECTURE.md`, `docs/PROMPT_ROUTING.md` | `tests/generateScript/`, `tests/evaluation/` |
| Reviewer / scoring / truth 解析 | `miletalk/evaluation/agents/reviewer.py`, `miletalk/evaluation/scoring.py`, `miletalk/evaluation/testchain/resolver.py`, `miletalk/core/answer_store.py` | `docs/EVALUATION_SYSTEM.md`, `docs/ARCHITECTURE.md` | `tests/evaluation/test_scoring.py`, 相关 reviewer/scoring 测试 |
| Assistant / 协议接入 | `miletalk/assistants/`, `miletalk/assistants/interface.py`, `server_launcher.py`, `generic/adapter.py` | `docs/ASSISTANT_PROTOCOL.md`, `docs/ARCHITECTURE.md`, `docs/CONFIGURATION_GUIDE.md` | 对应 adapter/server 测试 |
| Core 模型 / 静态数据 / registry | `miletalk/core/models.py`, `miletalk/resgistry.py`, `data/*.yaml` | `docs/ARCHITECTURE.md`, `docs/CONFIGURATION_GUIDE.md` | 相关模型和 allocator/workload 测试 |
| 输出 / CLI / HTML 报告 | `miletalk/presentation/output_manager.py`, `html_report.py`, `workload_report.py`, `presentation/formatters/console.py` | `docs/TESTING_GUIDE.md`, `docs/EVALUATION_SYSTEM.md` | `tests/presentation/`, `tests/cli/` |
| 提示词 / i18n | `prompts/zh/`, `prompts/en/`, `miletalk/configs/paths.py`, `miletalk/i18n.py` | `docs/PROMPT_ROUTING.md`, `docs/CONFIGURATION_GUIDE.md` | 相关 prompt routing / agent 行为测试 |
| Replay / checkpoint / bad case | `miletalk/utils/checkpoint.py`, `memory_tracker.py`, `rewind.py`, `pipeline_controller.py` | `docs/ARCHITECTURE.md`, `docs/TESTING_GUIDE.md` | checkpoint / replay 相关测试 |

## 4. 修改影响面检查

### 3.1 表现层联动

- 如果修改影响 CLI 输出、HTML 报告、workload 展示或 review/scoring 可视化，必须一起检查 `miletalk/presentation/` 下的相关文件。
- 不能只改后端数据结构，不同步检查前端展示。

### 3.2 Prompt 与 i18n 联动

- 任何影响 LLM 行为的改动，都要检查 `prompts/zh/` 与 `prompts/en/` 是否需要镜像更新。
- 新增面向 LLM 的硬编码字符串时，优先走 `miletalk/i18n.py` / `t()`，不要直接散落在代码里。

### 3.3 Workload / 序列化兼容

- 如果修改 `scheduler.py`、`screenwriter.py`、`time_scheduler.py`、`location_planner.py` 或 `workload.py` 的产物结构，必须检查 workload 序列化兼容。
- 如果修改 `test_cases`、`primary_case_type`、binding payload、checkpoint 数据结构，必须联动检查：
  - `miletalk/evaluation/workload.py`
  - `miletalk/utils/checkpoint.py`
  - `miletalk/evaluation/testchain/`
  - replay 路径
  - 对应 round-trip / allocator / scoring 测试

### 3.4 评审体系联动

- 如果修改 reviewer、ground truth、expected action、case score 或聚合指标，必须一起检查：
  - `miletalk/evaluation/agents/reviewer.py`
  - `miletalk/evaluation/scoring.py`
  - `miletalk/presentation/output_manager.py`
  - 相关 Reviewer 提示词
  - `docs/EVALUATION_SYSTEM.md`

### 3.5 新 Agent / 新记忆类型

- 新 Agent：检查 `miletalk/assistants/`、`configs/assistant.py`、`configs/llm.py`、提示词、协议文档、回放/记忆导入导出能力。
- 新记忆类型：至少检查 `data/`、`core/models.py`、`testchain/models.py`、`scheduler.py`、`screenwriter.py`、`answer_store.py`、`pipeline/answer_capture.py`、`reviewer.py`、`scoring.py`。

### 3.6 输出与日志规范

- 文件输出优先使用 `OutputManager`。
- 重要日志优先使用 `_pipeline_log()`。
- 提示词记录优先使用 `PromptLoggingCallback`。
- 不要为了临时验证把关键输出改成随手 `print()` 或手写文件。

## 5. 开发时必须记住的仓库约束

- `assistant` 不接收 `scenario`；`scenario` 仅供框架侧组件使用。
- 该仓库的高层分层默认是 `core/` → `evaluation/` → `presentation/`。
- 很多行为由显式 binding、冻结 workload 数据和 AnswerStore 驱动，不要凭直觉补“旁路字段”。
- 面对脏工作区时，只处理当前任务需要的改动，不要回滚无关文件。
- 行为变更优先先读测试再改代码，尤其是 `tests/evaluation/` 与 `tests/generateScript/`。

## 6. 验证入口

完整说明见 `docs/TESTING_GUIDE.md`。常用入口如下：

| 用途 | 命令 |
| --- | --- |
| 只生成 workload | `python scripts/run_eval.py build-workload --profile smoke` |
| 回放 workload 评测 | `python scripts/run_eval.py eval --workload <path> --assistant-type <type>` |
| 在线生成并评测 | `python scripts/run_eval.py live-eval --assistant-type carmenta --profile smoke` |
| benchmark workload | `python scripts/run_eval.py benchmark-build --benchmark-profile p001 --profile smoke --audit` |
| benchmark replay | `python scripts/run_eval.py benchmark-replay --workload <path> --assistant-type mem0` |
| benchmark audit | `python scripts/run_eval.py benchmark-audit --workload <path>` |
| 分数/分类校验 | `pytest -q tests/evaluation/test_scoring.py` |
| allocator / binding 校验 | `pytest -q tests/evaluation/test_testcase_allocator.py` |
| workload round-trip | `pytest -q tests/evaluation/test_compiled_workload.py` |
| memory update 流程 | `pytest -q tests/generateScript/test_memory_update_pipeline.py` |

## 7. 文档索引

- `docs/README.md`：文档分层、canonical source、历史材料归类
- `docs/ARCHITECTURE.md`：核心架构、数据流、评估流程
- `docs/EVALUATION_SYSTEM.md`：Reviewer 与 scoring 指标体系
- `docs/PROMPT_ROUTING.md`：提示词路由与 stage 前缀
- `docs/TESTING_GUIDE.md`：测试策略和常用命令
- `docs/CONFIGURATION_GUIDE.md`：配置项和运行方式
- `docs/ASSISTANT_PROTOCOL.md`：协议接入约束
- `docs/PATCHES.md`：历史技术债与补丁说明
- `docs/KNOWN_ISSUES.md`：已知问题
- `docs/agent_updates/`：agent 修改归档
