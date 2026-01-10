# Manager Prompt #16

- **Agent**: manager
- **ID**: 16
- **Time**: 2025-12-31 17:00:48
- **Session**: 3
- **Turn**: 4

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
2024-06-17T08:27:42
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 3, "speaker": "user", "text": "对了，我平时开车不太喜欢走高架，尤其是早高峰的时候高架容易堵死。你帮我规划路线的时候，能不能尽量避开高架，走地面道路？虽然可能红绿灯多点，但至少不会一堵堵半小时。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 3, "speaker": "assistant", "text": "明白了，我会帮您重新规划避开高架的路线。正在为您规划地面道路方案...已规划完成，为您推荐走地面道路：文三路-教工路-文一西路，全程约14公里，预计需要35分钟左右。虽然会经过十几个红绿灯，但避开了高架，不会出现长时间拥堵的情况，比较适合您的习惯。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"origin": "120.131441,30.280210", "destination": "120.082417,30.279510"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 4, "speaker": "user", "text": "诶，这路上怎么突然这么堵？前面是不是出什么事了？我看导航上显示前方道路一片红色，这要堵到什么时候啊...", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 4, "speaker": "assistant", "text": "我帮您看了一下，前方教工路与文一西路交叉口附近发生了交通事故，导致道路拥堵严重。目前拥堵路段大约2公里，预计需要延误15-20分钟左右。我可以为您重新规划绕行路线，绕行大约多走3公里，但能节省10分钟左右。您看需要绕行吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "80c27b4d-f93c-4d9c-bb52-bd61b63e02cf", "content": "2024年6月17日晚上9点24分预约了骨科李医生的就诊", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户补充了就诊预约的完整信息，包括具体时间、科室和医生姓名，需要更新原有模糊记忆", "time_normalized": false}, "invalid_at": "2024-06-17T00:00:00", "vector": null}, {"id": "6b10b609-1a53-47c0-8c62-6d02d5614d38", "content": "习惯停地下车库，不喜欢立体车位。地面车位太少且夏天晒得厉害。停车技术不太好，停不好立体车库", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户补充了不喜欢立体车库的具体原因（停不好），这是对停车偏好的重要补充信息，更新现有记忆以便未来提供更精准的停车建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "2d4f6fb8-6376-41d9-ae7c-daf78c6955f3", "content": "停车时喜欢听轻松舒缓的音乐来缓解紧张感", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了停车时的音乐偏好，这是一个持续性的偏好，未来停车场景可以主动提供此服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "740b8242-4690-4cc3-b367-a60793f3c138", "content": "2024年6月17日要去浙江省人民医院朝晖院区（上塘路158号）看骨科", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确了明天就诊的具体医院和院区信息，这是一个具体时间点的事件，与已有的骨科李医生预约记忆相关联", "time_normalized": false}, "invalid_at": "2024-06-17T00:00:00", "vector": null}, {"id": "ed73f8fc-42da-4b64-8de3-a318e8b6739f", "content": "在黄龙健身房锻炼已有半年，主要进行跑步和力量训练。锻炼时比较激进，热身常做得不够充分", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户补充了健身的详细信息：锻炼时长（半年）、具体运动类型（跑步和力量训练）以及运动习惯特点（激进、热身不足），这些是持续性特征，需要更新现有记忆以便未来提供更精准的健康建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fb48075e-49f8-4efc-b715-d4bb7e70bbf1", "content": "工作地点在余杭区文一西路969号阿里巴巴西溪园区", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户补充了工作地点的完整地址信息，更新现有记忆以便未来提供更精准的路线规划", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4754bde3-5b32-4c15-9883-34dd8539fc29", "content": "2024年6月18日早上8点半左右要从家（杭州市西湖区文三路368号东方通信大厦）出发去公司（余杭区文一西路969号阿里巴巴西溪园区），端午假期返程预计路上车多，需要提前出发避开拥堵高峰", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户补充了出发地和目的地的详细地址信息，完善了明天出行计划的具体细节", "time_normalized": false}, "invalid_at": "2024-06-18T00:00:00", "vector": null}, {"id": "82f95980-59b4-400a-8424-5e07e83e1cb7", "content": "家庭住址：杭州市西湖区文三路368号东方通信大厦", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户首次明确提供了家庭住址信息，这是稳定的地理信息，未来出行规划会反复使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "375de363-40fb-4100-a042-32ba32f96eec", "content": "开车时不喜欢走高架，尤其是早高峰时段，认为高架容易堵死。偏好走地面道路，即使红绿灯多也能接受，因为不会长时间拥堵", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了持续性的出行路线偏好，这是一个稳定的驾驶习惯，未来所有路线规划都需要考虑此偏好", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
