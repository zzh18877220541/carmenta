# Manager Prompt #29

- **Agent**: manager
- **ID**: 29
- **Time**: 2026-01-05 17:06:13
- **Session**: 13
- **Turn**: 2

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
2024-06-25T08:32:18
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 1, "speaker": "user", "text": "面壁同学，你好。我想去大前天去过的那个办公地方，你能帮我导航吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 1, "speaker": "assistant", "text": "您说的是大前天，让我查一下您的导航记录...根据记录，您实际上是在五天前，也就是6月20日早上去的腾讯大厦，这是您要去的地方吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "sqlite_read_query_faceid", "description": null, "arguments": {"query": "SELECT l.name, l.address, n.visit_time FROM navigation_history n JOIN locations l ON n.poi_id = l.poi_id WHERE n.person_id = :FACE_ID AND n.visit_time >= '2024-06-20 00:00:00' AND n.visit_time < '2024-06-21 00:00:00' AND l.category LIKE '%办公%' ORDER BY n.visit_time DESC LIMIT 1"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 2, "speaker": "user", "text": "对对对,就是腾讯大厦,那天去那边谈项目。帮我导航过去吧。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 2, "speaker": "assistant", "text": "好的，正在为您规划前往腾讯大厦的路线...路线已规划完成。根据您的偏好，我已避开古翠路、古墩路和文一西路等拥堵路段，全程约25分钟，现在开始导航。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "腾讯大厦", "latitude": 30.28, "longitude": 120.03}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "c07c8df3-589e-482e-b6cf-0ef1dfe3b7ac", "content": "用户驾驶理想L9车型，车身较大，在一些老停车场停车比较费劲，对停车位宽敞度有较高要求", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "用户补充了关于理想L9车身大、在老停车场停车困难的信息，这是对车辆使用特征的重要补充，有助于未来提供停车场推荐和导航服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "395163e1-6f59-4ad0-bd85-a1a02dffaadb", "content": "用户不喜欢有大货车的路段，认为大货车行驶速度慢令人烦躁，偏好导航时避开大货车较多的路段", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户的导航路线偏好是持续性的语义记忆，对未来提供导航服务有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c097ddb2-a223-49ad-a1a8-e7e689070814", "content": "用户有儿子，今年8岁，上小学二年级", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-21T00:00:00", "metadata": {"reason": "用户提供了儿子的具体年龄和年级信息，这是对原有家庭成员记忆的重要补充，有助于未来提供更精准的年龄适配服务和推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "458cb21c-5f4a-457c-bd95-f60272449555", "content": "用户喜欢城西宠物乐园（西溪路288号），认为适合带孩子去", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户对特定地点的偏好是持续性的语义记忆，对未来推荐类似场所有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f8174d85-c5aa-426a-a6c0-2ecca9bc3fcc", "content": "文一西路在2024年6月中旬正在修路施工，交通拥堵严重，用户偏好导航时避开该路段", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提出文一西路修路堵车的情况和避开该路段的偏好，这是持续性的导航偏好信息，与现有记忆395163e1（避开大货车路段）类似，都是用户的路线规划偏好，具有未来使用价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1f2e05ad-1d83-4d7a-847a-6fcfdfa65514", "content": "用户儿子最近天天缠着用户要养金毛犬，用户曾去宠物店了解情况，用户正在考虑养狗，认为可以带儿子去宠物公园多活动", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-23T00:00:00", "metadata": {"reason": "用户表达了养狗的意向，这是对原有养宠物意愿记忆的更新，从单纯的儿子想养和去了解情况，发展到用户自己也在认真考虑养狗并规划相关活动", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0567b9dc-9587-4f63-b311-b71a52eb08eb", "content": "用户担心工作太忙无法照顾宠物", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户的生活状态和顾虑是重要的语义记忆，有助于未来提供符合其实际情况的宠物饲养建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c464149d-4067-4634-b77a-57620a9cdd26", "content": "用户偏好导航时避开古翠路，因为该路段交通拥堵严重", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提出古翠路堵车严重并要求避开该路段，这是持续性的导航偏好信息，与现有记忆395163e1和f8174d85类似，都是用户的路线规划偏好，具有未来使用价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "8254c5aa-567e-4468-8225-fd33ff5df6ef", "content": "用户偏好导航时避开古墩路，因为该路段交通拥堵严重", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提出古墩路堵车严重并要求避开该路段，这是持续性的导航偏好信息，与现有记忆395163e1、f8174d85和c464149d类似，都是用户的路线规划偏好，具有未来使用价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "8a4e9687-9182-4cd4-adec-49c07463bf1c", "content": "用户儿子特别喜欢翠湖公园的儿童攀爬区", "retention_type": "semantic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "儿子对特定游乐设施的偏好是持续性的语义记忆，有助于未来推荐类似的游乐场所和设施", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "2de2897c-2dd2-4a0c-b7f4-b61bb1434fdb", "content": "用户有老婆，一家三口（用户、老婆、8岁儿子）", "retention_type": "semantic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到老婆也想一起去翠湖公园，补充了家庭成员信息，这是重要的语义记忆，有助于未来提供适合全家的活动推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3857b7c3-c9fc-46f4-b0d2-f94b7650aa79", "content": "国家电网充电站配备120kW快充桩，充满电约需40多分钟，周末人流量较大可能需要排队", "retention_type": "semantic", "created_at": "2024-06-22T00:00:00", "updated_at": null, "metadata": {"reason": "用户分享了对国家电网充电站的使用体验，包括快充速度和周末排队情况，这是关于充电站的持续性知识，有助于未来提供充电站推荐和时间规划建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "20728baf-253f-4991-8eda-cacda04e747f", "content": "用户习惯在电量低于30%时去充电，不会让电量掉到太低，偏好在20%-80%区间充电以保护电池寿命", "retention_type": "semantic", "created_at": "2024-06-22T00:00:00", "updated_at": null, "metadata": {"reason": "用户的充电习惯是持续性的行为偏好，属于语义记忆，有助于未来提供充电提醒和电池保养建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b75de00d-8d3e-403a-b1f4-6c0e591089b9", "content": "用户儿子喜欢黄龙体育中心宠物公园", "retention_type": "semantic", "created_at": "2024-06-23T00:00:00", "updated_at": null, "metadata": {"reason": "儿子对黄龙体育中心宠物公园的喜好是持续性偏好，属于语义记忆，有助于未来推荐类似场所", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "cf6e80e0-dc7b-414f-aea3-82248908faa6", "content": "用户儿子喜欢小动物", "retention_type": "semantic", "created_at": "2024-06-23T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到儿子挺喜欢小动物，这是关于儿子兴趣偏好的持续性信息，有助于未来提供相关活动推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0a65a09b-f5dc-4528-8139-2026062a8f28", "content": "用户在早高峰堵车时喜欢听轻松的音乐", "retention_type": "semantic", "created_at": "2024-06-24T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了在早高峰堵车时听轻松音乐的偏好，这是持续性的音乐场景偏好，有助于未来在类似场景下提供音乐推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "a4e7fc5a-747b-4820-80d7-e7d6fc5725e9", "content": "用户平时喜欢听轻音乐和经典老歌，开车时听这类音乐比较放松，不会太吵", "retention_type": "semantic", "created_at": "2024-06-24T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对轻音乐和经典老歌的音乐偏好，以及开车时的听歌习惯，这是持续性的音乐偏好，与现有记忆0a65a09b（早高峰听轻松音乐）相关但更全面，涵盖了具体音乐类型和开车场景的偏好，有助于未来提供精准的音乐推荐服务", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
