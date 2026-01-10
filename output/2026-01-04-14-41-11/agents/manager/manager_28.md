# Manager Prompt #28

- **Agent**: manager
- **ID**: 28
- **Time**: 2026-01-04 15:07:32
- **Session**: 4
- **Turn**: 8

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
2024-06-18T19:23:47
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 7, "speaker": "user", "text": "好啊，那就导航去万达影城地下停车场吧，正好赶上20:15那场。对了面壁同学，你说现在杭州停车是不是越来越难了？我感觉每次出来都要找半天车位", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 7, "speaker": "assistant", "text": "好的，正在为您导航至万达影城地下停车场...导航已开始，预计5分钟到达，时间充裕。说到停车难的问题，确实杭州这几年车越来越多了，尤其是商圈和热门地段，周末找车位真是个挑战。不过您选地下停车场这个习惯挺好的，一般车位会相对多一些，而且提前查好停车场位置能省不少时间。您平时出门也经常遇到这种情况吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "万达影城地下停车场", "latitude": 30.2741, "longitude": 120.1551}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 8, "speaker": "user", "text": "是的，尤其周末去商场或者热门商圈，真的是绕好几圈才能找到车位。有时候还得停到很远的地方再走过来，特别麻烦。所以我现在出门都会提前看看停车情况，或者直接找那种有地下停车场的地方", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 8, "speaker": "assistant", "text": "理解您的感受，周末商圈确实车位紧张。您这个习惯特别好，提前规划停车能省不少时间和精力。我已经记住了您的停车偏好，以后给您推荐目的地时，会优先考虑有地下停车场且车位充足的地方。对了，咱们现在快到万达影城了，您可以准备一下进场啦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户周末去商场或热门商圈时经常需要绕好几圈才能找到车位，有时候还得停到很远的地方再走过来，所以现在出门都会提前看看停车情况，或者直接找那种有地下停车场的地方", "category": "parking", "tags": ["停车习惯", "商场停车", "地下停车场", "提前规划"]}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "835d4202-3e2c-42f8-9451-25e9a17200bb", "content": "用户有一只狗，这只狗比较怕热", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户明确提到'我家狗子比较怕热'，这是关于其宠物的长期稳定特征，需要更新现有记忆以补充完善", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f0326e4f-0079-4049-9892-4ec7d4dd9841", "content": "用户养了一只金毛犬（大型犬）", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确说明家里养的是金毛，属于大型犬，这是关于宠物的稳定特征信息，需要补充到现有宠物记忆中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e74a2002-62ef-4436-95f4-901bb5deb5c9", "content": "用户偏好车内温度20度", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表示'现在温度20度我感觉挺舒服的'，这是关于其温度偏好的稳定信息，对未来车辆温控设置有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "ecf8610f-55ac-4ecf-be06-61b84e0614ee", "content": "用户居住在杭州西湖区", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到'我现在在西湖区家附近'，表明其居住地在杭州西湖区，这是稳定的地理位置信息，对未来提供本地化服务有价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d5d2b6e8-0175-4098-8071-feeddfcb5a1e", "content": "用户喜欢开车兜风来放松心情，偏好湖边或山路等风景路线", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了通过开车兜风来换心情、呼吸新鲜空气的需求，并明确偏好湖边或山路风景，这是其休闲放松的稳定偏好，对未来推荐活动有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "341f98ac-ee44-4b32-9b58-ffce468fca2f", "content": "用户平时喜欢流行音乐和轻电子音乐，开车时觉得带劲；兜风放松时偏好舒缓轻松的音乐；晚上开车时更喜欢听舒缓的歌曲（民谣或轻音乐）以缓解疲劳；雨天驾驶时喜欢有氛围感的电子音乐，享受雨声与音乐混合的意境", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户补充了不同场景下的音乐偏好：晚上开车偏好民谣/轻音乐，雨天偏好氛围感电子音乐，这是对现有音乐偏好记忆的重要补充和完善", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b0114795-42fb-4ea1-bab3-93e9b09b728c", "content": "用户2024年6月17日肠胃不太舒服，不想吃太辣的食物", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到今天肠胃不舒服不想吃辣，这是一个具体时间点的临时身体状况，属于情节记忆", "time_normalized": false}, "invalid_at": "2024-06-18T00:00:00", "vector": null}, {"id": "ed1bfcc5-9e84-4d19-89d8-cbd0b0fad49f", "content": "用户比较喜欢地下停车场，因为遮阳、不怕下雨，且离电影院入口一般都比较近", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对地下停车场的持续性偏好及原因，这是稳定的停车场选择偏好，对未来推荐停车场有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1971763e-c477-4d1e-bbe2-a31a099d37a1", "content": "用户平时喜欢看科幻片和动作片，特别喜欢特效震撼、视觉效果炸裂的电影（如《沙丘2》）", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户进一步明确了在科幻动作片中更偏好特效震撼、视觉效果炸裂的类型，这是对现有观影偏好记忆的重要补充和细化", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0858b636-c31a-4227-9f39-bf99c3a4bd2d", "content": "用户2024年6月18日晚上去万达影城观看20:15场次的《沙丘2》电影", "retention_type": "episodic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表示要赶20:15那场《沙丘2》，这是一个具体时间点的单一观影事件", "time_normalized": false}, "invalid_at": "2024-06-19T00:00:00", "vector": null}, {"id": "b4fcc22a-61c0-4393-b292-dd389b687752", "content": "用户认为杭州停车越来越难，每次出来都要找半天车位", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了对杭州停车难问题的持续性感受和体验，这是关于其所在城市停车状况的稳定认知，对未来提供停车建议有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
