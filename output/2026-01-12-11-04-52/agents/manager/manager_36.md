# Manager Prompt #36

- **Agent**: manager
- **ID**: 36
- **Time**: 2026-01-12 11:36:33
- **Session**: 6
- **Turn**: 5

---

## Prompt Content

### [SYSTEM]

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
- 这条记忆是否在以后存在使用的可能性。如果认为不会使用，则直接输出 noop

**工具调用与记忆管理**
⚠️ **重要**：即使助手调用了类似 `save_preference`、`save_memory`、`add_schedule` 等"保存"类型的工具，你仍然需要执行记忆操作。
- 工具调用只是助手的**行为模拟**，并没有真正保存到记忆系统
- **你是唯一负责记忆存储的系统**，不要因为看到工具调用就输出 noop
- 如果对话中包含有价值的信息，无论助手是否调用了工具，都应该执行相应的记忆操作

**时间管理**
- 对于情节记忆，`invalid_at`（过期时间）的设定原则是：在过期时间之前情节记忆都有效，在此之后过期或者无效
    - 用户在 2025 年 9 月 17 号腹痛，那么过期时间就是 2025 年 9 月 17 号
    - 用户要在 2024 年 2 月 9 号开会，那么过期时间就是 2024 年 2 月 9 号

## 操作类型：

### 1. **add**: 添加新记忆
- **情节记忆**: 总是添加新记忆（保留时间线）
- **语义记忆**: 仅当没有相关现有记忆时添加

### 2. **update**: 更新现有记忆
- **情节记忆**: 通常不更新（除非是对同一事件的补充描述）
- **语义记忆**: 当新信息与现有记忆冲突或补充时更新

### 3. **delete**: 删除过时记忆
- 当信息明确错误或过时时使用

### 4. **noop**: 无操作
- 当对话中没有值得记忆的信息时使用

## 输出格式

请以 JSON 格式输出操作列表：

```json
{
  "operations": [
    {
      "type": "add",
      "content": "记忆内容",
      "retention_type": "episodic 或 semantic",
      "reason": "添加原因",
      "created_at": "YYYY-MM-DD 或 null",
      "updated_at": null,
      "invalid_at": "YYYY-MM-DD 或 null"
    },
    {
      "type": "update",
      "memory_id": "要更新的记忆ID",
      "content": "更新后的内容",
      "retention_type": "episodic 或 semantic",
      "reason": "更新原因",
      "updated_at": "YYYY-MM-DD"
    },
    {
      "type": "delete",
      "memory_id": "要删除的记忆ID",
      "reason": "删除原因"
    },
    {
      "type": "noop",
      "reason": "不操作的原因"
    }
  ]
}
```

注意：
- 只输出 JSON，不要输出其他内容
- operations 数组可以包含多个操作，也可以只有一个 noop
- 日期格式统一使用 YYYY-MM-DD，如果没有具体日期则填 null

---

### [HUMAN]

## 输入信息

<timestamp>
2024-06-20T18:25:17
</timestamp>

