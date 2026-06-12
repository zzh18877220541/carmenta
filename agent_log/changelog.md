# 更新记录

本文档是实现任务和里程碑级变更的总索引。

- 单次实现记录见 `agent_log/updates/`
- 调研任务索引见 `agent_log/discovery.md`
- 月度总结、审计和设计草案见 `docs/archive/`

索引条目格式：

```markdown
---
本文档的索引：接收到的任务
最终的成果
---
```

---

## 2026-06-12

### 英文化迁移：纯虚构英文世界全栈切换

---
本文档的索引：用户决定 ICLR 投稿采用英文单语 + 纯虚构命名防预训练污染，要求按 6 步顺序多 subagent 并行执行全栈迁移
最终的成果：14 个虚构英文城市上线（generator v2.0.0，跨城区名重复 0），prompts/zh 与语言路由删除，time_utils 重写为英文解析，静态数据池与 benchmark 数据全部英文再生，benchmark-build smoke 端到端 Auditor 通过且 workload 中文字符清零，pytest 319 passed
---

- 任务记录：`agent_log/updates/2026-06-12-1900-english-migration-changelog.md`
- 主要结果：
  - 新建 `data/world/lexicons/en_lexicon.yaml`（虚构词库），14 城世界数据按 slug 重新生成，`CityInfo.name_zh` → `name`、`CITY_REGISTRY` 以 slug 为 key
  - `miletalk/core/time_utils.py` 英文相对时间解析重写（周边界语义与中文版逐一对齐）
  - `data/*.yaml` 静态池与 `data/benchmark/` 全套英文重写，profiles p001–p010 LLM 重生成并冻结
  - 删除 `prompts/zh/`、`configs/language.py`、RAG CJK 分词；LLM-facing 字符串全仓英文化
  - 遗留：GeoNames/GNIS 虚构名碰撞校验、电话/坐标化石、`rich` 缺 pyproject 声明（详见任务记录）

## 2026-05-09

### 车辆状态单独集成

---
本文档的索引：用户要求把 WorldBox 中的车辆状态改动单独拆到主分支测试
最终的成果：新增 session 级 `VehicleState`，车控、座椅、音乐和媒体工具成功校验后写入状态，`get_system_status` 改为读取车辆状态，并补齐虚拟外卖 options API 兼容
---

- 任务记录：`agent_log/updates/2026-05-09-1528-vehicle-state-changelog.md`
- 主要结果：
  - 新增 `miletalk/core/vehicle_state.py`，由 `tools_runtime` 维护 session 级车辆状态
  - `car_control`、`control_seat`、`music_play`、`control_media` 写入状态，校验失败不改状态
  - `get_system_status` 不再由 LLM 生成车辆状态，而是读取 `VehicleState`
  - 每个 session 初始化时根据 schedule conditions 重置车辆状态

## 2026-05-08

### LLM Center 优先通道与配额熔断

---
本文档的索引：用户要求优先调用个人 LLM Center API，若该 API 限额则禁用到北京时间第二天
最终的成果：`miletalk/llm.py` 保持薄 factory，`miletalk/llm_center.py` 支持 `LLM_CENTER_API_KEY` 优先通道，配额错误后持久化禁用状态到次日 00:00，并自动回退到既有 `API_KEY` / `BASE_URL` 配置
---

- 任务记录：`agent_log/updates/2026-05-08-2100-llm-center-quota-fallback-changelog.md`
- 主要结果：
  - 新增 `miletalk/llm_center.py` 与 `QuotaAwareChatOpenAI`，保持 `ChatOpenAI` / `bind_tools` 调用方式兼容
  - 新增 LLM Center base URL、模型覆盖和手动禁用环境变量
  - 配额状态默认写入 `data/runtime/llm_center_quota_state.json`
  - 新增无网络单元测试覆盖配额识别、禁用时间和 fallback 行为

---

## 2026-05-07

### Reasoning truth replay 稳定化

---
本文档的索引：用户要求先审阅 `master` 上的大量未提交开发内容，再决定是否提交
最终的成果：审阅后修复 benchmark truth replay 的两个 blocker，并提交 `6386d56 Stabilize reasoning truth replay`
---

