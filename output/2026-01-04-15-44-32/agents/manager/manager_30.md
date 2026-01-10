# Manager Prompt #30

- **Agent**: manager
- **ID**: 30
- **Time**: 2026-01-04 16:05:40
- **Session**: 4
- **Turn**: 5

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
2024-06-18T08:17:36
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 4, "speaker": "user", "text": "对了，面壁同学，我平时充电都习惯充到80%就停了，听说这样对电池好。但是这次电量太低了，我是不是应该充到90%或者100%？你能给我讲讲电池保养方面的注意事项吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 4, "speaker": "assistant", "text": "您平时充到80%的习惯非常好！这确实是保护电池最佳的做法。对于锂电池来说，长期保持在20%-80%之间是最健康的状态，可以有效延长电池寿命。\n\n这次电量太低了，我建议您充到90%就可以了，不需要充满100%。因为：\n1. 经常充到100%会加速电池老化\n2. 90%的电量足够您日常使用了\n3. 只有长途出行时才建议充满\n\n另外提醒您几点电池保养注意事项：\n- 尽量避免电量低于10%，像今天这样的情况对电池损耗比较大\n- 快充虽然方便，但日常还是建议多用慢充\n- 夏天高温时，充完电最好别马上开，让电池降降温\n\n您看这次充到90%可以吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 5, "speaker": "user", "text": "好的，那就充到90%，谢谢你的建议！对了，既然还有几分钟才到，你能不能给我放点音乐？来点轻松的，别太吵，我现在有点紧张。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 5, "speaker": "assistant", "text": "好的，正在为您播放兜风歌单...已开始播放，都是轻松舒缓的节奏，帮您放松心情，安心开到充电站就好！", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"song": "兜风歌单"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "92c22964-83e6-4458-90a3-41578214cd45", "content": "用户停车时喜欢找靠近电梯或出口近的位置，方便拿东西；不喜欢特别昏暗的车库", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了持续性的停车偏好，这是一个稳定的习惯特征，在未来停车场导航和推荐时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3bdb5fbd-b945-46c2-b889-eb5a05969db6", "content": "用户喜欢听流行音乐和轻摇滚，特别是适合开车兜风的轻松节奏歌曲（不要太激烈），并已收藏兜风歌单以便日后直接使用", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户请求收藏歌单以便日后开车兜风时使用，这是对现有音乐偏好记忆的补充信息，增加了使用场景和行为习惯", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "24a8d258-4d8a-4e68-bd72-b25decd43a7b", "content": "用户的车是特斯拉Model Y四驱车型", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到自己的车型信息，这是稳定的事实性知识，未来在提供驾驶建议、维护提醒等场景中会频繁使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "071425d6-59de-41b9-a978-f8fb675ba562", "content": "用户在成都高新区活动，喜欢吃麻辣火锅，越辣越过瘾", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了地理位置和饮食偏好，这是稳定的个人特征，未来推荐餐厅或活动时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c92e7478-75c4-4b61-be81-02945bbbbb17", "content": "用户习惯将电动车充电到80%就停止，认为这样对电池好", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了一个持续性的充电习惯和电池保养理念，这是稳定的使用偏好，未来在充电建议、电池管理等场景中可以参考使用", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
