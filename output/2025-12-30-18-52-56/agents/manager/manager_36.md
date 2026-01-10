# Manager Prompt #36

- **Agent**: manager
- **ID**: 36
- **Time**: 2025-12-30 19:05:59
- **Session**: 3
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
2024-06-17T21:24:33
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 11, "speaker": "user", "text": "对了面壁同学，车里温度有点闷，能帮我把空调温度调低一点吗？调到23度左右就行，外面看着挺凉快的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 11, "speaker": "assistant", "text": "好的，正在为您调节空调温度...已为您将温度调至23度。车内凉快点心情也会轻松些。另外提醒您，明早八点半还要带金毛去王医生那里体检，今晚停好车后早点休息，养足精神哦。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"domain": "airconditioner", "action": "set_temp", "param": {"temp": 23}}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 12, "speaker": "user", "text": "面壁同学，我发现一个问题，咱们小区的立体车库我是真不太想停。上次停在那里，取车的时候等了快十分钟，机器还卡了一下，吓我一跳。以后你帮我找车位的时候，能不能优先找地面的临时车位？实在没办法再考虑立体车库。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 12, "speaker": "assistant", "text": "完全理解，那种等待的焦虑感确实不好受。我已经为您记下了：以后找车位时会严格避开立体车库，优先为您锁定地面的临时泊位。现在全景影像里左前方就有一个空出的地面位，您可以留意一下。别忘了明早八点半带金毛去体检，今晚早点休息。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户不喜欢停立体车库，因为等待时间长且担心机器故障，停车时优先选择地面临时车位。", "category": "driving", "tags": ["停车偏好", "避开立体车库", "地面车位"]}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "8836d26d-3eca-4211-b8e0-fb81ea80de83", "content": "用户养了一只金毛犬，中等体型，约30公斤", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户宠物的基本信息，属于长期稳定的事实特征", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1a9afc01-157a-44ba-bb92-dadaa39e9263", "content": "2024年6月18日早上8点半，用户预约了杭州宠物医院的王医生，带金毛做体检", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "具体时间点的单次事件安排", "time_normalized": false}, "invalid_at": "2024-06-18T00:00:00", "vector": null}, {"id": "eb176a85-8d59-4f50-9de7-70142e733410", "content": "用户的金毛犬毛多且怕热", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "关于宠物的长期稳定特征，有助于未来提供更好的温度调节建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "70576145-7a56-4a01-b465-f3bc573d7541", "content": "用户的金毛平时喜欢去西溪湿地玩", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户宠物的活动偏好，属于长期稳定的习惯特征，未来可用于提供相关建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "40be4fab-645a-405a-a410-d2517e2cbd53", "content": "用户的金毛在车里有时会紧张（紧张时车内可能有异味），听舒缓音乐能让它放松，适当开窗通风也能让它更舒服", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "补充金毛紧张时的表现（产生异味）和新的应对方法（开窗通风），丰富宠物行为特征和应对策略", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f4b6d970-150b-4d81-9cca-ad5c65bc1bf7", "content": "用户关心自动驾驶技术对带宠物（金毛）长途出行的帮助", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户对自动驾驶与宠物出行结合的关注点，属于持续性的兴趣偏好，未来可用于提供相关功能推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b4720f72-9355-445e-8db7-9ab29ee5c6d7", "content": "用户关注智能温控技术在带宠物出行场景中的应用", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户对智能温控技术特别是宠物出行场景的关注，属于持续性的兴趣偏好，未来可用于提供相关功能推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "5430110c-7362-4fba-bd3e-ef93b6400ef5", "content": "用户认为金毛这种长毛犬的理想车内温度是18到22度之间，20度是比较合适的温度；用户在带孩子出行时也偏好将车内温度调至20度", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "补充用户在带孩子出行场景下的温度偏好，与金毛的舒适温度一致，丰富温度调节的使用场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "8832ed05-358c-42a0-a54f-a5872bdda941", "content": "用户计划带金毛去周边自驾游，偏好风景好且宠物友好的地方", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户关于带宠物旅行的偏好和计划意向，属于持续性的出行偏好，未来可用于提供相关路线和目的地推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0637f044-b2e6-45d4-97f1-4380fd0da114", "content": "用户有孩子需要送去培训班，培训班位于杭州市西湖区文二西路123号的小天才少儿艺术中心；用户关注该地点的停车便利性和孩子上下车的安全性，偏好离培训班入口近的停车位置", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "补充用户在接送孩子时的安全和便利性偏好，这是持续性的出行需求特征，未来可用于类似场景的路线和停车建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0623c958-2057-4522-9360-1933e1be46dc", "content": "用户关注车辆后排儿童锁的安全设置，在带孩子出行时会确保儿童锁开启", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户对儿童乘车安全的持续性关注和习惯，属于稳定的安全偏好，未来带孩子出行时可主动提醒或检查", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7b06041f-d5d4-4c34-91c0-cad5f9c78132", "content": "用户在带孩子出行时会为孩子播放适合小朋友听的轻松音乐，孩子喜欢欢快的儿歌，能跟着哼唱的那种", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "补充孩子对音乐类型的具体偏好（欢快儿歌、可跟唱），丰富用户在儿童出行场景中的音乐选择偏好", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "2026b38a-2629-4aee-a16c-1963ea33b7e5", "content": "用户住在西湖国际花园（地址：文三路369号）", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户的居住地址是长期稳定的事实信息，未来可用于导航、停车位推荐等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "43aa884e-f383-4f5e-a0a9-f71c9ff50d93", "content": "用户在西湖国际花园有固定车位，但固定车位有时会被占用，因此停车时优先寻找临时车位", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户的停车偏好和固定车位使用情况，属于持续性的停车习惯特征，未来可用于停车路线规划建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f8650b40-5a39-4b23-82fe-f0bd77289c5b", "content": "用户在晚上停车时会感到压力，喜欢听流行音乐或轻电子音乐来放松", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户在特定场景（晚间停车）下的音乐偏好和情绪调节习惯，属于持续性的偏好特征，未来可用于类似场景的音乐推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3d445476-c635-43f1-9a17-9d2ea9441a67", "content": "用户是技术管理者，每天通勤时间至少一个多小时，希望利用通勤时间提升自己", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户的职业身份和通勤时长是长期稳定的事实信息，以及对自我提升的持续性需求，未来可用于提供相关内容推荐", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
