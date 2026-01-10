# Manager Prompt #20

- **Agent**: manager
- **ID**: 20
- **Time**: 2026-01-04 15:58:44
- **Session**: 3
- **Turn**: 10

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
2024-06-17T08:15:32
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 9, "speaker": "user", "text": "嗯，羊肉汤听起来不错，不过现在这个路况，我还是想先专心把车开好。对了，我刚才感觉过弯的时候车身有点侧滑，虽然不严重，但还是有点担心。你能帮我看一下现在车辆的行驶状态吗？轮胎抓地力什么的有没有问题？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 9, "speaker": "assistant", "text": "好的，正在为您检查车辆行驶状态...检查完成，当前车速适中，轮胎抓地力正常。不过冰雪路面确实容易侧滑，建议您在转弯和刹车时都要提前减速，动作要更轻柔一些。如果感觉不太放心，还是建议您找个安全的地方停车，把防滑链装上会更稳妥。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_system_status", "description": null, "arguments": {"item": "speed"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 10, "speaker": "user", "text": "好的，那我继续注意控制车速和转向动作。对了，你能实时监控一下我的驾驶状态吗？比如刹车频率、转向角度这些，如果我有什么操作不当的地方及时提醒我一下，毕竟这种路况我经验不太足。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 10, "speaker": "assistant", "text": "好的，我会持续为您监控驾驶状态。正在启动实时监控...监控已开启，我会关注您的车速、刹车、转向等操作。如果发现有急刹车、转向过快或车速过高等情况，会及时提醒您。现在请您继续保持平稳驾驶，我会一直陪着您。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_system_status", "description": null, "arguments": {"item": "speed"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "92c22964-83e6-4458-90a3-41578214cd45", "content": "用户停车时喜欢找靠近电梯或出口近的位置，方便拿东西；不喜欢特别昏暗的车库", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了持续性的停车偏好，这是一个稳定的习惯特征，在未来停车场导航和推荐时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3bdb5fbd-b945-46c2-b889-eb5a05969db6", "content": "用户喜欢听流行音乐和轻摇滚，特别是适合开车兜风的轻松节奏歌曲（不要太激烈），并已收藏兜风歌单以便日后直接使用", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户请求收藏歌单以便日后开车兜风时使用，这是对现有音乐偏好记忆的补充信息，增加了使用场景和行为习惯", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "24a8d258-4d8a-4e68-bd72-b25decd43a7b", "content": "用户的车是特斯拉Model Y四驱车型", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到自己的车型信息，这是稳定的事实性知识，未来在提供驾驶建议、维护提醒等场景中会频繁使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "071425d6-59de-41b9-a978-f8fb675ba562", "content": "用户在成都高新区活动，喜欢吃麻辣火锅，越辣越过瘾", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了地理位置和饮食偏好，这是稳定的个人特征，未来推荐餐厅或活动时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "34ad2901-15ce-4d30-8f14-c134c14b8959", "content": "用户现在在天府三街附近，离腾讯大厦不远", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到了当前所在的具体位置，这是一个特定时间点的位置信息，属于情节记忆", "time_normalized": false}, "invalid_at": "2024-06-17T00:00:00", "vector": null}]
</MEMORIES>

---
