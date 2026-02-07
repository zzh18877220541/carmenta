# 更新记录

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
