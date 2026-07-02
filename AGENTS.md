# MileTalk Agent Gate

> **警告**：本文档面向 AI 助手。在修改任何代码、文档、提示词或配置之前，必须先完整阅读本文。
>
> **定位**：`AGENTS.md` 只负责门禁、仓库地图和最高优先级红线。默认工作流看 `docs/AGENT_WORKFLOW.md`，文档索引看 `docs/README.md`，具体执行动作交给仓库级 skills。

## 1. 本文件只回答三件事

- 仓库顶层地图是什么
- 哪些红线绝不能踩
- 你下一步应该去看哪份文档或 skill

## 2. 强制要求

- 开工后继续读 `docs/README.md` 和 `docs/AGENT_WORKFLOW.md`
- 编辑前执行 `./.cursor/skills/explore-codebase/SKILL.md`
- 文档改动前执行 `./.cursor/skills/update-docs/SKILL.md`
- 代码改动后执行 `./.cursor/skills/test-changes/SKILL.md`
- **测试先行（TDD）是默认实现工作流**：拿到需求后，先读 `tests/README.md` 确认有无等效测试，再根据需求写/改测试（此时应失败），最后写实现让测试转绿
- **`tests/README.md` 是测试套件的唯一权威清单**：任何增删改测试都要同步更新它；动手前先查重，避免重复造测试
- **发现与当前需求冲突或已过时的测试，先删除（连同 `tests/README.md` 条目）再写新测试**，不要让过时测试和新测试并存
- 所有测试必须是 pytest 能收集的 `def test_*`（带 `assert`），禁止 `__main__` 脚本风格的伪测试；依赖随机的测试必须固定种子，禁止 flaky
- 每次任务先判定为 `调研` 或 `实现`，并按 `docs/AGENT_WORKFLOW.md` 维护 `agent_log/` 与对应总索引
- **任何调研（代码库内部调研或外部资料调研）开工前必读 `agent_log/discovery.md`，避免重复调研**
- **每次调研结束后，把调研正文写入 `agent_log/discovery/YYYY-MM-DD-HHMM-<标题>.md`，并在 `agent_log/discovery.md` 增加一条索引**
- 收尾前执行 `./.cursor/skills/review-diff/SKILL.md`，并把任务摘要写入 `agent_log/`（实现记录进 `agent_log/updates/`，调研记录进 `agent_log/discovery/`）
- 完成一个独立功能并完成对应验证后，可以创建本地 `git commit`；推送远端仍需用户明确要求
- 绝不回滚、覆盖或顺手整理与当前任务无关的本地改动

## 3. 仓库地图

```text
agent_memory_evaluation/
├── scripts/              # run_all 串联入口与独立 CLI 脚本
├── miletalk/             # 核心实现
│   ├── core/             # 数据模型与 AnswerStore
│   ├── evaluation/       # workload_build、runtime、cases、review
│   ├── assistants/       # 被评估助手与协议适配层
│   ├── presentation/     # CLI / HTML / 报告输出
│   ├── configs/          # 配置与路径、语言路由
│   └── utils/            # profiler / token tracker 等
├── prompts/              # 英文提示词（`en/`；zh 已于 2026-06-12 英文化迁移中移除）
├── data/                 # 场景、话题、benchmark、runtime 数据
├── tests/                # 回归测试与行为验证
├── docs/                 # Canonical / guides / archive / research / task indexes
├── agent_log/            # 任务记录：discovery/（调研正文）、updates/（实现记录）、discovery.md & changelog.md（总索引）
├── .cursor/skills/       # 仓库级 skills
└── output/               # workload / run 产物
```

## 4. 最高优先级红线

- `scenario` 的编排权在框架侧，不要把助手写成 workload / scenario 的拥有者。
- 默认分层是 `core/` → `data_catalog/` / `environment/` → `evaluation/` → `presentation/`，不要制造反向依赖。
- 任何影响 LLM 行为的改动，都要同步检查 `prompts/en/` 与 `miletalk/i18n.py`；进入 LLM 上下文或评测产物的字符串必须是英文。
- 任何影响 CLI、HTML、报告输出的改动，都要同步检查 `miletalk/presentation/`。
- 任何影响 workload、`test_chains` 或序列化结构的改动，都要检查 round-trip 兼容。
- 重要输出和日志沿用项目机制，不要随手 `print()` 或绕过既有输出路径。
- 如果功能、架构或行为发生变化，要同步更新对应 `Canonical` 文档。

## 5. 继续去哪里

- 文档索引：`docs/README.md`
- 默认工作流：`docs/AGENT_WORKFLOW.md`
- 系统架构：`docs/ARCHITECTURE.md`
- 评审与正式评分：`docs/EVALUATION_SYSTEM.md`
- 配置与运行入口：`docs/CONFIGURATION_GUIDE.md`
- 测试命令参考：`docs/TESTING_GUIDE.md`
- 文档修改规则：`./.cursor/skills/update-docs/SKILL.md`
- 变更总索引：`agent_log/changelog.md`
- 调研总索引：`agent_log/discovery.md`

*最后更新：2026-06-25*