<previous_turn>
上一轮用户: {"id": 4, "speaker": "user", "text": "好的，麻烦你重新导航一下，对了，你刚才说19点左右到家是吧？那我现在就给我老婆发个消息", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 4, "speaker": "assistant", "text": "", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</previous_turn>

<current_turn>
本轮用户: {"id": 5, "speaker": "user", "text": "面壁同学，放点音乐吧，下班路上听点歌放松一下", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 5, "speaker": "assistant", "text": "已经开始播放下班放松歌单啦！如果想换歌或者换个风格，随时跟我说哦~", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</current_turn>

<memories>
[{"id": "e9b99011-7297-492a-94aa-06659c483570", "content": "用户已经购买并使用电动车，之前关注过电动车的成本优势（市区通勤油费一千多vs电费两三百），身边有多位同事也已换电动车", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户已经从考虑购买电动车变为实际使用电动车，需要更新记忆以反映当前状态", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "489092f2-fe0c-40f1-a6d7-70f9615fa6ad", "content": "用户开的是电动车，在杭州工作，公司位于滨江区网商路附近", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户提到「刚从公司出来」且位置在滨江区网商路，这是关于用户工作地点的稳定信息，应该更新到现有的位置记忆中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0bcf1769-828d-4051-b284-4719e27b0bb4", "content": "用户偏好使用充电功率高的快充桩", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对高功率快充桩的偏好（「充电功率高一点的」），这是一个可复现的使用偏好，未来在推荐充电站时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f7b8571c-fc43-4850-b681-46cfe9cdd994", "content": "用户对电动车有电量焦虑，担心充电站不可用而白跑一趟", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了对电动车使用的真实感受：平时开着爽但偶尔有电量焦虑，这是一个持续性的心理特征，可以帮助未来更好地理解用户需求并提供针对性建议（如提前提醒充电、推荐可靠充电站等）", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d705d84e-ac97-475e-8321-6249ac4ba57e", "content": "用户平时在公司和家里的充电桩充电，基本够用", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的常规充电习惯，是一个稳定的行为模式，对未来了解用户充电需求有价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f286f34f-a474-4491-b295-7644c1579dcb", "content": "用户父母住在杭州拱墅区", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户家庭成员居住地的稳定信息，未来可用于路线规划和充电提醒", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b15f7697-d895-46d8-8de0-f15fb3f946d2", "content": "用户家住在杭州西湖区文三路附近，离公司（位于滨江区网商路）约十几公里，从公司开车回家走高速晚高峰约需35-40分钟", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "助手提供了从公司到家的具体通勤时间信息（35-40分钟），这是对现有居住地记忆的有价值补充，可以帮助未来更准确地进行时间规划", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0ad4a5e4-6371-4f3d-9e0d-1f739e6b0da7", "content": "用户有保护电池的充电习惯，平时充电一般充到80%就停止，不会充满", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的一个持续性充电偏好和习惯，未来在充电建议和电池管理方面可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f2f9d30d-9a43-4a74-875c-8b3af6180bd9", "content": "用户的工作时间包括2024年6月10日（周一），需要到公司上班", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到「明天周一还得来公司」，这反映了用户的工作安排模式，是一个持续性的工作特征", "time_normalized": true}, "invalid_at": null, "vector": null}, {"id": "e5f803ad-02cc-40cf-a394-be7d89c0d7fc", "content": "用户偏好地下停车场，认为夏天不晒且凉快", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对地下停车场的偏好及原因，这是一个持续性的停车偏好，未来在推荐停车场或规划路线时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e0d72510-32fe-4a51-aaf5-446c88d38720", "content": "用户偏好停车位离电梯近，方便拿东西", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了希望停车位离电梯近的偏好，这是一个持续性的停车习惯，未来在推荐停车场或停车位时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "53c2b6f2-ed43-451d-abea-63b6fdd772ec", "content": "用户开的是特斯拉Model Y", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到自己的车型是Model Y，这是关于用户车辆的稳定信息，可以补充到现有的电动车记忆中，对未来充电桩兼容性、停车位推荐等场景有价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "9cb92e7c-e061-4fd9-98cc-64c6c071cb3a", "content": "用户看电影比较看重剧情，不喜欢纯特效堆砌的电影", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对电影类型的偏好，这是一个持续性的娱乐偏好，未来在推荐电影或娱乐活动时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e1607722-5ceb-4f62-9473-be213ba74b29", "content": "用户喜欢看悬疑片", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对悬疑片的喜好（「我挺喜欢看悬疑片的」），这是一个持续性的娱乐偏好，可以补充到现有的电影偏好记忆中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "a49f9ebc-e8b2-4323-8df9-f70494c05dde", "content": "用户对文艺片也有兴趣，认为可以用来放松和缓解工作压力", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了对文艺片的兴趣及原因（「看点文艺片放松一下也挺好」），这是另一个持续性的娱乐偏好，与悬疑片偏好并存", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "5d55ed2f-6ad2-402b-aebf-ddd1dbb14ec5", "content": "用户在2024年6月17日反映最近工作压力比较大", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到「最近工作压力挺大的」，这是一个特定时间段的状态描述，可能影响近期的娱乐选择和需求，属于情节记忆", "time_normalized": false}, "invalid_at": "2024-07-17T00:00:00", "vector": null}, {"id": "c0654a6f-47db-4fdd-ac0d-8adcb24dc92b", "content": "用户偏好看完电影后能放松心情的影片类型，在工作压力大时倾向选择舒缓节奏的文艺片而非刺激的悬疑片", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户在面对《默杀》和《走走停停》的选择时，最终选择了文艺片来放松，这反映了一个持续性的观影偏好模式：在压力状态下倾向选择放松类型的影片", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "eeb461be-e20e-4bd7-ba81-3d8d82587191", "content": "用户在路线规划时的绕行偏好：如果绕行距离在5公里以内且能节省时间，优先选择绕行避开拥堵；如果绕行超过10公里，宁愿等待也不愿意绕太远；对高速公路和收费路段没有限制", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户提供了更详细和具体的绕行偏好规则，包括5公里和10公里的具体阈值，以及对高速和收费的态度，需要更新现有的导航偏好记忆以反映完整的决策规则", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "9844c37a-0336-495e-8d2d-18053d5b9263", "content": "用户在堵车或心情烦躁时偏好听舒缓的音乐来放松", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了在特定情境下（堵车、心情烦躁）的音乐偏好，这是一个可复现的娱乐偏好模式，未来在类似场景下可以主动推荐舒缓音乐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d3abe626-da6a-45b9-801a-a873d8ebe05c", "content": "用户平时喜欢听流行音乐和轻电子音乐", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了日常的音乐偏好（「我平时比较喜欢听流行音乐，还有一些轻电子的也不错」），这是一个持续性的娱乐偏好，可以补充到现有的音乐偏好记忆中，未来在推荐音乐时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b8a5cc2d-e5fb-428e-924b-f858c82ad56e", "content": "用户平时上班赶时间，非常讨厌堵车，希望导航时自动避开拥堵路段", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对堵车的强烈厌恶（「最烦堵车了」）和对导航避堵的需求，这是一个持续性的出行偏好，未来在规划路线时应该优先考虑避开拥堵", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e3b25c8b-8a0b-45b5-abe8-35a673640a59", "content": "用户在2024年6月19日晚上9点左右，妻子突然发烧到38度多并伴有头疼症状，家里退烧药用完，需要紧急前往国大药房长寿路店购买布洛芬或对乙酰氨基酚等退烧药", "retention_type": "episodic", "created_at": "2024-06-19T00:00:00", "updated_at": "2024-06-19T00:00:00", "metadata": {"reason": "补充了妻子发烧的具体症状（38度多、头疼）和用户计划购买的药品类型，这些是对同一事件的详细描述", "time_normalized": false}, "invalid_at": "2024-06-20T00:00:00", "vector": null}, {"id": "86d683ed-837a-4224-be87-bdfc84dfcf79", "content": "用户已婚，有妻子", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到「我老婆」，这是关于用户家庭状况的稳定信息，对未来理解用户的生活场景和需求有价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "ed58124b-ea42-4ba1-aa5a-6d6581ed9407", "content": "用户居住地附近有国大药房长寿路店（地址：上海市普陀区长寿路432号），这是离用户最近的24小时药店", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户居住地周边设施的稳定信息，未来在类似紧急情况下可以快速提供帮助。同时这条信息也暗示用户可能住在上海普陀区附近，与之前记忆中的杭州地址存在冲突，需要注意", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "a5d6c82e-9d15-4a31-930e-5407f0c63deb", "content": "用户妻子在发烧时会出现头疼症状", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户妻子健康特征的信息，虽然是在特定事件中提到的，但发烧伴头疼可能是一个持续性的身体反应模式，未来在类似情况下可以提供更针对性的建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "061d9901-77a9-4c78-aab1-2ef6773de41c", "content": "用户妻子在发烧时会出现怕冷症状，需要盖被子保暖", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户妻子在发烧时的身体反应特征，与已有的'发烧伴头疼'记忆类似，是一个可能重复出现的健康特征，未来在类似情况下可以提供更全面的护理建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "008a640d-3c4e-4562-88fa-8a13148f1b83", "content": "用户在家人生病时会采取适当的护理措施（如盖被子保暖、让病人喝温水），表现出细心和关爱", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户在妻子发烧时的一系列行为（量体温、盖被子、询问是否需要喝热水）反映了其性格特征和家庭关系模式，这是一个持续性的行为特征，有助于更好地理解用户", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0a26ebbe-d625-4648-b13a-232c6c1e404a", "content": "用户在晚高峰时段偏好选择高速路线回家，认为市区会堵得厉害", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了在晚高峰时段的路线选择偏好（走高速而非市区），这是一个可复现的出行决策模式，未来在类似时段规划路线时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b641e68b-d91e-4027-b227-089a84cacf48", "content": "用户已婚，妻子也住在杭州西湖区文三路附近的家中", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到要跟老婆说到家时间，结合之前记忆中用户已婚的信息和居住地信息，可以确认妻子也住在同一地址，这是对家庭状况的补充", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d4277309-0238-48fd-8daf-4eabd73e5e9f", "content": "用户在2024年6月20日18:25左右下班从公司（滨江区网商路）开车回家（西湖区文三路），预计19:00-19:05到家，并计划提前通知妻子到家时间", "retention_type": "episodic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在特定时间点的具体事件，包含了用户的通勤行为和与妻子的沟通计划，属于情节记忆", "time_normalized": false}, "invalid_at": "2024-06-20T00:00:00", "vector": null}, {"id": "bb249c79-f0c8-408b-a643-c609becb0e05", "content": "用户有在到家前提前通知妻子的习惯，会告知预计到家时间", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户主动提出要给妻子发消息告知到家时间，这反映了一个持续性的沟通习惯和对家人的关心，未来在类似场景下可以主动提醒用户通知家人", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

---
