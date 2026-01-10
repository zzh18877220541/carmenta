# Manager Prompt #15

- **Agent**: manager
- **ID**: 15
- **Time**: 2026-01-05 15:36:05
- **Session**: 11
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
2024-06-23T08:32:47
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 3, "speaker": "user", "text": "好的，25分钟能到的话时间还挺合适的。对了，医院那边好停车吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 3, "speaker": "assistant", "text": "浙江省人民医院朝晖院区那边停车位还算充足，有地下停车场和地面停车位。不过您开的是理想L9，车身比较大，建议到了之后找地下停车场的宽敞车位，或者地面的非机械车位，会比较好停一些。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 4, "speaker": "user", "text": "对了面壁同学，我上次去医院是做的运动康复检查，医生说我跑步姿势有点问题。你知道跑步后怎么做拉伸比较科学吗？我最近去健身房跑步,总觉得小腿有点紧。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 4, "speaker": "assistant", "text": "跑步后的拉伸确实很重要。针对小腿紧绷，您可以试试这几个动作：\n\n1. 靠墙压腿：面对墙站立，一只脚在前弯曲，另一只脚在后伸直，脚跟着地，保持30秒换边。这个动作能很好地拉伸小腿后侧的腓肠肌。\n\n2. 台阶拉伸：脚掌前半部分踩在台阶上，脚跟悬空往下压，保持20-30秒。\n\n3. 坐姿勾脚尖：坐在地上，腿伸直，用手或弹力带拉住脚掌往身体方向拉。\n\n每个动作做2-3组就可以了。另外，既然医生说您跑步姿势有问题，建议您跑步时注意脚掌着地方式，尽量前脚掌或全脚掌着地，避免脚跟重击地面。跑后用泡沫轴滚压小腿也很有帮助哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "c07c8df3-589e-482e-b6cf-0ef1dfe3b7ac", "content": "用户驾驶理想L9车型，车身较大，在一些老停车场停车比较费劲，对停车位宽敞度有较高要求", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "用户补充了关于理想L9车身大、在老停车场停车困难的信息，这是对车辆使用特征的重要补充，有助于未来提供停车场推荐和导航服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "395163e1-6f59-4ad0-bd85-a1a02dffaadb", "content": "用户不喜欢有大货车的路段，认为大货车行驶速度慢令人烦躁，偏好导航时避开大货车较多的路段", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户的导航路线偏好是持续性的语义记忆，对未来提供导航服务有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c097ddb2-a223-49ad-a1a8-e7e689070814", "content": "用户有儿子，儿子是小学生", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-21T00:00:00", "metadata": {"reason": "用户提到带儿子来公园并询问适合小学生的活动，补充了儿子的年龄段信息（小学生），这是对现有家庭成员记忆的重要补充，有助于未来提供更精准的年龄适配服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "458cb21c-5f4a-457c-bd95-f60272449555", "content": "用户喜欢城西宠物乐园（西溪路288号）和黄龙体育中心宠物公园，认为适合带儿子去，儿子很喜欢这些地方。黄龙体育中心宠物公园设施齐全，有专门的遛狗区域，地面铺有防滑垫，但没有宠物饮水点，需要自备水壶", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "用户补充了黄龙体育中心宠物公园的详细设施信息（遛狗区域、防滑垫、缺少饮水点），这是对已有偏好地点记忆的重要补充，有助于未来提供更精准的出行建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f8174d85-c5aa-426a-a6c0-2ecca9bc3fcc", "content": "文一西路在2024年6月中旬正在修路施工，交通拥堵严重，用户偏好导航时避开该路段", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提出文一西路修路堵车的情况和避开该路段的偏好，这是持续性的导航偏好信息，与现有记忆395163e1（避开大货车路段）类似，都是用户的路线规划偏好，具有未来使用价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1f2e05ad-1d83-4d7a-847a-6fcfdfa65514", "content": "用户儿子一直想养狗，用户计划带儿子去宠物公园观察和熟悉狗狗", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户提供了更具体的信息，说明儿子想养的是狗，并且用户有带儿子去宠物公园熟悉狗狗的计划，这是对原有语义记忆的补充和细化", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0567b9dc-9587-4f63-b311-b71a52eb08eb", "content": "用户担心工作太忙无法照顾宠物", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户的生活状态和顾虑是重要的语义记忆，有助于未来提供符合其实际情况的宠物饲养建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c464149d-4067-4634-b77a-57620a9cdd26", "content": "用户偏好导航时避开古翠路，因为该路段交通拥堵严重", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提出古翠路堵车严重并要求避开该路段，这是持续性的导航偏好信息，与现有记忆395163e1和f8174d85类似，都是用户的路线规划偏好，具有未来使用价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "6d5e3742-16f5-470e-b05d-6613f35fa494", "content": "用户不喜欢开隧道，觉得压抑，偏好导航时选择地面道路避开隧道", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对隧道的持续性偏好（不喜欢开隧道感觉压抑），这是稳定的导航路线偏好，与现有记忆中的其他路线偏好（避开大货车、文一西路、古翠路）类似，对未来提供导航服务有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "01abc7b9-2f31-44a3-8529-c1ef61a75808", "content": "用户熟悉科技园路路况，知道该路段在早高峰时段容易堵车", "retention_type": "semantic", "created_at": "2024-06-22T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到以前经常走科技园路并了解其早高峰拥堵特征，这是用户对特定路段的持续性认知和经验，属于稳定的地理知识，对未来导航规划有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e2d76a92-c8f0-421a-89d3-d78fd4267701", "content": "用户在2024年6月17日去过浙江省人民医院朝晖院区", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在具体时间点的单一就医事件，属于情节记忆，记录用户的就医历史有助于未来提供医疗相关服务", "time_normalized": false}, "invalid_at": "2024-06-17T00:00:00", "vector": null}]
</MEMORIES>

---
