# MileTalk 2026年2月 新功能说明

> **文档角色**：Historical。本文是阶段性月度总结，不是持续维护的变更总表。
>
> 当前变更记录请看：`docs/CHANGELOG.md` 与 `docs/README.md`。

> 本文档总结 2026 年 2 月 MileTalk 项目新增的功能与改进。

---

## 一、助手生态扩展

### 1.1 新增 RAG 助手
- 基于 Qwen3-Embedding-8B（通过 TEI）的向量检索增强生成助手。
- 内存式向量存储（SimpleVectorStore），按用户隔离。
- 支持 instruct-aware 检索，Top-K + 相似度阈值过滤。
- 符合 ASSISTANT_PROTOCOL v1.1，运行在本地 8002 端口。
- 文件：`miletalk/assistants/rag/server.py`、`miletalk/assistants/rag/launcher.py`

### 1.2 新增 Letta (MemGPT) 助手
- 基于 Letta Cloud API 的有状态记忆助手。
- 每个用户对应独立的 Letta Agent，支持记忆块（memory blocks）管理。
- 符合 ASSISTANT_PROTOCOL v1.1，运行在本地 8003 端口。
- 文件：`miletalk/assistants/letta/server.py`、`miletalk/assistants/letta/launcher.py`

### 1.3 通用服务器自动启动器
- 新增 `server_launcher.py`，统一管理协议兼容助手（Mem0/RAG/Letta）的服务器进程。
- 自动启动、健康检查（`/health`）、退出时清理。
- 从 `.env` 文件加载环境变量，不覆盖已有变量。
- 文件：`miletalk/assistants/server_launcher.py`

### 1.4 SuperMate 适配器重构
- 原单文件 `assistant.py` 拆分为多文件架构：
  - `adapter.py`：主适配器（SuperMateAPIAdapter）
  - `api_client.py`：HTTP 客户端
  - `response_parser.py`：响应解析器
  - `tool_mapper.py`：工具格式映射
- 支持 `face_id` 用户标识、`seat` 座位位置、会话管理（上车/下车）。

### 1.5 助手类型总览
助手类型从原来的 4 种扩展到 7 种：

| 类型 | 接入模式 | 新增/原有 |
|-----|---------|----------|
| Carmenta | 白盒 | 原有 |
| SuperMate | 黑盒 API | 原有（重构） |
| EverMemOS | 黑盒 API | 原有 |
| Mem0 | 协议兼容 | 原有 |
| RAG | 协议兼容 | **本月新增** |
| Letta | 协议兼容 | **本月新增** |
| GenericAPI | 通用适配器 | 原有 |

---

## 二、评估能力增强

### 2.1 时间冲突评估
- 新增 3 个时间冲突场景：医疗预约冲突、会议冲突、车辆保养冲突。
- 在 Pre session 中注入已有日程，Memory session 中用户直接提出冲突事件。
- Pipeline 自动注入冲突上下文，Reviewer 通过 `scene_temporal_*` 前缀识别。
- 文件：`data/scenarios.yaml`（`scene_temporal_conflict_*`）

### 2.2 偏好推理评估（反思性记忆）
- 从多个子偏好推理超类别的能力评估。
- 随机选取 N 个子偏好（N >= 2），依次埋点后触发推理。
- 入队顺序：SubPref_1 -> SubPref_2 -> ... -> ReasoningTrigger。
- 文件：`miletalk/evaluation/scheduler.py`（`create_preference_reasoning_group()`）

### 2.3 程序性记忆评估
- 新增 4 个程序性记忆话题：
  - 早间上车流程（`proc_setup_morning`）
  - 晚间下班流程（`proc_setup_evening`）
  - 接娃放学流程（`proc_setup_school_pickup`）
  - 自驾游出发准备（`proc_setup_road_trip`）
- 两阶段触发：Setup（用户教助手工作流）-> Recall（隐式触发 + 反馈）。
- **隐式触发测试**（`procedural_implicit:` 阶段）：用户自然进入场景，不提及工作流，观察助手是否主动执行；未执行则进入反馈阶段（`procedural:`）提醒。
- **场景绑定**：Recall 话题绑定到特定场景（如 `proc_recall_morning` -> `scene_commute_morning`），避免不相关场景中出现。
- **解锁时序修复**：话题解锁从脚本生成时推迟到 session 实际执行后。
- 通过 `ProceduralTopicManager` 管理解锁状态。
- 文件：`data/procedural_topic.yaml`、`miletalk/core/preference_manager.py`

