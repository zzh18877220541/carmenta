# Manager Prompt #15

- **Agent**: manager
- **ID**: 15
- **Time**: 2025-12-30 19:12:51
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
2024-06-16T21:15:27
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 5, "speaker": "user", "text": "其实倒车入库还好，主要是有时候找车位比较烦，特别是周末回来晚了，B2层经常有临时停的车占了通道，得小心翼翼地绕。对了，车里有点闷热，帮我把空调温度调低一点，调到23度吧。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 5, "speaker": "assistant", "text": "正在为您调节空调温度...已调至23度，马上就会凉快下来了。说到找车位的问题，如果咱们小区能装个智能车位引导系统就好了，实时显示哪些车位空着，哪些通道被占了，这样就能提前规划路线，不用在里面绕来绕去了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "adjust_temperature", "description": null, "arguments": {"temperature": 23}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 6, "speaker": "user", "text": "对了，说到智能停车，我前两天看到一个新闻，好像现在有些新小区开始用智能地锁系统了，可以通过车牌识别自动升降，还能和车机互联。你知道这个技术现在发展到什么程度了吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 6, "speaker": "assistant", "text": "智能地锁系统现在发展得挺快的！目前主流的方案已经能实现车牌识别、蓝牙感应、APP远程控制等多种方式自动升降。有些高端系统还能和车机互联，车辆靠近时地锁自动放下，离开后自动升起，全程无感操作。技术上主要用视觉识别+云端管理，响应速度能做到2-3秒内。不过现在主要还是在新建的高端小区和商业停车场应用比较多，老旧小区改造成本还是有点高。您是在考虑给咱们小区建议安装这个吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "087e81b9-248f-447f-9416-1c8cddb75a1f", "content": "用户的公司地址是杭州市滨江区网商路699号阿里巴巴园区", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提供了公司地址信息，这是一个稳定的、可复现的事实信息，未来可能需要用于导航、通勤规划等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fff4b1a3-b06d-461d-98c8-43598af3e5af", "content": "用户在2024年6月20日早上7点半有试驾小鹏G9的安排，地点在杭州市滨江区江南大道3888号小鹏汽车4S店", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在特定时间点的单一事件，具有明确的时间、地点和活动内容，属于情节记忆，未来可用于提醒和日程管理", "time_normalized": false}, "invalid_at": "2024-06-20T00:00:00", "vector": null}, {"id": "4bcfef03-93d3-45b3-8316-9339485579cf", "content": "用户喜欢听流行音乐和电子音乐，喜欢的歌手包括周杰伦、林俊杰、Marshmello、Alan Walker，开车时喜欢听这类音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户的音乐偏好是一个持续性的、可复现的特征，未来在推荐音乐、播放歌曲等场景中会反复使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d077f72b-d36c-43d3-8a26-e2f3be684c91", "content": "用户居住在某小区，该小区有地下车库和地面停车场，用户的固定车位在地下车库B2区域。地下车库光线暗、车位紧，属于复杂停车场景。用户停车时倒车入库没问题，但找车位比较麻烦，特别是周末回来晚时，B2层经常有临时停的车占了通道，需要小心绕行", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户补充了关于停车场景的具体困扰：找车位比较烦，周末晚归时B2层常有车占通道。这是对停车环境和停车习惯的重要补充信息，属于持续性特征，未来可用于停车建议和路线规划", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f5d83083-a363-472f-920b-254c3088bd3d", "content": "用户偏好的车内空调温度是23度", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求将空调调至23度，这可能反映其舒适温度偏好，属于可复现的个人偏好设置，未来可用于自动调节车内环境", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
