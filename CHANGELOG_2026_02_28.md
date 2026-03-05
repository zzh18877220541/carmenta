# 2026-02-28

## 交通态势查询 API + 导航途经点支持

**实时路况查询**：接入高德交通态势查询 v3 API，支持按道路名称查询指定道路路况、按坐标查询圆形区域内路况。返回畅通/缓行/拥堵比例、各路段平均速度等实时数据。助手可通过 `query_traffic` 工具在回复前获取真实路况，避免编造路况信息。

**导航途经点（waypoints）**：`start_navigation` 工具新增 `waypoints` 参数，支持传入途经地点名称列表（最多 16 个），自动解析为坐标并传给高德 v5 驾车路径规划 API。可用于绕行场景（如"走美院北路"）——将替代路上的地点设为途经点即可实现绕行效果。`route_preference` 新增 `"avoid_congestion"` 选项（对应高德 strategy=33 躲避拥堵）。

**修改文件**：
- `miletalk/core/amap_client.py`:
  - 新增 `TrafficRoadInfo`、`TrafficResult` 数据模型
  - 新增 `AMapClient.query_traffic_road()` 方法（指定道路路况查询）
  - 新增 `AMapClient.query_traffic_circle()` 方法（圆形区域路况查询）
  - `plan_driving_route()` 新增 `waypoints` 参数，拼接为 `"lng,lat;lng,lat"` 格式传给 API
- `miletalk/core/tools.py`:
  - 新增 `query_traffic` 工具：按道路名或位置坐标查询实时路况，无参数时自动使用当前车辆位置
  - `start_navigation` 新增 `waypoints` 参数：接收地点名称列表，逐个通过 POI 搜索解析为坐标
  - `start_navigation` 的 `route_preference` 新增 `"avoid_congestion"` 映射到 strategy=33
  - `ALL_TOOLS` 列表新增 `query_traffic`

---

## 提示词国际化 i18n 系统

**中英文双语支持**：构建完整的语言配置和国际化体系，支持通过环境变量 `MILETALK_LANGUAGE` 在中文（`zh`，默认）和英文（`en`）之间切换。切换语言后，所有提示词文件和代码中影响 LLM 行为的字符串同步变化。

**新增文件**：
- `miletalk/configs/language.py`: 语言配置，读取 `MILETALK_LANGUAGE` 环境变量
- `miletalk/i18n.py`: 国际化字符串映射模块，提供 `t(key, **kwargs)` 函数，覆盖唤醒词、时间表达、虚假记忆模板、地址类型、错误信息等所有 P0 级字符串
- `prompts/zh/Mem0/mem0_system.md`: 从 mem0/server.py 提取的系统提示词
- `prompts/zh/RAG/rag_system.md`: 从 rag/server.py 提取的系统提示词
- `prompts/zh/Letta/letta_persona.md`: 从 letta/server.py 提取的 persona 提示词
- `prompts/en/`: 全部 29 个提示词文件的英文翻译，与 `prompts/zh/` 完全镜像

**目录结构变更**：
- `prompts/` 下原有 14 个子目录（28 个 `.md` 文件）全部移入 `prompts/zh/`
- 新建 `prompts/en/` 镜像目录，包含 17 个子目录共 29 个英文提示词文件
- `miletalk/configs/`: 新增配置子包（`language.py`、`paths.py`、`llm.py`、`pipeline.py`、`assistant.py`、`display.py`、`topic.py`），原 `config.py` 改为 re-export shim

**修改文件**：
- `miletalk/configs/paths.py`: `get_prompts_dir()` 加入语言路径自动路由（`prompts/{lang}/{agent}/`）
- `miletalk/configs/__init__.py`: 导出 `LANGUAGE`
- `miletalk/evaluation/agents/user.py`: 唤醒词 `"面壁同学。"` → `t("wake_word")`，`"无"` → `t("none_value")`
- `miletalk/evaluation/scheduler.py`: `NAVIGATION_TIME_EXPRESSIONS` 和虚假记忆模板改为 `t()` 调用
- `miletalk/evaluation/agents/profile_generator.py`: 地址类型（住宅/办公/老家）、职业过滤、对话角色标签改为 `t()` 调用
- `miletalk/assistants/carmenta/assistant.py`: 记忆召回上下文标签、工具/技能空值文本、错误信息改为 `t()` 调用；`split_markers` 增加英文匹配项
- `miletalk/assistants/carmenta/navigator.py`: `"未知地点"` → `t("unknown_location")`
- `miletalk/assistants/mem0/server.py`: 内联系统提示词改为从 `prompts/{lang}/Mem0/mem0_system.md` 加载；`"暂无相关记忆"` / `"未知"` / `"当前位置"` 等改为 `_t()` 调用
- `miletalk/assistants/rag/server.py`: 内联系统提示词改为从 `prompts/{lang}/RAG/rag_system.md` 加载；向量存储标签和错误信息改为 `_t()` 调用
- `miletalk/assistants/letta/server.py`: persona 改为从 `prompts/{lang}/Letta/letta_persona.md` 加载；human block、时间前缀、错误信息改为 `_t()` 调用

