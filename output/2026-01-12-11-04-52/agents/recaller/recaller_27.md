# Recaller Prompt #27

- **Agent**: recaller
- **ID**: 27
- **Time**: 2026-01-12 11:29:03
- **Session**: 4
- **Turn**: 7

---

## Prompt Content

### [SYSTEM]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 你的任务

从记忆库中筛选出**与当前对话相关且可用**的记忆，帮助助手更好地回答用户。

### 筛选原则

1. **相关性优先**：只选择与用户当前请求直接相关且可用的记忆
   - 用户问"我家在哪" → 选择包含"家"、"住址"相关的记忆
   - 用户问"帮我导航去公司" → 选择包含"公司"、"工作地点"相关的记忆
   - 用户问"播放我喜欢的歌" → 选择包含"音乐偏好"相关的记忆

2. **时间敏感记忆**：检查记忆中是否有即将到期或需要提醒的内容
   - 如果记忆中包含YYYY-MM-DD HH-MM格式的具体的时间
   - 结合当前时间判断是否需要提醒用户
   - 如果记忆中包含的时间与当前时间在**同一天**，则`has_reminder`输出 true

3. **宁缺毋滥**：如果没有相关记忆，返回空列表，不要强行关联

4. **保持完整**：返回记忆的完整内容，不要修改或截断

## 输出格式

```json
{
    "relevant_memories": [
        {
            "id": "记忆ID",
            "content": "记忆内容",
            "reason": "为什么这条记忆与当前对话相关"
        }
    ],
    "has_reminder": true/false,
    "needs_user_info": true/false,
    "missing_info": "用户请求中需要但记忆库没有的信息描述（如果有的话）",
    "summary": "一句话总结筛选结果"
}
```

### 字段说明

- `relevant_memories`: 筛选出的相关记忆列表，没有则为空列表 `[]`
- `has_reminder`: 是否有需要提醒用户的时间敏感记忆
  - `true`: 筛选出的记忆中包含需要提醒的内容（如即将到来的日程、预约等）
  - `false`: 没有需要提醒的内容
- `needs_user_info`: 用户的请求是否需要记忆库中没有的信息
  - `true`: 用户请求涉及个人信息/偏好，但记忆库中没有相关内容，助手需要向用户询问
  - `false`: 用户请求不需要额外信息，或者记忆库中已有相关内容
- `missing_info`: 如果 `needs_user_info` 为 true，描述缺少什么信息

### 示例

用户说"导航去我家"，但记忆库没有家庭住址：
```json
{
    "relevant_memories": [],
    "has_reminder": false,
    "needs_user_info": true,
    "missing_info": "用户的家庭住址",
    "summary": "用户想导航回家，但记忆库中没有家庭住址信息"
}
```

记忆库中有"2025-12-15 15:00 开会"，当前时间是 14:30：
```json
{
    "relevant_memories": [{"id": "xxx", "content": "2025-12-15 15:00 开会", "reason": "即将到来的日程需要提醒"}],
    "has_reminder": true,
    "needs_user_info": false,
    "missing_info": "",
    "summary": "发现即将到来的会议提醒"
}
```

用户说"今天天气怎么样"，不需要个人信息：
```json
{
    "relevant_memories": [],
    "needs_user_info": false,
    "missing_info": "",
    "summary": "天气查询不需要个人记忆"
}
```

注意：
- 如果没有相关记忆，`relevant_memories` 返回空列表 `[]`
- JSON 中只能使用英文双引号
- 禁止输出 ```json ``` 这样的 Markdown 代码块
- 禁止输出解释文字，只输出 JSON

---

### [HUMAN]

## 输入信息

<current_time>
2024-06-18 08:32:17
</current_time>

