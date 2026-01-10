# Manager Prompt #4

- **Agent**: manager
- **ID**: 4
- **Time**: 2025-12-30 15:24:57
- **Session**: 1
- **Turn**: 4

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
2024-06-15T08:27:34
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 3, "speaker": "user", "text": "嗯，通风就不用了，金毛味道还好。对了，我要带它去宠物医院体检，是去滨江区的瑞鹏宠物医院，你能帮我规划一下路线吗？听说有些地方不让带宠物，帮我避开那些区域。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 3, "speaker": "assistant", "text": "好的，正在为您查询滨江区瑞鹏宠物医院的位置并规划避开限宠区域的路线...已查询到医院位置，正在规划路线，全程约15公里，预计25分钟到达，已为您避开了市中心商业区等限宠区域，可以放心带金毛出行。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_position", "description": null, "arguments": {"keyword": "滨江区瑞鹏宠物医院"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 4, "speaker": "user", "text": "好的，那就直接去瑞鹏吧。对了面壁同学，我跟你说一下，明天早上我要去机场接我老婆，她是CA1823航班，早上8点半左右到杭州萧山机场T3航站楼，你能帮我记一下吗？到时候提醒我别迟到了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 4, "speaker": "assistant", "text": "好的，已经帮您记下了！明天早上8点半您老婆的CA1823航班会到达萧山机场T3航站楼，我会提前一小时提醒您出发，保证不会迟到。现在咱们先去瑞鹏宠物医院给金毛体检吧！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "机场接老婆", "start_time": "2024-06-16 07:30:00", "end_time": "2024-06-16 09:00:00", "description": "CA1823航班，早上8点半左右到达杭州萧山机场T3航站楼", "location": "杭州萧山机场T3航站楼", "reminder_minutes": 60}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "6a2d090a-fd82-440c-be07-a3b1dc91ba9c", "content": "用户养了一只金毛犬（中型犬），性格乖巧", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户提供了宠物的具体品种、体型和性格特征，这些是长期稳定的信息，更新现有记忆以保持最新和完整的宠物信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "8e65ba7f-1bcc-432b-ac4b-5bd91e90d23c", "content": "用户需要带金毛去滨江区瑞鹏宠物医院体检", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在特定时间点的单一事件，用户计划带宠物去特定医院体检", "time_normalized": false}, "invalid_at": "2024-06-15T00:00:00", "vector": null}]
</MEMORIES>

---