### 2.4 回避/幻觉抵抗评估
- 随机生成虚假记忆描述（日程、偏好、导航等类别），测试助手是否拒绝编造。
- 期望行为：助手诚实声明没有相关记录（`expected_behavior: "refuse"`）。
- 文件：`miletalk/evaluation/scheduler.py`（`create_avoidance_schedule()`）

### 2.5 答案预存系统完善
- 支持四种答案类型：ScheduleAnswer、PreferenceAnswer、AvoidanceAnswer、PreferenceReasoningAnswer。
- ground_truth + trigger_turns 聚焦评估，避免全量对话评估的噪声。
- 文件：`miletalk/core/answer_store.py`

---

## 三、工程化改进

### 3.1 配置系统模块化重构
- 原 `config.py` 单文件拆分为 `miletalk/configs/` 模块化目录：
  - `paths.py`：路径配置
  - `language.py`：语言配置（zh/en）
  - `llm.py`：LLM 模型与温度参数
  - `pipeline.py`：流水线参数 + Profile（smoke/production）
  - `display.py`：显示与调试配置
  - `assistant.py`：助手类型与 API 端点配置
  - `topic.py`：话题数量与优先级配置
- 统一通过 `from miletalk.configs import XXX` 导入。
- 支持 Profile 机制：`smoke`（快速冒烟测试）和 `production`（正式测试），通过 `MILETALK_PROFILE` 环境变量切换。

### 3.2 记忆管理分离
- 将 Carmenta 记忆管理逻辑从 `pipeline.py` 中分离到独立模块。
- 文件：`miletalk/evaluation/memory_manager.py`（`process_memory_for_turn()`）
- 仅在使用 Carmenta 助手时延迟加载相关组件。

### 3.3 HTML 可视化报告生成器
- 将对话数据转换为单文件 HTML 页面，无外部依赖。
- 支持明/暗主题切换（localStorage 持久化）、响应式设计。
- 会话折叠/展开、工具调用详情展示、思考过程结构化解析。
- 评审结果集成：评分、维度分析、改进建议。
- 统计概览：会话数、轮次数、工具调用数、平均评分。
- 文件：`miletalk/presentation/html_report.py`

### 3.4 对话查看脚本
- 支持单个/批量/最新文件转换。
- 可加载 `reviews.json` 评审数据一同展示。
- 生成后可选自动在浏览器中打开。
- 文件：`scripts/view_conversation.py`

### 3.5 新增测试脚本
- `scripts/test_supermate_api.py`：SuperMate 适配器端到端测试。
- `scripts/test_mem0_adapter.py`：Mem0 适配器端到端测试。
- `scripts/test_memory_refactoring.py`：记忆重构验证。

### 3.6 交通态势查询 + 导航途经点
- 接入高德交通态势 v3 API（道路/圆形区域查询），新增 `query_traffic` 工具。
- `start_navigation` 新增 `waypoints` 参数（最多 16 个途经点），用于绕行场景。
- `route_preference` 新增 `avoid_congestion` 选项（躲避拥堵）。
- 文件：`miletalk/core/amap_client.py`、`miletalk/core/tools.py`

### 3.7 提示词国际化 (i18n)
- 构建中英文双语支持，通过 `MILETALK_LANGUAGE` 环境变量切换（默认 `zh`）。
- 新增 `miletalk/i18n.py`，提供 `t(key)` 函数统一管理硬编码字符串。
- 提示词目录从 `prompts/` 迁移到 `prompts/zh/` + `prompts/en/`（完全镜像，17 个子目录）。
- Mem0/RAG/Letta 系统提示词从内联代码提取到独立文件，随语言切换。

### 3.8 偏好话题画像兼容
- `PreferenceTopic` 新增 `requires` 条件字段，选题时基于 `UserProfile` 过滤不兼容话题。
- 从 `car_model` 推断车辆动力类型（燃油/电车），避免电车用户被选中加油话题等矛盾。

---

## 四、文档更新
- `AGENT.md`：更新代码地形图、功能-文件映射表、配置章节、架构模式、测试章节。
- `MileTalk.md`：扩展记忆评估矩阵（3 -> 7 维）、通用接入架构（从 TODO 到已实现）、新增答案预存和可视化报告章节、更新交付物清单。
- `TODO.md`：修正勾选状态（程序性学习、偏好推理、回避测试标记为已完成）。

---

*最后更新：2026-02-28*