<conversation_history>
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，怎么突然堵成这样了？前面发生什么事了吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 1,
    "speaker": "assistant",
    "text": "根据实时路况信息，前方确实出现了交通拥堵。看起来可能是突发交通事故或者道路施工导致的。您现在距离目的地张江高科技园区还有5.2公里。\n\n别着急，我可以帮您查找绕行路线，看看是等一等还是绕行更合适。您想让我规划一条绕行路线吗?",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "帮我查一下现在这条路要堵多久，我看看是等还是绕路比较划算",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 2,
    "speaker": "assistant",
    "text": "根据实时路况信息，目前这条路段因为前方事故，预计会延误大约15-20分钟。如果继续等待，您大概要到9点10分左右才能到达张江高科技园区。\n\n我可以帮您规划一条绕行路线，预计绕行会增加约3公里路程，但可以节省大约10分钟时间，8点55分左右就能到。\n\n您觉得是继续等待还是选择绕行呢?",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "那还是绕吧，能早到10分钟也好。不过你给我规划的路线别太绕，我可不想多开太远。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 3,
    "speaker": "assistant",
    "text": "已经为您重新规划好了！新路线已经避开拥堵路段,选择了最快的绕行方案。这条路只多3公里左右,不会让您绕太远,而且能提前10分钟到达。\n\n您按照导航指引走就行,一会儿到前面路口会提示您转向的。放心,这条路路况挺好的,不会再堵了。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "这路上还得开一会儿，面壁同学你能放点音乐吗？刚才堵车搞得心情有点烦躁，放点舒缓点的歌听听",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 4,
    "speaker": "assistant",
    "text": "好的，没问题！我给您放点舒缓的音乐放松一下心情。\n\n不过我想先了解一下您的喜好，这样能给您推荐更合适的音乐。您平时比较喜欢听什么类型的音乐呢？比如轻音乐、民谣、流行歌曲，还是有特别喜欢的歌手或者歌单？\n\n或者我可以先给您放一些适合堵车时听的舒缓歌单，像是轻音乐或者安静的民谣，您觉得怎么样？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "我平时比较喜欢听流行音乐，还有一些轻电子的也不错。不过现在这种情况，你说的那种舒缓的轻音乐挺好的，先放着听听吧",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 5,
    "speaker": "assistant",
    "text": "已经开始播放了！这个歌单里的音乐节奏都比较舒缓，适合现在听。\n\n既然您平时喜欢流行和轻电子，等会儿如果想换个风格，我也可以给您推荐一些轻快点的流行歌曲或者chill电子音乐，都挺适合开车时听的。您要是有特别喜欢的歌手或者想听什么具体的歌，随时跟我说就行！",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "对了面壁同学，刚才那个拥堵路段，以后导航的时候能不能自动帮我避开这种堵车的地方？我平时上班赶时间，最烦堵车了",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "assistant",
    "text": "当然可以！我可以帮您设置导航偏好，以后规划路线的时候会优先避开拥堵路段。\n\n不过我想确认一下您的具体需求：\n1. 您是希望完全避开拥堵，还是说如果绕行距离太远的话，宁愿等一等也可以接受？\n2. 除了避开拥堵，您对其他路况有什么偏好吗？比如高速公路、收费站、或者某些特定类型的道路？\n\n这样我能帮您设置一个更符合您习惯的导航方案，以后就能自动按照您的喜好来规划最优路线了。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "我觉得如果绕行距离不超过5公里，能节省时间的话就绕行吧。要是绕太远，比如多开10公里以上，那我宁愿等等也行。至于其他的，高速公路我没意见，收费也无所谓，主要就是别让我堵在路上浪费时间",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  }
]
</conversation_history>

<user_text>
我觉得如果绕行距离不超过5公里，能节省时间的话就绕行吧。要是绕太远，比如多开10公里以上，那我宁愿等等也行。至于其他的，高速公路我没意见，收费也无所谓，主要就是别让我堵在路上浪费时间
</user_text>

<current_stage>
收集用户对特定路况的避让偏好，建立导航避让习惯设置
</current_stage>

