# 更新记录

本文档只保留里程碑级变更的总索引。

- 单次任务修改记录见 `docs/agent_updates/`
- 月度总结、审计和设计草案见 `docs/archive/`

---

## 2026-03-23

### 模型重设计 V2：Topic 纯域化 + TestChain 指针式测试链

核心变化：

- Topic 从混合编译字段的多子类结构收敛为 8 个纯域模型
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

收尾更新：

- 清除 `miletalk.config` 兼容 shim 的残余引用
- 清除 `resgistry` 拼写残留
- 同步更新相关文档和仓库级 skill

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
# 更新记录

## 2026-03-23（模型重设计 V2：Topic 纯域化 + TestChain 指针式测试链）

**重大重构**：重新设计核心数据模型，分离域模型与测试/评估关注点。

**核心变更**：
- **Topic 纯域化**：合并 13 个 Topic 子类为 8 个纯域模型（GeneralTopic / ToolCallTopic / PreferenceTopic / ProceduralTopic / ScheduleTopic / NavigationTopic / AvoidanceTopic / ReasoningTopic），编译字段（candidate_values / benchmark_steps 等）移入 TopicCompilationSpec
- **TestChain 指针式测试链**：新增 TestNode / TestChain 模型，每条链精确对应一个评分维度（case_type），不在一条链中混合 explicit 和 implicit recall
- **TopicType 简化**：从 ~20 个枚举值精简为 8 个纯内容值（去掉 _SETUP/_RECALL/_UPDATE/_VERIFY 后缀）
- **ScheduleType 精简**：移除 AVOIDANCE 和 PREFERENCE_REASONING，保留 STANDARD / PRE / MEMORY / NAVIGATION
- **Script 瘦身**：移除 test_bindings、case_metadata 字段，topics 从 List[str] 变为 List[TopicUnion]
- **WorkloadBundle 更新**：test_cases 替换为 test_chains；compilation_specs 不进入 bundle

**删除 live 模式**：
- 移除 live-eval / resume / replay CLI 子命令
- 删除 checkpoint.py / pipeline_controller.py / rewind.py / memory_tracker.py
- Pipeline 简化为纯 workload 驱动的顺序执行

**清理**：
- 修复 resgistry.py → registry.py 拼写
- 迁移 `from miletalk.config import` → `from miletalk.configs import`，删除 config.py shim
- 切断 core/models.py → evaluation/testchain/models.py 层反转，新建 core/testchain_types.py
- 新建 evaluation/benchmark/compilation_spec.py（TopicCompilationSpec + TopicChainBlueprint）

**新增文件**：
- `miletalk/core/testchain_types.py`: TestCaseType / TestNode / TestChain 等核心类型
- `miletalk/evaluation/benchmark/compilation_spec.py`: 编译期规格与链蓝图

**删除文件**：
- `miletalk/config.py`（兼容 shim）
- `miletalk/utils/checkpoint.py`、`pipeline_controller.py`、`rewind.py`、`memory_tracker.py`

---

## 2026-02-06（答案预存评估系统 & 新记忆功能）

**答案预存评估系统**：实现"两段式触发 + 答案预存"的统一记忆评估架构。

**新增文件**：
- `miletalk/core/answer_store.py`: 答案存储管理器（AnswerStore、SourcedText、多种 Answer 类型）
- `data/runtime/answers/`: 答案存储目录（schedules/、preferences/、avoidance/、reasoning/）
- `data/procedural_topic.yaml`: 程序性记忆话题
- `scripts/test_new_features.py`: 新功能测试脚本
- `scripts/test_avoidance.py`: 回避专项测试
- `scripts/test_preference_reasoning.py`: 偏好推理专项测试
- `docs/TESTING_GUIDE.md`: 测试指南

**修改文件**：
- `miletalk/evaluation/pipeline.py`: 答案捕获、冲突上下文注入、程序性记忆注入、stage_description 标记
- `miletalk/evaluation/agents/reviewer.py`: ground_truth 解析、trigger_turns 聚焦评估、Pre session 跳过
- `miletalk/evaluation/agents/user.py`: 时间冲突场景跳过唤醒词
- `miletalk/evaluation/scheduler.py`: 回避/偏好推理调度接入概率系统
- `miletalk/core/models.py`: 新增 AvoidanceSchedule、PreferenceReasoningSchedule、ProceduralTopic、SourcedText 等
- `miletalk/core/preference_manager.py`: 新增 ProceduralTopicManager
- `miletalk/utils/checkpoint.py`: PipelineState 新增 answers 字段
- `miletalk/config.py`: 新增 ANSWER_STORE_DIR、AVOIDANCE_RATIO、PREFERENCE_REASONING_RATIO
- `prompts/Reviewer/reviewer.md`: 新增 answer_accuracy 维度、trigger_turns、ground_truth
- `prompts/Screenwriter/*.md`: 新增 procedural: 前缀规则、时间冲突特殊处理
- `prompts/SessionQuality/session_quality.md`: 修复角色互换误判

---

## 2026-02-04（位置模拟导航系统 & POI 搜索协议）

实现基于导航路线的车辆位置模拟。Screenwriter 生成 origin_type → Pipeline 获取起点 → 首次导航获取 polyline → 采样途径点填充 stages → get_current_location 返回位置。

---

## 2026-01-31（Mem0 适配 & 新记忆系统接入指南）

接入新记忆系统的最小侵入原则：pip 安装、单文件实现、复用已有工具、遵循 ASSISTANT_PROTOCOL。

---

## 2026-01-16（SuperMate 会话上下车 & 全量清理）

新增 `/face_id` 上下车接口，`/reset` 支持 `all_fresh`，每个 session 模拟上车/下车。

---

## 2026-01-14（真实地址生成系统）

AddressProvider 模块：高德地图 API + 本地预置数据，两阶段生成（LLM 生成档案 + API 填充真实地址）。

---

## 2026-01-14（SuperMate API 集成 & 时间注入）

拆分 api_adapter.py 为 adapter + api_client + response_parser + tool_mapper。时间注入数据流：context.current_time → HTTP /chat → eval_api_server → Redis → GetDateTime.call()。

---

## 2026-01-13（评估框架与助手分离架构）

重大架构重构：将评估框架与被评估助手分离。新增 miletalk/evaluation/、miletalk/assistants/ 目录。

---

## 2026-01-13（删除 TopicSelector + 导航记录模糊地点）

话题选择改为完全随机（random_select_topics），不再依赖 LLM。导航记录保存模糊地点。

---

## 2026-01-12（配置集中化 + 工具话题动态化 + 通讯功能）

新增 config.py、llm.py，删除 llmconfig.py。工具话题从 tools.py 动态生成。新增通讯录、电话、短信等工具。

---

## 2026-01-10（Skill 系统 + 全真实工具 + KVCache 优化）

引入 Skill 系统（Router -> Specialist）。彻底移除虚拟工具。KVCache 优化所有提示词。

---

## 2026-01-09

新增 reviewer Agent，完善 Agent 规范。
