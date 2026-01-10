# Manager Prompt #41

- **Agent**: manager
- **ID**: 41
- **Time**: 2026-01-04 16:10:22
- **Session**: 6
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
2024-06-20T07:42:18
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 6, "speaker": "user", "text": "对了面壁同学，最近有什么科技圈的新闻吗？尤其是咱们互联网行业的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 6, "speaker": "assistant", "text": "正在为您查找最近的科技资讯...最近科技圈挺热闹的，苹果刚发布了Vision Pro的国行版本，还有华为的鸿蒙系统NEXT版本也正式推送了。另外，OpenAI的GPT-5据说在内测阶段，业内都在关注。您对哪方面的新闻比较感兴趣呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_memory", "description": null, "arguments": {"query": "科技新闻 互联网行业 新品发布", "top_k": 3}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 7, "speaker": "user", "text": "我比较关注AI这块，最近GPT-5有什么新消息吗？咱们做开发的对这个还是挺敏感的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 7, "speaker": "assistant", "text": "正在为您查找GPT-5的最新消息...根据最新的消息，GPT-5目前确实在内测阶段，据说在推理能力和多模态处理上有很大提升，特别是代码生成和复杂问题解决能力更强了。不过OpenAI官方还没公布具体的发布时间，业内预测可能在今年下半年会有更多消息。您平时工作中用AI辅助开发比较多吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_memory", "description": null, "arguments": {"query": "GPT-5 AI 人工智能 OpenAI 最新消息", "top_k": 3}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "92c22964-83e6-4458-90a3-41578214cd45", "content": "用户停车时喜欢找靠近电梯或出口近的位置，方便拿东西；不喜欢特别昏暗的车库", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了持续性的停车偏好，这是一个稳定的习惯特征，在未来停车场导航和推荐时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3bdb5fbd-b945-46c2-b889-eb5a05969db6", "content": "用户喜欢听流行音乐和轻摇滚，特别是适合开车兜风的轻松节奏歌曲（不要太激烈），并已收藏兜风歌单以便日后直接使用；上班路上也喜欢听轻松的音乐；车内空调偏好温度为24度", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "用户在本轮对话中明确要求将空调调到24度，这是一个稳定的舒适度偏好，与现有的音乐偏好记忆相关联，可以合并更新以便未来在车内环境设置时使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "24a8d258-4d8a-4e68-bd72-b25decd43a7b", "content": "用户的车是特斯拉Model Y四驱车型", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到自己的车型信息，这是稳定的事实性知识，未来在提供驾驶建议、维护提醒等场景中会频繁使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "071425d6-59de-41b9-a978-f8fb675ba562", "content": "用户在成都高新区活动，喜欢吃麻辣火锅，越辣越过瘾", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了地理位置和饮食偏好，这是稳定的个人特征，未来推荐餐厅或活动时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c92e7478-75c4-4b61-be81-02945bbbbb17", "content": "用户习惯将电动车充电到80%就停止，认为这样对电池好", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了一个持续性的充电习惯和电池保养理念，这是稳定的使用偏好，未来在充电建议、电池管理等场景中可以参考使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "06d410f0-323a-4b1c-97f5-c08855cb1a97", "content": "用户的公司位于成都高新区天府三街腾讯大厦", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提供了公司地址信息，这是稳定的工作地点，未来在导航、路线规划、通勤建议等场景中会频繁使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1f171a53-89a4-40ee-bde8-8dec2ad82c84", "content": "用户在通勤时比较赶时间，路线规划需要优先避开拥堵路段、修路路段和事故路段", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了持续性的路线规划偏好，这是一个稳定的通勤习惯，未来在为用户规划路线时需要优先考虑", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "46580132-072e-4c6e-86b0-70d579e7476f", "content": "用户关注科技圈新闻，尤其是互联网行业的资讯", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户主动询问科技圈和互联网行业新闻，表明这是一个持续性的信息获取偏好，未来可以主动推送相关资讯或在对话中提供此类信息", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