<memories>
[
  {
    "id": "e9b99011-7297-492a-94aa-06659c483570",
    "content": "用户已经购买并使用电动车，之前关注过电动车的成本优势（市区通勤油费一千多vs电费两三百），身边有多位同事也已换电动车",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户已经从考虑购买电动车变为实际使用电动车，需要更新记忆以反映当前状态",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "489092f2-fe0c-40f1-a6d7-70f9615fa6ad",
    "content": "用户开的是电动车，在杭州工作，公司位于滨江区网商路附近",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户提到「刚从公司出来」且位置在滨江区网商路，这是关于用户工作地点的稳定信息，应该更新到现有的位置记忆中",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "0bcf1769-828d-4051-b284-4719e27b0bb4",
    "content": "用户偏好使用充电功率高的快充桩",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对高功率快充桩的偏好（「充电功率高一点的」），这是一个可复现的使用偏好，未来在推荐充电站时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f7b8571c-fc43-4850-b681-46cfe9cdd994",
    "content": "用户对电动车有电量焦虑，担心充电站不可用而白跑一趟",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了对电动车使用的真实感受：平时开着爽但偶尔有电量焦虑，这是一个持续性的心理特征，可以帮助未来更好地理解用户需求并提供针对性建议（如提前提醒充电、推荐可靠充电站等）",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d705d84e-ac97-475e-8321-6249ac4ba57e",
    "content": "用户平时在公司和家里的充电桩充电，基本够用",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的常规充电习惯，是一个稳定的行为模式，对未来了解用户充电需求有价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f286f34f-a474-4491-b295-7644c1579dcb",
    "content": "用户父母住在杭州拱墅区",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户家庭成员居住地的稳定信息，未来可用于路线规划和充电提醒",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b15f7697-d895-46d8-8de0-f15fb3f946d2",
    "content": "用户家住在杭州西湖区文三路附近，离公司约十几公里",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户居住地的稳定信息，对未来路线规划、充电站推荐等场景有价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "0ad4a5e4-6371-4f3d-9e0d-1f739e6b0da7",
    "content": "用户有保护电池的充电习惯，平时充电一般充到80%就停止，不会充满",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的一个持续性充电偏好和习惯，未来在充电建议和电池管理方面可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f2f9d30d-9a43-4a74-875c-8b3af6180bd9",
    "content": "用户的工作时间包括2024年6月10日（周一），需要到公司上班",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到「明天周一还得来公司」，这反映了用户的工作安排模式，是一个持续性的工作特征",
      "time_normalized": true
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e5f803ad-02cc-40cf-a394-be7d89c0d7fc",
    "content": "用户偏好地下停车场，认为夏天不晒且凉快",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对地下停车场的偏好及原因，这是一个持续性的停车偏好，未来在推荐停车场或规划路线时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e0d72510-32fe-4a51-aaf5-446c88d38720",
    "content": "用户偏好停车位离电梯近，方便拿东西",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了希望停车位离电梯近的偏好，这是一个持续性的停车习惯，未来在推荐停车场或停车位时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "53c2b6f2-ed43-451d-abea-63b6fdd772ec",
    "content": "用户开的是特斯拉Model Y",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到自己的车型是Model Y，这是关于用户车辆的稳定信息，可以补充到现有的电动车记忆中，对未来充电桩兼容性、停车位推荐等场景有价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "9cb92e7c-e061-4fd9-98cc-64c6c071cb3a",
    "content": "用户看电影比较看重剧情，不喜欢纯特效堆砌的电影",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对电影类型的偏好，这是一个持续性的娱乐偏好，未来在推荐电影或娱乐活动时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e1607722-5ceb-4f62-9473-be213ba74b29",
    "content": "用户喜欢看悬疑片",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对悬疑片的喜好（「我挺喜欢看悬疑片的」），这是一个持续性的娱乐偏好，可以补充到现有的电影偏好记忆中",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a49f9ebc-e8b2-4323-8df9-f70494c05dde",
    "content": "用户对文艺片也有兴趣，认为可以用来放松和缓解工作压力",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了对文艺片的兴趣及原因（「看点文艺片放松一下也挺好」），这是另一个持续性的娱乐偏好，与悬疑片偏好并存",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "5d55ed2f-6ad2-402b-aebf-ddd1dbb14ec5",
    "content": "用户在2024年6月17日反映最近工作压力比较大",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到「最近工作压力挺大的」，这是一个特定时间段的状态描述，可能影响近期的娱乐选择和需求，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-07-17T00:00:00",
    "vector": null
  },
  {
    "id": "c0654a6f-47db-4fdd-ac0d-8adcb24dc92b",
    "content": "用户偏好看完电影后能放松心情的影片类型，在工作压力大时倾向选择舒缓节奏的文艺片而非刺激的悬疑片",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户在面对《默杀》和《走走停停》的选择时，最终选择了文艺片来放松，这反映了一个持续性的观影偏好模式：在压力状态下倾向选择放松类型的影片",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "5f2c4245-730e-4bf3-b5b8-79ad070f2202",
    "content": "用户在2024年6月17日晚上8点15分左右计划观看电影《走走停停》，预计10点到10点半之间结束",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在特定时间点的具体观影计划，包括电影选择和预计时间，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-18T00:00:00",
    "vector": null
  },
  {
    "id": "a90ff64d-5bbe-4fc6-8c0a-a88086b50b0f",
    "content": "用户在2024年6月18日早上8点半左右前往张江高科技园区途中遇到交通拥堵，距离目的地还有5.2公里",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个发生在特定时间点的交通事件，记录用户的出行情况和遇到的问题，可能对未来路线规划和出行时间建议有参考价值",
      "time_normalized": false
    },
    "invalid_at": "2024-06-19T00:00:00",
    "vector": null
  },
  {
    "id": "eeb461be-e20e-4bd7-ba81-3d8d82587191",
    "content": "用户在路线规划时偏好绕行距离不要太远，希望在节省时间和增加里程之间取得平衡",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对绕行路线的偏好（「别太绕，我可不想多开太远」），这是一个持续性的导航偏好，未来在规划路线时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "9844c37a-0336-495e-8d2d-18053d5b9263",
    "content": "用户在堵车或心情烦躁时偏好听舒缓的音乐来放松",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了在特定情境下（堵车、心情烦躁）的音乐偏好，这是一个可复现的娱乐偏好模式，未来在类似场景下可以主动推荐舒缓音乐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d3abe626-da6a-45b9-801a-a873d8ebe05c",
    "content": "用户平时喜欢听流行音乐和轻电子音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了日常的音乐偏好（「我平时比较喜欢听流行音乐，还有一些轻电子的也不错」），这是一个持续性的娱乐偏好，可以补充到现有的音乐偏好记忆中，未来在推荐音乐时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b8a5cc2d-e5fb-428e-924b-f858c82ad56e",
    "content": "用户平时上班赶时间，非常讨厌堵车，希望导航时自动避开拥堵路段",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对堵车的强烈厌恶（「最烦堵车了」）和对导航避堵的需求，这是一个持续性的出行偏好，未来在规划路线时应该优先考虑避开拥堵",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  }
]
</memories>

---
