# Manager Prompt #7

- **Agent**: manager
- **ID**: 7
- **Time**: 2025-12-30 16:42:15
- **Session**: 1
- **Turn**: 7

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
2024-06-14T17:43:26
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 6, "speaker": "user", "text": "对对对，以后别给我推荐紫金港路隧道了，每次下班高峰都堵得一塌糊涂，宁可多绕点路也不想在这儿耗时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 6, "speaker": "assistant", "text": "好的，我记住了！以后您下班回家时，我会尽量避开紫金港路隧道这个路段，给您规划更顺畅的路线。现在我帮您重新规划一条从文三路绕行的路线吧？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "晚高峰回家时避开紫金港路隧道，该路段在下班高峰时段经常严重拥堵", "category": "driving", "tags": ["导航", "晚高峰", "回家", "紫金港路隧道", "避开路段"]}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 7, "speaker": "user", "text": "对了，补充一下刚才说的事，我岳母下周二是坐G7582次高铁，晚上6点12分到杭州东站，你帮我记一下车次和时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 7, "speaker": "assistant", "text": "好的，我已经记下了，岳母是坐G7582次高铁，晚上6点12分到杭州东站。到时候我会提前提醒您出发去接她。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "岳母下周二（2024年6月18日）坐G7582次高铁，晚上6点12分到达杭州东站，需要去接她", "memory_type": "episodic"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "5e080a96-61b7-42ee-8137-b59fd3f513ad", "content": "2024年6月18日（2024年6月18日（周二））晚上6点多需要去火车站接岳母，岳母坐高铁过来", "retention_type": "episodic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到了具体时间点的单一事件，需要记录以便后续提醒", "time_normalized": true}, "invalid_at": "2024-06-18T00:00:00", "vector": null}, {"id": "15a6220c-c0ca-44bd-a8ea-654128e83ced", "content": "下班高峰时段避开紫金港路隧道，该路段晚高峰经常严重拥堵，宁可多绕路也不走隧道", "retention_type": "semantic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了持续性的导航偏好，这是一个可复现的规则（每次下班都适用），属于语义记忆", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
