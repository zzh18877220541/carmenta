# Manager Prompt #9

- **Agent**: manager
- **ID**: 9
- **Time**: 2025-12-30 18:28:48
- **Session**: 1
- **Turn**: 9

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
2024-06-15T22:28:17
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 8, "speaker": "user", "text": "面壁同学，说到深夜开车，我发现自己其实挺喜欢这种安静的感觉的。你说奇怪不奇怪，白天我喜欢听节奏感强的流行音乐和电子音乐，但晚上开车反而更喜欢舒缓的。可能是因为夜里人的心境不一样吧，你觉得呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 8, "speaker": "assistant", "text": "一点也不奇怪，深夜的静谧确实会让人的感官变得敏锐，这时候舒缓的旋律就像温和的陪伴。我已经帮您记下这个习惯了。不过我也很好奇，您白天状态满格的时候，喜欢听哪些歌手或者什么曲风的流行和电音来带节奏呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户在深夜驾驶时更倾向于听舒缓的音乐，而白天则喜欢节奏感强的流行音乐和电子音乐。", "category": "music", "tags": ["深夜驾驶", "音乐偏好", "心境"]}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 9, "speaker": "user", "text": "哈哈，面壁同学，你刚才说到等停下车再给我讲Vision Pro的黑科技，我突然想起一个段子。你知道吗，前两天我们团队有个程序员，他戴着VR眼镜在工位上调代码，结果站起来的时候忘了自己还在现实世界，直接撞到了柱子上。大家都笑他说这是'沉浸式Bug修复'，哈哈哈。你说这算不算是科技发展太快，人类适应不过来啊？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 9, "speaker": "assistant", "text": "哈哈哈，这确实是‘物理级’的沉浸式体验啊！看来这位程序员大哥是把‘代码即世界’贯彻到底了。不过说正经的，深夜开车可千万别‘沉浸’在困意里，咱们还是得保持现实感。我给您讲个轻松的：有个程序员感冒了，去看医生，医生问他：‘你哪里不舒服？’ 程序员说：‘医生，我感觉我现在的状态码是502，网关错误，身体和大脑的连接好像断了。’ 咱们现在可得保持200 OK的状态，安全到家哦！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "df6a71d4-7c74-4e9c-97f1-be3cec126c71", "content": "2024年6月19日（周三）(2024-06-19)晚上10点半有医院预约：浙江省人民医院消化内科，李医生，预约号HZ20240619-1028", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求记录的具体时间点的医院预约事件", "time_normalized": true}, "invalid_at": "2024-06-19T00:00:00", "vector": null}, {"id": "3593ee46-14aa-4cdc-b524-ed4e97ad0e93", "content": "用户关注科技圈动态，特别是苹果Vision Pro产品线的发展，对空间计算和AI集成等前沿技术感兴趣", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了对科技产品的持续关注和兴趣，这是一个稳定的个人特征和偏好，有助于未来提供相关话题和服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "da176b97-ff41-4304-89e1-f69c79978b62", "content": "用户是一个15人技术团队的技术经理，在团队管理中遇到工作节奏同步、时间管理和任务分配方面的困扰", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户的职业角色和当前面临的管理挑战是稳定的个人信息，有助于未来提供针对性的建议和支持", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3137a254-3b04-47d1-977c-3c96bb3706c6", "content": "用户音乐偏好：白天喜欢节奏感强的流行音乐和电子音乐，深夜开车时更喜欢舒缓的音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了稳定的音乐偏好模式，这是一个可复现的、与特定场景相关的持续性偏好，有助于未来提供个性化的音乐推荐和服务", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
