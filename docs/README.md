# MileTalk Docs Index

本文档是 `docs/` 目录的唯一入口，用来回答两件事：

1. 当前应该信哪份文档
2. 旧材料和补充说明放在哪里

---

## 1. 怎么使用这套文档

如果你是新接手任务的 agent，默认阅读顺序是：

1. `AGENTS.md`
2. `docs/README.md`
3. `docs/AGENT_WORKFLOW.md`
4. 再按主题进入对应的 `Canonical` 文档

如果你是人类开发者，通常可以直接从下方的 `Canonical` 表跳转。

---

## 2. 文档分层

`docs/` 当前分成五层：

1. `Canonical`
2. `Supplemental`
3. `Historical`
4. `Task Updates`
5. `Research`

含义：

- `Canonical`：当前权威说明，同一类工程事实只能维护在一份文档里。
- `Supplemental`：专题解释、概览、设计解读，不作为运行时或工程规则的最终裁定源。
- `Historical`：月度总结、审计、设计草案，仅用于回溯背景。
- `Task Updates`：单次任务的 agent 更新记录，不作为工程规则 source of truth。
- `Research`：学术调研的长期累积资产（如 benchmark 对比表、相关工作素材库），服务论文 related work；不是工程规则，也不是临时调研过程（临时过程归 `agent_log/discovery/`）。

规则：

- 修改行为前，先确认事实归属到哪份 `Canonical` 文档。
- 修改完成后，先更新对应 `Canonical` 文档，再考虑是否需要同步 `Supplemental`。
- `Supplemental` 文档必须在开头声明它依赖的 `Canonical` 文档。
- `Historical` 与 `Task Updates` 不得被当作当前行为规范。

---

## 3. Canonical 文档

这些文件保留在 `docs/` 根目录，代表当前现行说明：

| 主题 | Canonical source |
| --- | --- |
| agent 执行流程、任务路由、联动检查 | `docs/AGENT_WORKFLOW.md` |
| 系统架构、主流程、状态边界 | `docs/ARCHITECTURE.md` |
| Reviewer 输出、正式 case 评分、聚合产物 | `docs/EVALUATION_SYSTEM.md` |
| 提示词路由、stage 前缀、AnswerStore 触发关系 | `docs/PROMPT_ROUTING.md` |
| 配置项、环境变量、推荐运行方式 | `docs/CONFIGURATION_GUIDE.md` |
| 测试入口、命令参考、产物排查 | `docs/TESTING_GUIDE.md` |
| 助手协议与接入要求 | `docs/ASSISTANT_PROTOCOL.md` |
| 技术债清单 | `docs/PATCHES.md` |
| 变更历史总索引 | `agent_log/changelog.md` |
| 调研任务总索引 | `agent_log/discovery.md` |

---

## 4. Supplemental 文档

这些文件位于 `docs/guides/`，保留解释价值，但不再承担工程事实单源职责：

| 文件 | 角色 | 依赖的 canonical source |
| --- | --- | --- |
| `docs/guides/MileTalk.md` | 项目高层概览 | `docs/ARCHITECTURE.md`, `docs/EVALUATION_SYSTEM.md`, `docs/ASSISTANT_PROTOCOL.md` |
| `docs/guides/Evaluation.md` | 评测 taxonomy / case 设计解读 | `docs/EVALUATION_SYSTEM.md` |
| `docs/guides/BENCHMARK_WEEKDAY_TEMPLATE.md` | weekday-template 的专题说明 | `docs/ARCHITECTURE.md`, `docs/TESTING_GUIDE.md`, `docs/CONFIGURATION_GUIDE.md` |

---

## 5. Historical 文档

这些文件位于 `docs/archive/`，默认只用于回溯背景：

| 文件 | 角色 |
| --- | --- |
| `docs/archive/changelog/CHANGELOG_2026_02.md` | 2026 年 2 月阶段性总结 |
| `docs/archive/audits/PROJECT_AUDIT_2026_03_12.md` | 某次仓库审计快照 |
| `docs/archive/plans/` | 设计提案与重构方案草稿 |

---

## 5.5 Research 文档

这些文件位于 `docs/research/`，是学术调研的长期累积资产，服务论文 related work：

| 文件 | 角色 | 配套 skill |
| --- | --- | --- |
| `docs/research/MEMORY_BENCHMARK_SURVEY.md` | 记忆 benchmark 14 维对比表（持续回填） | `./.cursor/skills/survey-memory-benchmark/SKILL.md` |

规则：
- `Research` 是知识资产，不是工程规则，也不是临时调研过程。
- 单次调研的过程记录仍放 `agent_log/discovery/`；从中沉淀出的结构化结论回填到 `docs/research/` 对比表。
- 读任何记忆 benchmark 论文，先执行 `survey-memory-benchmark` skill。

## 6. Task Updates

`agent_log/updates/` 只保留单次任务的更新记录，例如：

- 某次 `review-diff` 收尾说明
- 某次阶段性重构的 agent 任务记录
- 某次调研任务的 `*-discovery.md`
- 某次实现任务的 `*-changelog.md`

它不再承载：

- 全局 changelog
- 全局 discovery log
- 月度总结
- 审计快照

任务级记录与总索引的关系：

- 调研任务：正文记录放 `agent_log/discovery/YYYY-MM-DD-HHMM-<slug>.md`，索引维护到 `agent_log/discovery.md`。
- 实现任务：正文记录放 `agent_log/updates/YYYY-MM-DD-HHMM-<slug>-changelog.md` 或等价任务记录，索引维护到 `agent_log/changelog.md`。

---

## 7. 维护建议

### 7.1 改代码时

- 先改代码或事实源
- 跑验证时遵循 `docs/AGENT_WORKFLOW.md`，具体执行交给对应 skill
- 如果任务涉及文档修改，先执行 `./.cursor/skills/update-docs/SKILL.md`
- 再更新对应 `Canonical`
- 如果需要解释背景，再补 `Supplemental`

### 7.2 新增文档时

- 想写当前规则：放进 `Canonical`
- 想写解释型文档：放进 `docs/guides/`
- 想写审计、回顾、草案：放进 `docs/archive/`
- 想写本次任务记录：放进 `agent_log/updates/`，并按任务类型更新 `agent_log/changelog.md` 或 `agent_log/discovery.md`
