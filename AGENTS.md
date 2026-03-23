# MileTalk Agent Quick Map

> **警告**：本文档面向 AI 助手。在修改任何代码、文档、提示词或配置之前，必须先完整阅读本文。
>
> **定位**：`AGENTS.md` 只保留仓库地图和最高优先级警醒。详细工作流见 `docs/AGENT_WORKFLOW.md`，文档单源索引见 `docs/README.md`。

## 1. 强制流程

1. 先读 `AGENTS.md`。
2. 新 agent 接手任务时，必须读取并执行项目级 skill `./.cursor/skills/explore-codebase/SKILL.md`，在编辑前完成充分探索并输出“接手摘要”。
3. 完成任何代码或文档修改后，必须读取并执行项目级 skill `./.cursor/skills/review-diff/SKILL.md`，对当前 diff 做一次收尾审查，并把本次更新摘要写入 `docs/agent_updates/`。
4. 只在用户明确要求时，才创建 `git commit` 或推送远端。
5. 绝不回滚、覆盖或顺手整理与当前任务无关的本地改动。

## 2. 仓库地图

```text
agent_memory_evaluation/
├── scripts/              # 统一 CLI 入口与测试脚本
├── miletalk/             # 核心实现
│   ├── core/             # 数据模型、工具、AnswerStore、注册表
│   ├── evaluation/       # workload、pipeline、scheduler、reviewer、scoring
│   ├── assistants/       # 被评估助手与协议适配层
│   ├── presentation/     # CLI / HTML / 报告输出
│   ├── configs/          # 配置与语言路由
│   └── utils/            # checkpoint / rewind / profiler 等
├── prompts/              # `zh/` 与 `en/` 双语提示词
├── data/                 # 场景、话题、benchmark、runtime 数据
├── tests/                # 回归测试与行为验证
├── docs/                 # 详细文档
├── .cursor/skills/       # 仓库级 skills
└── output/               # workload / run 产物
```

### 常用切入点

| 任务 | 先看这里 |
| --- | --- |
| 运行入口 | `scripts/run_eval.py` |
| workload 构建 | `miletalk/evaluation/workload_builder.py` |
| 调度与 testcase 分配 | `miletalk/evaluation/scheduler.py`, `miletalk/evaluation/testcase_allocator.py` |
| pipeline 运行时 | `miletalk/evaluation/pipeline/` |
| Screenwriter / Reviewer | `miletalk/evaluation/agents/` |
| 评分与 truth 解析 | `miletalk/evaluation/scoring.py`, `miletalk/evaluation/testchain/resolver.py`, `miletalk/core/answer_store.py` |
| 助手接入 | `miletalk/assistants/` |
| 报告与展示 | `miletalk/presentation/` |
| 提示词路由 | `prompts/`, `docs/PROMPT_ROUTING.md` |

## 3. 最重要警醒

- `assistant` 不接收 `scenario`；`scenario` 仅供框架侧组件使用。
- 默认分层是 `core/` → `evaluation/` → `presentation/`，不要制造反向依赖。
- 任何影响 LLM 行为的改动，都要同步检查 `prompts/zh/`、`prompts/en/` 与 `miletalk/i18n.py`。
- 任何影响 CLI、HTML、report 输出的改动，都要同步检查 `miletalk/presentation/`。
- 任何影响 workload、binding、`test_cases`、checkpoint 或序列化结构的改动，都要检查回放与 round-trip 兼容。
- 修改行为前，优先读最近的相关测试，尤其是 `tests/evaluation/` 与 `tests/generateScript/`。
- 重要输出和日志沿用项目机制，不要随手 `print()` 或绕过既有输出路径。
- 如果功能、架构或行为发生变化，要同步更新对应 `docs/`。

## 4. 详细文档入口

- `docs/README.md`：文档索引与单源性约束
- `docs/AGENT_WORKFLOW.md`：agent 详细工作流、任务路由、联动检查、验证入口
- `docs/ARCHITECTURE.md`：架构与核心数据流
- `docs/EVALUATION_SYSTEM.md`：Reviewer 与 scoring 指标体系
- `docs/PROMPT_ROUTING.md`：提示词路由与 stage 前缀
- `docs/TESTING_GUIDE.md`：测试策略和常用命令
- `docs/CONFIGURATION_GUIDE.md`：配置项与运行方式
- `docs/ASSISTANT_PROTOCOL.md`：协议接入约束
- `docs/PATCHES.md`、`docs/KNOWN_ISSUES.md`：技术债与已知问题

*最后更新：2026-03-23* | [完整更新记录](docs/CHANGELOG.md)
