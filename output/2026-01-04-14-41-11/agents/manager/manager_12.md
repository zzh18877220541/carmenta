# Manager Prompt #12

- **Agent**: manager
- **ID**: 12
- **Time**: 2026-01-04 14:52:11
- **Session**: 2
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
2024-06-16T16:24:38
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 4, "speaker": "user", "text": "我平时比较喜欢流行音乐和轻电子，开车的时候听起来挺带劲的。不过今天想放松一下，你有什么歌手或者歌单推荐吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 4, "speaker": "assistant", "text": "既然您喜欢流行和轻电子，那我推荐几个很适合兜风的：比如陈奕迅、林俊杰这类流行歌手的慢歌都很不错，像《十年》《当你》这些；轻电子方面可以试试Odesza、RÜFÜS DU SOL的作品，节奏舒缓但又有层次感。另外还有专门的\"公路兜风\"\"下午茶音乐\"这类歌单，都挺适合现在这种放松的氛围。您想听哪种风格呢？我可以帮您切换。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 5, "speaker": "user", "text": "听起来不错！对了，你们这个音乐推荐挺智能的，那如果我晚上开车或者下雨天的时候，你会推荐不一样的音乐吗？我感觉不同天气和时间段，听歌的心情也挺不一样的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 5, "speaker": "assistant", "text": "是的！我们的音乐推荐会根据时间、天气、驾驶场景等因素智能调整。比如晚上开车时，我会推荐一些更舒缓宁静的音乐，像是爵士、轻柔的钢琴曲，营造放松的氛围；而雨天的话，会偏向一些有意境的歌曲，比如带点忧郁感的民谣或者轻柔的电子音乐。对了，您晚上开车或者雨天驾驶时，更喜欢听什么类型的音乐呢？这样我可以为您定制更精准的推荐。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "835d4202-3e2c-42f8-9451-25e9a17200bb", "content": "用户有一只狗，这只狗比较怕热", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户明确提到'我家狗子比较怕热'，这是关于其宠物的长期稳定特征，需要更新现有记忆以补充完善", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "dab81f05-937e-4665-afa8-d36a17947a6c", "content": "用户的狗第一次去宠物公园", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户狗狗第一次去宠物公园的特定事件，具有明确的时间性和单次性特征", "time_normalized": false}, "invalid_at": "2024-06-16T00:00:00", "vector": null}, {"id": "f0326e4f-0079-4049-9892-4ec7d4dd9841", "content": "用户养了一只金毛犬（大型犬）", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确说明家里养的是金毛，属于大型犬，这是关于宠物的稳定特征信息，需要补充到现有宠物记忆中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e74a2002-62ef-4436-95f4-901bb5deb5c9", "content": "用户偏好车内温度20度", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表示'现在温度20度我感觉挺舒服的'，这是关于其温度偏好的稳定信息，对未来车辆温控设置有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "ecf8610f-55ac-4ecf-be06-61b84e0614ee", "content": "用户居住在杭州西湖区", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到'我现在在西湖区家附近'，表明其居住地在杭州西湖区，这是稳定的地理位置信息，对未来提供本地化服务有价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d5d2b6e8-0175-4098-8071-feeddfcb5a1e", "content": "用户喜欢开车兜风来放松心情，偏好湖边或山路等风景路线", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了通过开车兜风来换心情、呼吸新鲜空气的需求，并明确偏好湖边或山路风景，这是其休闲放松的稳定偏好，对未来推荐活动有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "341f98ac-ee44-4b32-9b58-ffce468fca2f", "content": "用户平时喜欢流行音乐和轻电子音乐，开车时觉得带劲；兜风放松时偏好舒缓轻松的音乐", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户补充说明了平时音乐偏好（流行和轻电子），这是对现有兜风音乐偏好记忆的重要补充和完善", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
