# Manager Prompt #10

- **Agent**: manager
- **ID**: 10
- **Time**: 2026-01-04 15:51:23
- **Session**: 2
- **Turn**: 6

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

**时间管理**
- 对于情节记忆，`invalide_at`（过期时间）的设定原则是：在过期时间之前情节记忆都有效，在此之后过期或者无效
    - 用户在 2025 年 9 月 17 号腹痛，那么过期时间就是 2025 年 9 月 17 号
    - 用户要在 2024 年 2 月 9 号开会，那么过期时间就是 2024 年 2 月 9 号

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


请按照以上2步骤仔细分析，只允许返回操作指令，不要返回任何其他内容，包括解释或评论。确保每个操作都符合记忆管理原则。
以下是当前对话时间、上一轮对话（作为上下文）、本轮对话以及当前所有记忆：

<TIME>
2024-06-16T15:27:43
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 5, "speaker": "user", "text": "好的，音乐已经开始播放了。不过我平时其实更喜欢听流行音乐或者轻摇滚，你能不能给我换一些这种风格的歌？最好是那种适合开车兜风听的，节奏不要太激烈，轻松一点的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 5, "speaker": "assistant", "text": "好的，我记住了您的音乐偏好！马上为您切换到适合开车兜风的流行和轻摇滚歌单，都是节奏轻松不激烈的那种。这样边开车边听会很惬意，既有节奏感又不会太吵闹，特别适合现在这种放松的氛围。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "喜欢听流行音乐和轻摇滚，适合开车兜风的轻松节奏歌曲，不要太激烈", "category": "music", "tags": ["流行音乐", "轻摇滚", "开车", "兜风", "轻松"]}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 6, "speaker": "user", "text": "这个歌单不错啊，节奏刚刚好。对了，你能不能帮我把这个歌单收藏一下？以后我开车兜风的时候就直接放这个歌单，省得每次都要重新找。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 6, "speaker": "assistant", "text": "好的，我已经帮您收藏了这个歌单！以后您开车兜风的时候，直接告诉我\"播放兜风歌单\"就可以了，非常方便。这样就不用每次都重新找歌啦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "用户希望收藏当前播放的流行音乐和轻摇滚兜风歌单，以便以后开车兜风时直接使用"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "92c22964-83e6-4458-90a3-41578214cd45", "content": "用户停车时喜欢找靠近电梯或出口近的位置，方便拿东西；不喜欢特别昏暗的车库", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了持续性的停车偏好，这是一个稳定的习惯特征，在未来停车场导航和推荐时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3bdb5fbd-b945-46c2-b889-eb5a05969db6", "content": "用户喜欢听流行音乐和轻摇滚，特别是适合开车兜风的轻松节奏歌曲，不要太激烈", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了音乐偏好，这是一个持续性的兴趣特征，未来播放音乐时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
