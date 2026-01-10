# Manager Prompt #21

- **Agent**: manager
- **ID**: 21
- **Time**: 2025-12-30 19:15:51
- **Session**: 2
- **Turn**: 12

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
上一轮用户: {"id": 11, "speaker": "user", "text": "说起停车这件事，我有时候挺纠结的。你说我这个固定车位吧，平时还挺好停的，就是有时候周末回来晚了，旁边车位的车停得歪歪扭扭的，我这边空间就很紧张。你有没有什么办法能帮我记住一些停车的习惯？比如我习惯倒车入库，还有就是希望你能提醒我注意左侧的柱子，我之前有一次差点蹭到。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 11, "speaker": "assistant", "text": "好的，我已经记住了您的停车习惯！以后您在B2停车时，我会特别提醒您注意左侧的柱子，避免剐蹭。另外，如果检测到旁边车位停得不规范导致空间变窄，我也会提前提醒您注意调整入库角度。您平时停车时还有其他需要我注意的细节吗？比如倒车时喜欢从哪个角度切入？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户在小区B2地下车库停车时习惯倒车入库，需要特别注意左侧的柱子（曾经差点蹭到），当周末晚归时旁边车位的车停得歪斜会导致空间紧张", "category": "driving", "tags": ["停车习惯", "B2车库", "倒车入库", "左侧柱子", "安全提醒"]}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 12, "speaker": "user", "text": "哈哈，说到停车这事儿，我突然想起一个好笑的。上次我一个同事，也是在地下车库停车，结果因为光线太暗，把旁边车的后视镜看成了柱子，硬是在那儿倒了半天车，躲着那个'柱子'。后来人家车主回来了，他才发现自己在那儿跟一个后视镜较劲了十分钟。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 12, "speaker": "assistant", "text": "哈哈哈，这也太好笑了！您同事这也算是地下车库停车的经典名场面了。不过说真的，地下车库确实容易出这种乌龙，光线暗、参照物不清楚，有时候柱子、后视镜、消防栓都能让人产生错觉。我之前还听说过更离谱的，有人在地下车库倒车，把墙上的灭火器当成了人，一直等着它让路，等了好几分钟才反应过来。所以啊，咱们现在把车灯调亮了，就是为了避免这种尴尬情况。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "087e81b9-248f-447f-9416-1c8cddb75a1f", "content": "用户的公司地址是杭州市滨江区网商路699号阿里巴巴园区", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提供了公司地址信息，这是一个稳定的、可复现的事实信息，未来可能需要用于导航、通勤规划等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fff4b1a3-b06d-461d-98c8-43598af3e5af", "content": "用户在2024年6月20日早上7点半有试驾小鹏G9的安排，地点在杭州市滨江区江南大道3888号小鹏汽车4S店", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在特定时间点的单一事件，具有明确的时间、地点和活动内容，属于情节记忆，未来可用于提醒和日程管理", "time_normalized": false}, "invalid_at": "2024-06-20T00:00:00", "vector": null}, {"id": "4bcfef03-93d3-45b3-8316-9339485579cf", "content": "用户喜欢听流行音乐和电子音乐，喜欢的歌手包括周杰伦、林俊杰、Marshmello、Alan Walker。开车时喜欢听这类音乐。晚上开车时偏好轻松、舒缓的轻音乐，不喜欢太吵的音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户补充了夜间驾驶场景下的音乐偏好：喜欢轻松、适合晚上听的、不太吵的音乐。这是对现有音乐偏好记忆的重要补充，属于持续性偏好特征", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d077f72b-d36c-43d3-8a26-e2f3be684c91", "content": "用户居住在某小区，该小区有地下车库和地面停车场，用户的固定车位在地下车库B2区域。地下车库光线暗、车位紧，属于复杂停车场景。用户习惯倒车入库停车，需要特别注意左侧的柱子（曾经差点蹭到）。周末回来晚时，旁边车位的车停得歪歪扭扭会导致空间紧张，B2层经常有临时停的车占了通道，需要小心绕行", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户补充了具体的停车习惯和安全注意事项：习惯倒车入库、需要注意左侧柱子（有过差点蹭到的经历）、周末晚归时旁边车位停得歪斜会影响停车空间。这些是持续性的停车偏好和环境特征，应更新到现有的停车场景记忆中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f5d83083-a363-472f-920b-254c3088bd3d", "content": "用户偏好的车内空调温度是23度", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求将空调调至23度，这可能反映其舒适温度偏好，属于可复现的个人偏好设置，未来可用于自动调节车内环境", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "68c1b174-3dae-4b0d-8532-8cb1f3de8d19", "content": "用户从事技术工作，关注新兴行业（如智能停车领域）的职业发展机会", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户透露自己是做技术的，并且会关注新兴行业的发展，这是关于用户职业背景和兴趣方向的稳定信息，未来在推荐内容、话题讨论时可能有用", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
