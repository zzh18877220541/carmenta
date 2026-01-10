# Manager Prompt #40

- **Agent**: manager
- **ID**: 40
- **Time**: 2025-12-30 17:39:58
- **Session**: 3
- **Turn**: 10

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
2024-06-20T14:23:41
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 9, "speaker": "user", "text": "对了，我看导航上显示快到西溪湿地了。你知道附近最近有没有什么宠物相关的活动吗？比如宠物集市或者狗狗社交活动什么的，我家金毛挺喜欢和其他狗狗玩的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 9, "speaker": "assistant", "text": "正在为您查询西溪湿地附近的宠物活动...查到了！本周末（6月22-23日）在西溪天堂艺术中心有个\"萌宠嘉年华\"活动，有宠物集市、狗狗才艺表演和社交区，很多金毛主人都会带狗狗去。另外距离公园3公里的\"汪星人乐园\"每周四下午有固定的狗狗社交聚会，您家金毛肯定会喜欢！需要我帮您导航到活动地点吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_position", "description": null, "arguments": {"keyword": "西溪湿地公园附近宠物活动", "city": "杭州"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 10, "speaker": "user", "text": "嗯，现在车里温度感觉怎么样？你觉得24度合适吗？还是想调高一点或者低一点？我看狗狗现在也挺舒服的，不过我想知道你平时更喜欢车里保持什么温度。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 10, "speaker": "assistant", "text": "24度挺合适的！我看您和狗狗现在都很舒服，这个温度既不会让您觉得冷，金毛也不会因为毛发厚而感到闷热。我已经记住这个温度偏好了，以后带狗狗出行可以直接调到这个温度。对了，如果狗狗开始频繁喘气或者您觉得有点凉，随时告诉我，我再帮您微调。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "车内空调温度24度，用户和金毛都感觉舒适", "category": "temperature", "tags": ["空调", "温度", "宠物出行", "金毛"]}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "ac61a879-1a31-4685-96d5-94b470c72b7b", "content": "用户住在杭州数字娱乐产业园，地址是文一西路75号", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户的居住地址是重要的个人信息，属于长期稳定的事实，未来可能用于导航、位置相关服务等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "effa1186-72aa-4a13-8976-1e6975adf5d2", "content": "用户2024年6月23日（周日）晚上7点半在黄龙体育中心看球赛，座位是西看台C区", "retention_type": "episodic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户补充了球赛的具体时间、地点和座位信息，更新原有的球赛记忆以包含完整详细信息", "time_normalized": false}, "invalid_at": "2024-06-23T00:00:00", "vector": null}, {"id": "c35065cc-c441-420d-8561-8c7aef8e683e", "content": "用户居住的小区（杭州数字娱乐产业园）停车位紧张，很多临时车位被人放地锁占用导致无法停车", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户的停车困扰是一个持续性问题，属于居住环境的长期特征，未来在涉及停车、出行安排时可以提供针对性建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "749a8ff2-f4f0-4a9a-840a-b56c86aff187", "content": "用户在杭州数字娱乐产业园拥有两个固定车位：地下车位B12号（地下一层）和地面车位A06号（2号楼东侧楼梯口附近）。用户不喜欢停地下车库（原因：潮湿、进出需要绕一大圈、太乱堆了很多杂物、停车需要小心翼翼），更偏好停地面车位A06，但该位置经常被访客或送外卖的临时占用，用户对此感到无奈。用户最近在考虑改造地下车库B12以改善使用体验", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户补充了地下车位B12的新问题（太乱、堆满杂物、停车困难）以及有改造车库的意向，这些是对现有停车偏好记忆的重要补充信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "9d0219e6-d211-4cf5-8769-42fc1e2d4953", "content": "用户2024年6月23日去黄龙体育中心看球赛，有兴趣在看球前后参观黄龙体育中心附近的展览或音乐节活动", "retention_type": "episodic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户询问6月23日球赛当天在黄龙体育中心附近的活动安排，这是与特定日期和事件相关的一次性计划，属于情节记忆", "time_normalized": false}, "invalid_at": "2024-06-24T00:00:00", "vector": null}, {"id": "1ba719bd-18a6-408c-a5a1-8f6d912d40f7", "content": "用户平时开车或睡前喜欢听播客", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户的播客收听习惯是一个持续性的兴趣偏好，未来可用于推荐相关内容和服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1adba3ee-bef0-4ec3-a184-2b444cf767e5", "content": "用户喜欢科技互联网和商业财经类播客（因为从事技术工作），睡前偏好文化历史或故事类播客，喜欢轻松不烧脑的内容", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户的播客类型偏好是持续性的兴趣特征，可用于未来内容推荐和个性化服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "774a0ea8-c0f3-4079-abc2-b7aa4aec24b6", "content": "用户习惯将电动车充电到90%就停止，认为这样对电池比较好能延长使用寿命", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户的充电习惯是一个持续性的使用偏好，未来在充电提醒、电池管理等场景中可以提供个性化服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "636d6987-5c86-4d63-8a0c-4f470d1f2c7e", "content": "用户有一只金毛犬，性格温顺，在车里比较老实但有时会流口水，毛发较厚散热慢，对高温比较敏感，掉毛非常厉害（每次出去玩回来车里到处都是狗毛）。用户会在后备箱垫上防水垫以应对狗狗流口水的情况。狗狗在车里有时会紧张，用户会播放舒缓的音乐帮助狗狗放松。狗狗喜欢和其他狗狗玩，社交性较好", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "用户提到金毛喜欢和其他狗狗玩，这是狗狗的一个持续性社交特征，补充到现有的宠物记忆中，未来在推荐宠物活动、社交场所时可以提供针对性建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d1c961fb-4544-4da2-818a-f8c5763c36e9", "content": "用户2024年6月20日带狗狗去西溪湿地公园玩", "retention_type": "episodic", "created_at": "2024-06-20T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "用户补充了具体目的地信息，更新原有的出行计划以包含完整的地点信息", "time_normalized": false}, "invalid_at": "2024-06-20T00:00:00", "vector": null}]
</MEMORIES>

---