- 任务记录：`agent_log/updates/2026-05-07-1057-reasoning-truth-pack-review-commit.md`
- 主要结果：
  - 新增并接入 `data/benchmark/profile_truth_pack.yaml` 与 `data/benchmark/reasoning_taxonomy.yaml`
  - benchmark profile 模式下，allocator 只抽当前 profile 有 canonical truth 的 topic
  - memory update 只分配给有 `update_replacements` 的 topic
  - `BenchmarkAuditor` 开始拒绝空 canonical value / steps / update spec
  - `benchmark-build --benchmark-profile p008 --profile smoke --audit` 通过

### Agent 任务记录索引规则收束

---
本文档的索引：用户要求把 agent changelog / discovery 维护规则收到当前文档结构里，并把刚刚的更改也记录一层；随后补充本地提交规则
最终的成果：沿用 `docs/agent_updates/`、`docs/CHANGELOG.md` 与新增 `docs/DISCOVERYLOG.md`，明确每次任务先判定 `调研` 或 `实现`，完成独立功能并验证后可创建本地提交
---

- 任务记录：`agent_log/updates/2026-05-07-1118-agent-task-log-indexing-changelog.md`
- 主要结果：
  - `AGENTS.md` 只保留门禁级要求，不承载长模板
  - `docs/AGENT_WORKFLOW.md` 承载任务分类、记录模板与验证记录规则
  - `docs/README.md` 更新文档索引和 `Task Updates` 边界
  - `.cursor/skills/review-diff/SKILL.md` 收尾规则同步要求维护实现/调研索引
  - 本地提交规则调整为：独立功能完成并验证后可以 commit，push 仍需用户明确要求

---

## 2026-03-23

### 模型重设计 V2：Topic 纯域化 + TestChain 指针式测试链

---
本文档的索引：重构核心数据模型，分离域模型与测试/评估关注点
最终的成果：Topic 收敛为纯域模型，TestChain 成为评分维度指针链，workload 从 `test_cases` 切换到 `test_chains`
---

核心变化：

- Topic 从混合编译字段的多子类结构收敛为纯域模型
- 新增 `TestNode` / `TestChain`，每条链只对应一个评分维度
- `TopicType` 精简为纯内容枚举，移除 `_SETUP` / `_RECALL` / `_UPDATE` / `_VERIFY` 这类阶段后缀
- `ScheduleType` 只保留 `STANDARD` / `PRE` / `MEMORY` / `NAVIGATION`
- `Script` 移除 `test_bindings`、`case_metadata` 等编译期字段
- `WorkloadBundle` 从 `test_cases` 切换到 `test_chains`

配套清理：

- 移除 `live-eval` / `resume` / `replay` 子命令
- 删除 `checkpoint.py`、`pipeline_controller.py`、`rewind.py`、`memory_tracker.py`
- `miletalk.config` 迁移到 `miletalk.configs`
- `resgistry.py` 更正为 `registry.py`

新增文件：

- `miletalk/core/testchain_types.py`
- `miletalk/evaluation/benchmark/compilation_spec.py`

### 配置 shim 迁移与 registry 拼写修复

---
本文档的索引：清理模型重设计后的配置兼容层和 registry 拼写残留
最终的成果：清除 `miletalk.config` shim 残余引用，统一 `registry.py` 拼写，并同步相关文档和仓库级 skill
---

---

## 2026-02

详细月度总结见：

- `docs/archive/changelog/CHANGELOG_2026_02.md`

本月关键里程碑：

- 引入答案预存评估系统
- 增加程序性记忆、回避、偏好推理等新能力
- 新增 RAG、Letta 等 assistant 适配
- 完善测试指南与协议接入文档

---

## 2026-01

本月关键里程碑：

- 完成评估框架与被评测助手的分层拆分
- 接入 SuperMate / Generic API 等协议适配层
- 引入真实地址生成、导航记录、时间注入等能力
- 建立初版 reviewer、Skill 系统与统一配置入口
