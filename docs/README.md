# MileTalk Docs Index

本文档是 `docs/` 目录的入口，同时约束“单一信息源”。

## 文档分层

`docs/` 下的文档分三类：

1. `Canonical`：当前权威说明，修改行为时应优先维护这里。
2. `Supplemental`：辅助说明、专题解释、面向外部的概览，不是运行时或工程规则的最终裁定源。
3. `Historical`：某次审计、阶段性总结、设计草案、月度记录，仅用于回溯背景。

规则：

- 同一类工程事实只能有一个 `Canonical` 文档负责维护。
- `Supplemental` 文档必须在开头明确指出它依赖的 `Canonical` 文档。
- `Historical` 文档不得被当作当前行为规范；如与 `Canonical` 冲突，以 `Canonical` 为准。

## Canonical 文档

| 主题 | Canonical source |
| --- | --- |
| agent 执行流程、接手规则、联动检查 | `docs/AGENT_WORKFLOW.md` |
| 系统架构、核心数据流、模块关系 | `docs/ARCHITECTURE.md` |
| 评审指标、聚合统计、正式评分行为 | `docs/EVALUATION_SYSTEM.md` |
| 提示词路由、stage 前缀、AnswerStore 触发关系 | `docs/PROMPT_ROUTING.md` |
| 配置项、环境变量、推荐运行方式 | `docs/CONFIGURATION_GUIDE.md` |
| 测试策略、验证命令、调试入口 | `docs/TESTING_GUIDE.md` |
| 助手协议与接入要求 | `docs/ASSISTANT_PROTOCOL.md` |
| 技术债清单 | `docs/PATCHES.md` |
| 已知问题 | `docs/KNOWN_ISSUES.md` |
| 变更历史总索引 | `docs/CHANGELOG.md` |

## Supplemental 文档

这些文件可以保留，但不应再被当作单独的工程事实源：

| 文件 | 角色 | 依赖的 canonical source |
| --- | --- | --- |
| `docs/MileTalk.md` | 面向外部/高层的项目概览 | `docs/ARCHITECTURE.md`, `docs/EVALUATION_SYSTEM.md`, `docs/ASSISTANT_PROTOCOL.md` |
| `docs/Evaluation.md` | 评测 taxonomy / case 设计草案说明 | `docs/EVALUATION_SYSTEM.md` |
| `docs/BENCHMARK_WEEKDAY_TEMPLATE.md` | benchmark weekday template 的专题解释 | `docs/ARCHITECTURE.md`, `docs/TESTING_GUIDE.md` |

## Historical 文档

这些文件默认不是当前 source of truth：

| 文件 | 角色 |
| --- | --- |
| `docs/PROJECT_AUDIT_2026_03_12.md` | 某次仓库审计快照 |
| `docs/CHANGELOG_2026_02.md` | 2026 年 2 月阶段性总结 |
| `docs/plans/` | 设计提案与重构方案草稿 |
| `docs/agent_updates/` | agent 每次修改后的更新记录归档 |

## 维护规则

1. 修改行为前，先确认要改的事实归属到哪份 `Canonical` 文档。
2. 修改完成后，如果影响文档，先更新对应 `Canonical` 文档，再考虑是否需要同步 `Supplemental` 文档。
3. 新增专题说明时，优先写成 `Supplemental`，并在开头声明它依赖的 `Canonical` 文档。
4. 新增一次性审计、回顾、实验结论时，放进 `Historical` 区域，不要混入 `Canonical`。