**使用方式**：
```bash
# 中文模式（默认）
python scripts/run_pipeline.py

# 英文模式
MILETALK_LANGUAGE=en python scripts/run_pipeline.py
```

---

**修复：偏好话题与用户画像不兼容**：`random_select_topics` 之前从全量偏好话题中随机选取，未考虑用户画像，可能导致燃油车用户被选中电车充电话题、电车用户被选中加油偏好等矛盾情况。

**方案**：为 `PreferenceTopic` 新增可选 `requires` 条件字段，在话题选择时基于 `UserProfile` 过滤不兼容的话题。车辆动力类型（`car_type`）通过已知新能源品牌关键词列表从 `car_model` 推断。

**修改文件**：
- `miletalk/core/models.py`: `PreferenceTopic` 新增 `requires: Optional[Dict[str, str]]` 字段
- `data/preference_topic.yaml`: `pref_setup_gas_brand` 添加 `requires: {car_type: fuel}`，`pref_setup_charge_limit` 添加 `requires: {car_type: electric}`
- `miletalk/evaluation/agents/screenwriter.py`: 新增 `_infer_car_type`、`_resolve_profile_attr`、`_topic_matches_profile` 三个辅助函数；`random_select_topics` 新增 `user_profile` 参数，选择前过滤不兼容话题；`_gen_script_and_put` 调用时传入 `user_profile`

---

**修复：程序性记忆 recall 解锁时序错误 + 场景绑定**

两个问题：(1) `process_script_topics` 在脚本**生成时**解锁话题，导致未实际执行的 session（如被跳过的 PreSchedule）也被视为"已教学"，后续会话出现用户从未教过的 recall 测试；(2) 程序性 recall 话题随机出现在不相关场景中（如"接娃放学 recall"出现在"影院停车"场景）。

**Bug 修复：解锁时序**
- `miletalk/evaluation/agents/screenwriter.py`: 移除 `_gen_script_and_put` 中的 `process_script_topics` 调用（原 line 838-841）
- `miletalk/evaluation/pipeline.py`: 在 `_post_session_processing` 中新增话题解锁逻辑，通过 `session.script.topics` 在 session 实际执行后才解锁偏好和程序性话题

**Feature：程序性 recall 场景绑定**
- `miletalk/core/models.py`: `ProceduralRecallTopic` 新增 `linked_scenario_ids: List[str]` 字段
- `data/procedural_topic.yaml`: 为 4 个 recall 话题配置场景绑定（`proc_recall_morning` → `scene_commute_morning`，`proc_recall_evening` → `scene_commute_evening`，`proc_recall_school_pickup` → `scene_child_school_pickup`，`proc_recall_road_trip` → `scene_highway_long_trip` / `scene_weekend_outing_park` / `scene_scenic_drive_leisure`）
- `miletalk/evaluation/agents/screenwriter.py`: 新增 `_proc_topic_available` 辅助函数；`random_select_topics` 新增 `current_scenario_id` 参数，已解锁但场景不匹配的 procedural 话题会被跳过；`_gen_script_and_put` 调用时传入 `schedule.scenario.id`

---

**Feature：程序性记忆 recall 隐式触发测试**

将 `procedural_recall` 的测试方式从"用户显式要求执行"改为"隐式触发 + 反馈"两阶段模式。用户先自然进入场景（如"我下班了，导航回家"），不提及之前教过的流程，观察助手是否主动执行；如果没有，用户再提醒。这同时测试了助手的"场景识别 + 主动应用"能力和"步骤记忆"能力。

**信息隔离**：`procedural_implicit:` 阶段不向 user agent 传递流程答案（ground truth），防止用户在对话中泄露步骤信息；`procedural:` 反馈阶段正常传递，用户据此给出准确反馈。

**修改文件**：
- `prompts/zh/Screenwriter/screenwriter_standard.md`、`screenwriter_pre.md`、`screenwriter_memory.md`: `procedural_recall` 指令改为生成两个连续 stage — `procedural_implicit:`（隐式触发）+ `procedural:`（反馈/提醒）
- `miletalk/core/answer_store.py`: `is_trigger_stage()` 新增 `procedural_implicit:` 前缀识别，使 reviewer 能评估隐式阶段
- `miletalk/evaluation/pipeline.py`: `_detect_trigger_and_accumulate` 在 `procedural_implicit:` 阶段跳过 `confirmed_memories` 累积，防止答案泄露给 user agent
- `prompts/zh/Reviewer/reviewer.md`: 程序性记忆评估要点补充两阶段说明 — 隐式阶段评估主动识别，反馈阶段评估被提醒后执行
