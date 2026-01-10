# Manager Prompt #27

- **Agent**: manager
- **ID**: 27
- **Time**: 2025-12-30 19:18:47
- **Session**: 3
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
2024-06-17T21:45:22
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 5, "speaker": "user", "text": "对了面壁同学，我前两天看到一条新闻，说特斯拉最新的Model Y升级了自动泊车功能，好像可以实现无人跟随泊车了。你知道现在电动车的自动泊车技术发展到什么程度了吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 5, "speaker": "assistant", "text": "现在电动车的自动泊车技术确实发展很快。特斯拉的无人跟随泊车是一个方向，车主可以在车外用手机遥控车辆自动泊入车位。除了特斯拉，像小鹏的记忆泊车也很厉害，可以记住常用车位的路线，下次直接自动泊入。蔚来、理想这些品牌也都在升级自己的泊车系统，基本都能实现窄车位、斜列式车位的自动识别和泊入。现在主流的技术路线是融合摄像头、超声波雷达和毫米波雷达，有些高端车型还会用激光雷达来提升精度。不过真正的无人泊车还在测试阶段，大部分还是需要驾驶员在车内监督的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 6, "speaker": "user", "text": "确实，自动泊车这块技术进步挺快的。不过我感觉现在还是有些局限，比如像我们这种地下车库，光线暗、柱子多、车位也不规则，自动泊车系统能应付吗？还是说只能在那种比较标准的停车场用？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 6, "speaker": "assistant", "text": "您说得对，这确实是目前自动泊车技术的一个难点。不过最新的突破还挺让人惊喜的——像华为ADS 2.0和小鹏的XNGP系统，已经能在复杂地库场景下工作了。它们用上了激光雷达配合视觉融合方案，即使光线很暗也能精准识别车位线和障碍物。特别是对柱子、地锁这类固定障碍物的识别准确率提升很大。而且现在的算法还能学习不规则车位，比如斜列式、子母车位这种都能应付。当然，像咱们小区B2这种柱子多、旁边车停得歪的情况，系统还是会谨慎一些，可能需要多次调整。不过相比一两年前只能应付标准车位，现在进步真的挺明显的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "087e81b9-248f-447f-9416-1c8cddb75a1f", "content": "用户的公司地址是杭州市滨江区网商路699号阿里巴巴园区", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提供了公司地址信息，这是一个稳定的、可复现的事实信息，未来可能需要用于导航、通勤规划等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fff4b1a3-b06d-461d-98c8-43598af3e5af", "content": "用户在2024年6月20日早上7点半有试驾小鹏G9的安排，地点在杭州市滨江区江南大道3888号小鹏汽车4S店", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在特定时间点的单一事件，具有明确的时间、地点和活动内容，属于情节记忆，未来可用于提醒和日程管理", "time_normalized": false}, "invalid_at": "2024-06-20T00:00:00", "vector": null}, {"id": "4bcfef03-93d3-45b3-8316-9339485579cf", "content": "用户喜欢听流行音乐和电子音乐，喜欢的歌手包括周杰伦、林俊杰、Marshmello、Alan Walker。开车时喜欢听这类音乐。晚上开车时偏好轻松、舒缓的轻音乐，不喜欢太吵的音乐。在停车找车位时喜欢听轻松舒缓的音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户在找车位场景下主动要求播放轻松舒缓的音乐，这是对音乐偏好记忆的场景化补充，属于持续性偏好特征", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d077f72b-d36c-43d3-8a26-e2f3be684c91", "content": "用户居住在某小区，该小区有地下车库和地面停车场，用户的固定车位在地下车库B2区域。地下车库光线暗、车位紧，属于复杂停车场景。用户习惯倒车入库停车，需要特别注意左侧的柱子（曾经差点蹭到）。周末回来晚时，旁边车位的车停得歪歪扭扭会导致空间紧张，B2层经常有临时停的车占了通道，需要小心绕行。用户习惯停地下车库，不喜欢停地面车位，因为夏天地面车位太晒，车内温度会太高。用户的车位配有地锁装置，停车前需要确认地锁状态（升起或降下）以避免碰撞", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户提到车位有地锁装置，需要识别地锁升降状态以避免碰撞，这是关于停车场景的重要补充信息，属于持续性的停车环境特征", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f5d83083-a363-472f-920b-254c3088bd3d", "content": "用户偏好的车内空调温度是23度", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求将空调调至23度，这可能反映其舒适温度偏好，属于可复现的个人偏好设置，未来可用于自动调节车内环境", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "68c1b174-3dae-4b0d-8532-8cb1f3de8d19", "content": "用户从事技术工作，关注新兴行业（如智能停车领域）的职业发展机会", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户透露自己是做技术的，并且会关注新兴行业的发展，这是关于用户职业背景和兴趣方向的稳定信息，未来在推荐内容、话题讨论时可能有用", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
