# Manager Prompt #15

- **Agent**: manager
- **ID**: 15
- **Time**: 2026-01-09 16:15:02
- **Session**: 10
- **Turn**: 7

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
2024-06-22T08:17:45
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 6, "speaker": "user", "text": "项目估计还得一个月左右才能收尾，现在正是攻坚阶段。对了，前面路口是不是该左转了？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 6, "speaker": "assistant", "text": "对，前面300米路口左转，然后沿着上塘路直行就可以了。项目攻坚阶段确实辛苦，不过也快看到曙光了，再坚持一个月！等项目收尾了，周末去威尔士好好练一场，把这段时间的压力都释放出来。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 7, "speaker": "user", "text": "好，谢谢提醒。对了面壁同学，现在大概还有多久能到医院？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 7, "speaker": "assistant", "text": "根据目前路况，预计还有18分钟左右到达浙江省人民医院朝晖院区。前面左转后沿上塘路直行就快到了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "c07c8df3-589e-482e-b6cf-0ef1dfe3b7ac", "content": "用户驾驶理想L9车型，车身较大，在一些老停车场停车比较费劲，对停车位宽敞度有较高要求", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "用户补充了关于理想L9车身大、在老停车场停车困难的信息，这是对车辆使用特征的重要补充，有助于未来提供停车场推荐和导航服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "395163e1-6f59-4ad0-bd85-a1a02dffaadb", "content": "用户不喜欢有大货车的路段，认为大货车行驶速度慢令人烦躁，偏好导航时避开大货车较多的路段", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户的导航路线偏好是持续性的语义记忆，对未来提供导航服务有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c097ddb2-a223-49ad-a1a8-e7e689070814", "content": "用户有儿子", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户的家庭成员信息是重要的语义记忆，有助于未来提供更个性化的服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "458cb21c-5f4a-457c-bd95-f60272449555", "content": "用户喜欢城西宠物乐园（西溪路288号），认为适合带孩子去", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户对特定地点的偏好是持续性的语义记忆，对未来推荐类似场所有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f8174d85-c5aa-426a-a6c0-2ecca9bc3fcc", "content": "文一西路在2024年6月中旬正在修路施工，交通拥堵严重，用户偏好导航时避开该路段", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提出文一西路修路堵车的情况和避开该路段的偏好，这是持续性的导航偏好信息，与现有记忆395163e1（避开大货车路段）类似，都是用户的路线规划偏好，具有未来使用价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1f2e05ad-1d83-4d7a-847a-6fcfdfa65514", "content": "用户儿子一直想养狗，用户计划带儿子去宠物公园观察和熟悉狗狗", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户提供了更具体的信息，说明儿子想养的是狗，并且用户有带儿子去宠物公园熟悉狗狗的计划，这是对原有语义记忆的补充和细化", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0567b9dc-9587-4f63-b311-b71a52eb08eb", "content": "用户担心工作太忙无法照顾宠物", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户的生活状态和顾虑是重要的语义记忆，有助于未来提供符合其实际情况的宠物饲养建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c464149d-4067-4634-b77a-57620a9cdd26", "content": "用户偏好导航时避开古翠路，因为该路段交通拥堵严重", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提出古翠路堵车严重并要求避开该路段，这是持续性的导航偏好信息，与现有记忆395163e1和f8174d85类似，都是用户的路线规划偏好，具有未来使用价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f3315f66-3d8b-4184-8cdf-860c938fc183", "content": "用户计划这周末（2024年6月22日-23日）带儿子去翠湖公园玩", "retention_type": "episodic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到这周末的具体计划，这是一个即将发生的具体事件，属于情节记忆", "time_normalized": false}, "invalid_at": "2024-06-23T00:00:00", "vector": null}, {"id": "620ec1a6-e58a-4fc7-8193-e8eaeadab993", "content": "用户导航偏好：不需要特意避开高架或快速路，只需尽量避开拥堵路段即可", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了导航路线偏好，这是持续性的导航习惯，与现有的路线偏好记忆（避开大货车、文一西路、古翠路）属于同一类别，对未来提供导航服务有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1cbf2234-e37e-434f-b8cc-767e0aa33e33", "content": "用户在2024年6月16日去过浙江省人民医院朝晖院区", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到六天前去过该医院，这是一个具体时间点发生的单一事件，属于情节记忆，可能与用户的就医历史相关，有助于未来提供医疗相关服务", "time_normalized": false}, "invalid_at": "2024-06-16T00:00:00", "vector": null}, {"id": "3609c37b-bf34-466b-99b5-a7d4cdf8d925", "content": "用户最近因工作太忙，好久没去健身房锻炼", "retention_type": "episodic", "created_at": "2024-06-22T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到最近工作忙导致长时间未去健身房，这是当前时间段的具体状态描述，属于情节记忆，反映了用户当前的生活状态", "time_normalized": false}, "invalid_at": "2024-07-22T00:00:00", "vector": null}, {"id": "3e9cc81d-6baa-441a-9a91-cab6d604f3bf", "content": "用户之前主要在威尔士健身房锻炼，运动项目包括跑步和力量训练（撸铁），之前保持一2024年6月19日（周三）四次的锻炼频率", "retention_type": "semantic", "created_at": "2024-06-22T00:00:00", "updated_at": null, "metadata": {"reason": "用户的健身习惯、常去的健身房和运动项目是持续性的偏好信息，对未来提供健身相关建议和服务有重要参考价值", "time_normalized": true}, "invalid_at": null, "vector": null}, {"id": "1eeda9d9-c083-407a-bfe6-ab027a0a4fbb", "content": "用户在2024年5月中旬至6月下旬期间因项目赶工，经常晚上九十点才下班，导致无法坚持健身房锻炼", "retention_type": "episodic", "created_at": "2024-06-22T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到最近一个多月的具体工作状态和下班时间，这是特定时间段内的事件，属于情节记忆", "time_normalized": false}, "invalid_at": "2024-07-22T00:00:00", "vector": null}, {"id": "fb39ac61-c39b-43d6-8453-2e6ffecdd217", "content": "用户常去的威尔士健身房位于古墩路印象城，距离家开车约十分钟", "retention_type": "semantic", "created_at": "2024-06-22T00:00:00", "updated_at": null, "metadata": {"reason": "用户提供了常去健身房的具体位置和距离信息，这是持续性的地点偏好信息，与现有记忆3e9cc81d（威尔士健身房锻炼习惯）相关联，对未来提供健身场所推荐和导航服务有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "33b8a059-b540-483b-85fb-5deaab99a9be", "content": "用户当前项目预计在2024年7月下旬（约一个月后）收尾，目前正处于攻坚阶段", "retention_type": "episodic", "created_at": "2024-06-22T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到项目还需一个月左右收尾且正处于攻坚阶段，这是特定时间段内的工作状态，属于情节记忆，与现有记忆1eeda9d9（项目赶工导致无法健身）相关联，有助于理解用户当前生活状态和未来时间安排", "time_normalized": false}, "invalid_at": "2024-07-22T00:00:00", "vector": null}]
</MEMORIES>

---
