# Manager Prompt #8

- **Agent**: manager
- **ID**: 8
- **Time**: 2025-12-30 18:08:21
- **Session**: 1
- **Turn**: 8

---

## Prompt Content

### [HUMAN]

你是一个智能记忆管理系统。请按照以下2个步骤分析对话内容并管理记忆：

# 步骤1: 记忆分类和提取

从对话中提取有价值的信息，并分类为以下两种记忆类型：

## A. 情节记忆 (Episodic Memory) - 标签: "episodic"
- **定义**: 发生在某个具体时间点的单一事件或体验。
- **例子**: 
    - "我**下周三**有一个会需要早到公司。"
    - "我**明天**要去看电竞比赛。"
- **冲突处理**: 相同话题但不同时间 → 添加新记忆（保留时间线）

## B. 语义记忆 (Semantic Memory) - 标签: "semantic"  
- **定义**: 稳定的知识或特征，通常不随时间变化的事实
- **特征**: 描述持续性的偏好、知识、特征，可复现
- **例子**:
    - "**我通常在周末**会去健身房锻炼。" (一个在特定条件下会反复触发的习惯。)
    - "**我不吃**辣的食物。" (一个持续性的饮食偏好，不限时间。)
    - "**我的狗**很怕打雷的声音。" (一个关于家庭成员的、长期稳定的特征。)
- **冲突处理**: 相同话题但不同时间 → 更新现有记忆（保持最新状态）

# 步骤2: 记忆操作决策

根据记忆类型和现有记忆，决定操作：

**价值判断原则**
提取信息并记忆的目的是为了更好的服务用户，因此在提取记忆之后必须经过价值判断：
- 这条记忆是否在以后存在使用的可能性。如果认为不会使用，则直接输出NoOp

**工具调用与记忆管理**
⚠️ **重要**：即使助手调用了类似 `save_preference`、`save_memory`、`add_schedule` 等"保存"类型的工具，你仍然需要执行记忆操作。
- 工具调用只是助手的**行为模拟**，并没有真正保存到记忆系统
- **你是唯一负责记忆存储的系统**，不要因为看到工具调用就输出 NoOp
- 如果对话中包含有价值的信息，无论助手是否调用了工具，都应该执行相应的记忆操作

## 操作类型：

### 1. **AddMemory**: 添加新记忆
- **情节记忆**: 总是添加新记忆（保留时间线）
    - 情节记忆格式: AddMemory(content="内容", retention_type="episodic", reason="添加原因", create_at="YYYY-MM-DD", update_at=None, invalid_at=“YYYY-MM-DD")
- **语义记忆**: 仅当没有相关现有记忆时添加
    - 语义记忆格式: AddMemory(content="内容", retention_type="episodic", reason="添加原因", create_at="YYYY-MM-DD", update_at=None, invalid_at=None)

### 2. **UpdateMemory**: 更新现有记忆
- **情节记忆**: 通常不更新（除非是对同一事件的补充描述）
- **语义记忆**: 当新信息与现有记忆冲突或补充时更新
- 格式: UpdateMemory(memory_id="现有记忆ID", content="更新后内容", retention_type="semantic", reason="更新原因", update_at="YYYY-MM-DD")

### 3. **DeleteMemory**: 删除过时记忆
- 当信息明确错误或过时时使用
- 格式: DeleteMemory(memory_id="记忆ID", reason="删除原因")

### 4. **NoOp**: 无操作
- 当对话中没有值得记忆的信息时使用
- 格式: NoOp(reason="不操作原因")


请按照以上2步骤仔细分析，先通过可复现性测试分类记忆类型，只允许返回操作指令，不要返回任何其他内容，包括解释或评论。确保每个操作都符合记忆管理原则。
以下是当前对话时间、上一轮对话（作为上下文）、本轮对话以及当前所有记忆：

<TIME>
2024-06-15T08:42:35
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 7, "speaker": "user", "text": "场馆的事回头再看吧。对了，孩子在车上老坐不住，面壁同学，帮我放一点他平时爱听的儿歌歌单吧，让他安静一会儿。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 7, "speaker": "assistant", "text": "好的，正在为您播放儿歌歌单...已开始播放，希望小朋友喜欢。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"song": "儿歌歌单"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 8, "speaker": "user", "text": "儿歌挺好，孩子听着能消停点。对了面壁同学，我看今天这外面太阳挺大的，帮我查查滨江区现在的气温是多少？我得看看待会儿下车的时候，孩子穿这身卫衣会不会太热了，需不需要给他换件薄点的T恤。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 8, "speaker": "assistant", "text": "正在为您查询滨江区的实时气温...已查询到，当前滨江区气温28度，确实有点热。孩子穿卫衣的话下车可能会出汗，建议您给他换件薄T恤会更舒服一些。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_city_weather", "description": null, "arguments": {"adcode": "330108"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "03577966-8ae2-4e62-b4ba-804843a1d0a2", "content": "2024年6月18日早上8点40分左右，需要送表弟去萧山国际机场，航班号CA1703，10点半起飞", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求记录的具体时间事件，需要提前提醒", "time_normalized": false}, "invalid_at": "2024-06-18T00:00:00", "vector": null}, {"id": "7c8abe14-29d5-425e-bc5e-563be5f1d5d4", "content": "瑞思少儿中心位于滨江区星耀城二期，丹枫路和江晖路交叉口", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提供的常去地点信息，未来可能需要再次导航", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "a257eb47-84ff-41e1-b0d4-fcf09429f4d6", "content": "2024年6月15日下午，需要送老婆去上海浦东国际机场，航班号MU511", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求记录的具体时间事件，需要提前提醒且不要与送表弟的事混淆", "time_normalized": false}, "invalid_at": "2024-06-15T00:00:00", "vector": null}, {"id": "b5585f28-f211-4b9c-b0d2-54508f83915c", "content": "用户的老婆", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "记录家庭成员关系信息，便于未来对话中理解上下文", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "19b8d3fe-a773-4c39-ba4e-c73c1dfb498a", "content": "用户的孩子在瑞思上英语课，最近进步很大，能主动开口说长句子", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "记录孩子的学习情况和成长进展，便于未来对话中提供个性化建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fb25fa2f-aa3d-4d76-be4f-0908c8341fbd", "content": "用户有一个孩子，正在上学年龄，在车上坐不住，平时爱听儿歌", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "补充孩子的行为特征和音乐偏好信息，便于未来提供个性化服务", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
