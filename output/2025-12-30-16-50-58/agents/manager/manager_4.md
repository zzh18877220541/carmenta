# Manager Prompt #4

- **Agent**: manager
- **ID**: 4
- **Time**: 2025-12-30 16:52:58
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
2024-06-18T07:43:12
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 3, "speaker": "user", "text": "这雨确实挺大的，路上开车得小心点。对了，下周日我要去看一场比赛，6月23号早上8点多，在黄龙体育中心。你帮我记一下，到时候提醒我早点出发，那边停车可能不太好找。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 3, "speaker": "assistant", "text": "好的，我已经帮您记下了，6月23号早上8点在黄龙体育中心看比赛。我会提前一小时提醒您出发，这样有充足的时间找停车位。今天路上积水可能比较多，咱们还是先安全到公司吧，您需要我帮您规划避开积水路段的路线吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "黄龙体育中心看比赛", "start_time": "2024-06-23 08:00:00", "location": "黄龙体育中心", "note": "需要提前出发，停车可能不好找", "reminder_minutes": 60}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 4, "speaker": "user", "text": "好的，那你帮我规划一下去公司的路线吧，从潮韵公馆到阿里巴巴西溪园区，尽量避开容易积水的路段。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 4, "speaker": "assistant", "text": "正在为您规划从潮韵公馆到阿里巴巴西溪园区的路线，已避开积水路段...规划完成！建议走文一西路转余杭塘路，全程约12公里，预计25分钟到达。这条路线避开了容易积水的天目山路低洼路段，路况较好。出发前记得打开除雾功能哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"origin": "潮韵公馆", "destination": "阿里巴巴西溪园区"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "2cae412d-e32a-4243-bf1f-b7c6f0da0cbc", "content": "2024年6月23日早上8点在黄龙体育中心看比赛，需要提前出发因为停车不好找", "retention_type": "episodic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到下周日（6月23号）有一场比赛的具体安排，这是一个发生在特定时间点的单一事件", "time_normalized": false}, "invalid_at": "2024-06-23T00:00:00", "vector": null}]
</MEMORIES>

---
