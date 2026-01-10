# Manager Prompt #54

- **Agent**: manager
- **ID**: 54
- **Time**: 2025-12-30 19:31:38
- **Session**: 6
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
2024-06-20T06:41:22
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 4, "speaker": "user", "text": "我现在在家里，西湖区文三路这边。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 4, "speaker": "assistant", "text": "正在为您规划从西湖区文三路到滨江区江南大道3888号小鹏汽车4S店的路线...已规划完成！推荐路线全程约15公里，目前路况良好，预计行驶时间25分钟左右。建议您7点05分左右出发比较合适，这样可以提前到达，有充足的时间办理试驾手续。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"start_lat": 30.2797, "start_lon": 120.1306, "end_lat": 30.2098, "end_lon": 120.2107}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 5, "speaker": "user", "text": "说起来，我这次主要是想看看G9的智能驾驶表现怎么样。我现在开的是P7，XPILOT已经用得挺顺手了，不知道G9上的新系统会有什么提升？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 5, "speaker": "assistant", "text": "您用P7的XPILOT体验应该很不错！G9搭载的是XNGP智能辅助驾驶系统，相比P7有不少升级。首先硬件上用了双激光雷达，感知能力更强了，尤其是在复杂路况下的识别更准确。软件层面XNGP支持高速和城市NGP，可以自动变道、上下匝道，城区里也能自动过红绿灯、避让行人。您今天试驾正好可以重点体验一下，看看和P7的XPILOT比起来，在流畅度和智能决策上有什么不同的感受。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "087e81b9-248f-447f-9416-1c8cddb75a1f", "content": "用户的公司地址是杭州市滨江区网商路699号阿里巴巴园区", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提供了公司地址信息，这是一个稳定的、可复现的事实信息，未来可能需要用于导航、通勤规划等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fff4b1a3-b06d-461d-98c8-43598af3e5af", "content": "用户在2024年6月20日早上7点半有试驾小鹏G9的安排，地点在杭州市滨江区江南大道3888号小鹏汽车4S店", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在特定时间点的单一事件，具有明确的时间、地点和活动内容，属于情节记忆，未来可用于提醒和日程管理", "time_normalized": false}, "invalid_at": "2024-06-20T00:00:00", "vector": null}, {"id": "4bcfef03-93d3-45b3-8316-9339485579cf", "content": "用户喜欢听流行音乐和电子音乐，喜欢的歌手包括周杰伦、林俊杰、Marshmello、Alan Walker。开车时喜欢听这类音乐。晚上开车时偏好轻松、舒缓的轻音乐，不喜欢太吵的音乐。在停车找车位时喜欢听轻松舒缓的音乐。洗车时也喜欢听轻松的流行音乐或电子音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户在洗车场景下主动要求播放轻松的流行音乐或电子音乐，这是对音乐偏好记忆的场景化补充，属于持续性偏好特征", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d077f72b-d36c-43d3-8a26-e2f3be684c91", "content": "用户居住在某小区，该小区有地下车库和地面停车场，用户的固定车位在地下车库B2区域。地下车库光线暗、柱子多、车位紧且不规则，属于复杂停车场景。用户习惯倒车入库停车，需要特别注意左侧的柱子（曾经差点蹭到）。周末回来晚时，旁边车位的车停得歪歪扭扭会导致空间紧张，B2层经常有临时停的车占了通道，需要小心绕行。用户习惯停地下车库，不喜欢停地面车位，因为夏天地面车位太晒，车内温度会太高。用户的车位配有地锁装置，停车前需要确认地锁状态（升起或降下）以避免碰撞", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户描述了自己小区地下车库的具体特征（光线暗、柱子多、车位不规则），这是对现有停车环境记忆的重要补充，属于持续性的环境特征", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f5d83083-a363-472f-920b-254c3088bd3d", "content": "用户偏好的车内空调温度是23度", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求将空调调至23度，这可能反映其舒适温度偏好，属于可复现的个人偏好设置，未来可用于自动调节车内环境", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "68c1b174-3dae-4b0d-8532-8cb1f3de8d19", "content": "用户从事技术工作，关注新兴行业（如智能停车领域）的职业发展机会", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户透露自己是做技术的，并且会关注新兴行业的发展，这是关于用户职业背景和兴趣方向的稳定信息，未来在推荐内容、话题讨论时可能有用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1634d409-30ea-4563-af4e-72bb456842ae", "content": "用户居住的小区地下车库B2区域的充电桩配置不足，物业曾承诺给每个固定车位配充电桩但至今未完全兑现。用户驾驶小鹏P7电动车，对小区充电桩配置问题表示关注", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户小区充电设施现状和用户车辆类型的重要信息，补充了现有的小区停车环境记忆。用户驾驶电动车（小鹏P7）且面临充电桩不足问题，这是持续性的环境特征和用户需求，未来在讨论充电、续航、出行规划等场景时可能需要使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "72261261-fc6e-4cbe-83b2-7bbfd09af796", "content": "用户的工作地点在滨江区网商路", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到'刚下班'且在网商路，结合已有记忆中的公司地址（滨江区网商路699号阿里巴巴园区），确认了工作地点信息。这是稳定的地理位置信息，未来可用于通勤路线规划、附近服务推荐等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d362ab76-e025-45f9-bc88-3d072c1675a2", "content": "用户驾驶的小鹏P7配备有自动洗车模式功能，该功能可以在进洗车房前自动关闭车窗、天窗，并关闭传感器以避免误触发。用户已开始使用此功能", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户在本轮对话中要求助手帮忙开启洗车模式，表明用户已从'一直未使用过'转变为开始使用该功能，需要更新使用状态", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "dadb6122-0eaf-4338-9370-1a768acdfd2b", "content": "用户停车时偏好宽敞的车位，不喜欢太窄的车位，因为车比较长（小鹏P7）", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了停车时对车位宽度的偏好，这是一个持续性的停车习惯和需求，与车辆尺寸相关，未来在推荐停车场或停车位时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "67698b8c-b503-4cdd-88ee-393689ef027c", "content": "用户驾驶小鹏P7已有一年多时间，总结了电动车洗车的经验，认为电动车洗车需要注意细节，不像油车那么随意", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户分享了关于电动车洗车的经验认知，这是一个持续性的知识和使用习惯，补充了用户对电动车使用的理解，未来在洗车场景下可能需要使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "14854600-c9c0-4be0-8fa9-b46620b9210e", "content": "用户洗车后有检查充电口盖的习惯，每次洗完车都会专门检查一遍，确保盖子扣紧", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确描述了洗车后检查充电口的习惯行为，这是一个持续性的、可复现的操作习惯，属于电动车使用经验的一部分，未来在洗车场景下可能需要使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "35238f3f-a6b7-4f76-ae34-51e1a78f50a9", "content": "用户停车时偏好靠边的位置，因为方便进出", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了停车位置的偏好，这是一个持续性的停车习惯，补充了现有的停车偏好记忆（宽敞车位），未来在推荐停车位时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "67d4b24a-8d00-4aa7-827e-443d0a043661", "content": "用户在2024年6月20日早上7点15分设置了出发提醒，准备前往杭州市滨江区江南大道3888号小鹏汽车4S店试驾小鹏G9", "retention_type": "episodic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在特定时间点的单一事件，用户为即将到来的试驾活动设置了出发提醒，具有明确的时间和目的，属于情节记忆", "time_normalized": false}, "invalid_at": "2024-06-20T00:00:00", "vector": null}, {"id": "83c5d2f1-ba43-4062-8327-f6e74dec5297", "content": "用户的家庭住址在杭州市西湖区文三路", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到'我现在在家里，西湖区文三路这边'，这是一个稳定的居住地址信息，未来可用于导航规划、通勤路线计算、附近服务推荐等场景", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
