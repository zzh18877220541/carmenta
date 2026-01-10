# Manager Prompt #33

- **Agent**: manager
- **ID**: 33
- **Time**: 2026-01-04 15:11:46
- **Session**: 5
- **Turn**: 5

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
2024-06-19T18:32:15
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 4, "speaker": "user", "text": "嗯，地下停车场好，我打算买点菜回去做饭。对了，我想买点食材做川菜，你知道这个超市哪个区域有川菜常用的食材吗？比如豆瓣酱、花椒这些。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 4, "speaker": "assistant", "text": "华润万家超市我不太清楚具体的内部布局，不过一般大型超市的调味品区都会有豆瓣酱、花椒这些川菜调料。您到了之后可以问下工作人员或者看导购牌，调味品区通常在超市中部或后部。您还需要买其他什么食材吗？我可以帮您列个清单。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "华润万家超市我不太清楚具体的内部布局，不过一般大型超市的调味品区都会有豆瓣酱、花椒这些川菜调料。您到了之后可以问下工作人员或者看导购牌，调味品区通常在超市中部或后部。您还需要买其他什么食材吗？我可以帮您列个清单。"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 5, "speaker": "user", "text": "那我想做个水煮鱼，除了调料，你觉得买什么鱼比较合适？我看超市生鲜区鱼的种类挺多的，不知道哪种口感好。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 5, "speaker": "assistant", "text": "做水煮鱼的话，我推荐草鱼或者黑鱼。草鱼肉质比较嫩，刺也少，价格实惠，适合家常做法。黑鱼肉质更紧实，没有小刺，口感更爽滑，就是价格会贵一些。如果是第一次做，建议选草鱼，让超市帮忙处理成片，回家直接腌制就行。对了，水煮鱼的关键是最后浇热油，一定要把油烧到冒烟再浇，这样花椒和辣椒的香味才能完全激发出来。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "835d4202-3e2c-42f8-9451-25e9a17200bb", "content": "用户有一只狗，这只狗比较怕热", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户明确提到'我家狗子比较怕热'，这是关于其宠物的长期稳定特征，需要更新现有记忆以补充完善", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f0326e4f-0079-4049-9892-4ec7d4dd9841", "content": "用户养了一只金毛犬（大型犬）", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确说明家里养的是金毛，属于大型犬，这是关于宠物的稳定特征信息，需要补充到现有宠物记忆中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e74a2002-62ef-4436-95f4-901bb5deb5c9", "content": "用户偏好车内温度20度", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表示'现在温度20度我感觉挺舒服的'，这是关于其温度偏好的稳定信息，对未来车辆温控设置有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "ecf8610f-55ac-4ecf-be06-61b84e0614ee", "content": "用户居住在杭州西湖区", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到'我现在在西湖区家附近'，表明其居住地在杭州西湖区，这是稳定的地理位置信息，对未来提供本地化服务有价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d5d2b6e8-0175-4098-8071-feeddfcb5a1e", "content": "用户喜欢开车兜风来放松心情，偏好湖边或山路等风景路线", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了通过开车兜风来换心情、呼吸新鲜空气的需求，并明确偏好湖边或山路风景，这是其休闲放松的稳定偏好，对未来推荐活动有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "341f98ac-ee44-4b32-9b58-ffce468fca2f", "content": "用户平时喜欢流行音乐和轻电子音乐，开车时觉得带劲；兜风放松时偏好舒缓轻松的音乐；晚上开车时更喜欢听舒缓的歌曲（民谣或轻音乐）以缓解疲劳；雨天驾驶时喜欢有氛围感的电子音乐，享受雨声与音乐混合的意境", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户补充了不同场景下的音乐偏好：晚上开车偏好民谣/轻音乐，雨天偏好氛围感电子音乐，这是对现有音乐偏好记忆的重要补充和完善", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "ed1bfcc5-9e84-4d19-89d8-cbd0b0fad49f", "content": "用户比较喜欢地下停车场，因为遮阳、不怕下雨，且离电影院入口一般都比较近", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对地下停车场的持续性偏好及原因，这是稳定的停车场选择偏好，对未来推荐停车场有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1971763e-c477-4d1e-bbe2-a31a099d37a1", "content": "用户平时喜欢看科幻片和动作片，特别喜欢特效震撼、视觉效果炸裂的电影（如《沙丘2》）", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户进一步明确了在科幻动作片中更偏好特效震撼、视觉效果炸裂的类型，这是对现有观影偏好记忆的重要补充和细化", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0858b636-c31a-4227-9f39-bf99c3a4bd2d", "content": "用户2024年6月18日晚上去万达影城观看20:15场次的《沙丘2》电影", "retention_type": "episodic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表示要赶20:15那场《沙丘2》，这是一个具体时间点的单一观影事件", "time_normalized": false}, "invalid_at": "2024-06-19T00:00:00", "vector": null}, {"id": "b4fcc22a-61c0-4393-b292-dd389b687752", "content": "用户认为杭州停车越来越难，尤其周末去商场或热门商圈时经常需要绕好几圈才能找到车位，有时候还得停到很远的地方再走过来；因此现在出门都会提前查看停车情况，或者直接找有地下停车场的地方", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户补充了停车难的具体场景（周末商圈）和应对策略（提前查看停车情况、选择地下停车场），这是对现有停车体验记忆的重要补充和完善", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e1126e49-f488-486a-a8b8-3d7098968875", "content": "用户家庭住址：西湖区文三路369号颐高数码广场公寓", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提供了家庭详细地址，这是稳定的居住信息，可更新现有的'用户居住在杭州西湖区'记忆，使地址更加精确，对未来导航回家、推荐周边服务等场景有重要价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3fdb1c9e-54e6-4ee1-9fe3-aa4626b97544", "content": "用户喜欢做川菜", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了想买食材做川菜的意图，这是关于其烹饪偏好的稳定信息，对未来推荐餐厅、食材、菜谱等有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
