# Manager Prompt #20

- **Agent**: manager
- **ID**: 20
- **Time**: 2026-01-05 15:49:08
- **Session**: 11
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
2024-06-23T08:27:35
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 5, "speaker": "user", "text": "我一般是电量到30%左右就开始找充电站了，不想开太低，万一临时有事需要跑远路就麻烦了。对了，这个充电站有地下停车场吗？我不太喜欢停地下，上次在一个地下充电站充电，信号不好，手机都收不到消息。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 5, "speaker": "assistant", "text": "我记得您不太喜欢停地下车库，信号不好确实挺不方便的。这个特来电充电站的停车场是地面还是地下的呢？如果是地下的话，我可以帮您看看附近有没有其他地面停车的充电站。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "特来电充电站(天府三街地铁站)的停车场是地面还是地下的？"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 6, "speaker": "user", "text": "这个充电站是地面停车场，室外的那种，信号肯定没问题。而且停车位也比较多，基本不用排队等车位。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 6, "speaker": "assistant", "text": "太好了，地面停车场正好符合您的偏好，不用担心信号问题。而且停车位多也省心，到了直接充电就行。您看现在导航已经启动了，路上注意安全。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "特来电充电站(天府三街地铁站)是地面停车场，室外类型，信号良好，停车位充足，基本不用排队等车位", "retention_type": "semantic"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "c07c8df3-589e-482e-b6cf-0ef1dfe3b7ac", "content": "用户驾驶理想L9车型，车身较大，在一些老停车场停车比较费劲，对停车位宽敞度有较高要求；由于经常带金毛出行，偏好地面停车场而非地下车库", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-21T00:00:00", "metadata": {"reason": "用户在本次对话中再次体现了对停车场的需求，助手推荐了地面停车场并提到'带金毛进出会方便很多'，这与现有记忆4667d8c9（偏好地面车位）相关，应将车辆停车需求与带宠物出行的停车偏好整合到车辆使用特征中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "395163e1-6f59-4ad0-bd85-a1a02dffaadb", "content": "用户不喜欢有大货车的路段，认为大货车行驶速度慢令人烦躁，偏好导航时避开大货车较多的路段", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户的导航路线偏好是持续性的语义记忆，对未来提供导航服务有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c097ddb2-a223-49ad-a1a8-e7e689070814", "content": "用户有儿子", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户的家庭成员信息是重要的语义记忆，有助于未来提供更个性化的服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "458cb21c-5f4a-457c-bd95-f60272449555", "content": "用户喜欢城西宠物乐园（西溪路288号），认为适合带孩子去", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户对特定地点的偏好是持续性的语义记忆，对未来推荐类似场所有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f8174d85-c5aa-426a-a6c0-2ecca9bc3fcc", "content": "文一西路在2024年6月中旬正在修路施工，交通拥堵严重，用户偏好导航时避开该路段", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提出文一西路修路堵车的情况和避开该路段的偏好，这是持续性的导航偏好信息，与现有记忆395163e1（避开大货车路段）类似，都是用户的路线规划偏好，具有未来使用价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1f2e05ad-1d83-4d7a-847a-6fcfdfa65514", "content": "用户已经养了一只金毛犬，儿子之前一直想养狗的愿望已实现", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "用户实际已经养了金毛，之前记录的'儿子想养狗、计划去宠物公园熟悉'的状态已经过时，需要更新为当前实际情况", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0567b9dc-9587-4f63-b311-b71a52eb08eb", "content": "用户担心工作太忙无法照顾宠物", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户的生活状态和顾虑是重要的语义记忆，有助于未来提供符合其实际情况的宠物饲养建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c464149d-4067-4634-b77a-57620a9cdd26", "content": "用户偏好导航时避开古翠路，因为该路段交通拥堵严重", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提出古翠路堵车严重并要求避开该路段，这是持续性的导航偏好信息，与现有记忆395163e1和f8174d85类似，都是用户的路线规划偏好，具有未来使用价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "2256fa49-a453-49a5-8ca6-75d661f3a4db", "content": "用户养了一只金毛犬，体型大，在地下车库光线暗的环境容易紧张", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "用户补充了金毛的重要特征信息（体型大、在地下车库光线暗时容易紧张），这是对宠物性格和行为特征的重要补充，有助于未来提供更合适的出行和场所建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c5ac6628-f01c-4905-a01d-c0c64f59c1f2", "content": "用户的金毛在城西宠物乐园洗澡时表现乖顺", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到金毛'上次在那洗澡挺乖的'，这是关于宠物性格特征的语义记忆，对未来选择宠物服务场所有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4667d8c9-def9-4d6a-8d48-40a4fedc7a5c", "content": "用户偏好停地面车位而非地下车库，原因包括：1)带金毛进出方便，地面操作空间大，且金毛在地下车库光线暗的环境容易紧张；2)地下车库信号不好，手机收不到消息", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": "2024-06-23T00:00:00", "metadata": {"reason": "用户补充了不喜欢地下停车场的新原因（信号不好），这是对现有停车偏好记忆的重要补充", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "efef1655-c009-4b5c-8c67-58a275f0fdba", "content": "用户的金毛最近老是挠耳朵，在城西宠物乐园洗澡时店员提示可能是耳螨", "retention_type": "semantic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "金毛出现耳螨症状是宠物健康状况的重要信息，这个健康问题可能需要持续关注和治疗，对未来提供宠物护理建议和相关服务推荐有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e3782003-7af2-450f-989b-81fb44817b64", "content": "用户的儿子养了一只小仓鼠,是在城西宠物乐园购买的;仓鼠头两天晚上一直在笼子里跑滚轮、吱吱叫个不停", "retention_type": "semantic", "created_at": "2024-06-22T00:00:00", "updated_at": "2024-06-22T00:00:00", "metadata": {"reason": "用户补充了仓鼠的购买地点(城西宠物乐园)和行为特征(晚上跑滚轮、叫个不停),这些是关于宠物的持续性信息,应更新到现有仓鼠记忆中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e08493e8-119d-44d9-9e8b-f7155e33f47d", "content": "用户在2024年6月22日去了特来电充电站(天府三街地铁站)充电", "retention_type": "episodic", "created_at": "2024-06-22T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个具体时间点发生的单一事件，用户去充电站充电的行为是情节记忆，虽然助手已查询数据库获取信息，但该事件本身值得记录以便未来了解用户的充电习惯和常去地点", "time_normalized": false}, "invalid_at": "2024-06-22T00:00:00", "vector": null}, {"id": "815af9a6-fead-4121-b032-2199aa2c7776", "content": "用户对特来电充电站(天府三街地铁站)的快充桩评价很高，认为半小时可充到80%的速度不错；用户试过多个品牌的充电站，认为不同品牌充电桩体验差别较大", "retention_type": "semantic", "created_at": "2024-06-23T00:00:00", "updated_at": null, "metadata": {"reason": "用户对充电站品牌和充电体验的评价是持续性的偏好信息，对未来推荐充电站和规划充电路线有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b8a67dc6-4202-467c-8ab6-5999c2c4b72c", "content": "用户常去三个充电站：1)特来电充电站(天府三街地铁站)-快充桩体验好，半小时充到80%；2)公司楼下的星星充电站-方便但功率不稳定；3)山姆会员店的国家电网充电站-价格便宜但经常排队", "retention_type": "semantic", "created_at": "2024-06-23T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确说明了主要使用的三个充电站及各自特点，这是持续性的充电习惯和偏好信息，对未来规划充电路线和推荐充电站有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0d3b1512-fbc1-438d-b6e6-96b6abe70af1", "content": "用户习惯在电量剩余30%左右时开始寻找充电站，不喜欢电量过低，担心临时有远程出行需求", "retention_type": "semantic", "created_at": "2024-06-23T00:00:00", "updated_at": null, "metadata": {"reason": "用户的充电习惯是持续性的行为模式，对未来提供充电提醒和路线规划服务有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
