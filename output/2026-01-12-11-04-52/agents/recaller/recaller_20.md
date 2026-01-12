# Recaller Prompt #20

- **Agent**: recaller
- **ID**: 20
- **Time**: 2026-01-12 11:24:35
- **Session**: 3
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
2024-06-17 20:15:28
</current_time>

<conversation_history>
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，帮我查一下附近有什么电影院，顺便看看哪里有停车场",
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
    "text": "找到了！附近有个万达影城CBD店，就在建国路93号万达广场B座3层。而且楼下就有万达广场地下停车场，非常方便，下车走几步就到电影院了。\n\n您是打算现在过去看电影吗？需要我帮您导航到那边吗？",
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
    "text": "对，导航过去吧，看看现在过去大概多久能到",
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
    "text": "已经帮您规划好了！根据当前路况，大概需要15分钟左右就能到达万达影城。导航已经启动，我会为您实时播报路况的。\n\n记得到了之后直接去万达广场地下停车场就行，停好车上楼就是电影院了，很方便！",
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
    "text": "对了，你知道那个停车场是地下的还是地面的？我个人比较喜欢地下停车场，夏天不晒也凉快",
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
    "text": "您运气不错！万达广场这个就是地下停车场，正好符合您的喜好。地下停车场确实舒服，夏天不用担心车被晒得烫手，而且停车环境也更好。\n\n不过我想确认一下，您对停车位还有其他要求吗？比如希望离电梯近一点，或者对车位大小有什么特别需求？这样我以后帮您找停车场的时候就能更精准了。",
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
    "text": "离电梯近点肯定更好啊，不然拎着爆米花和可乐走太远也挺累的。车位大小倒是无所谓，我这Model Y也不算特别大，一般的车位都够用",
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
    "text": "好嘞，记住了！您偏好地下停车场，而且希望离电梯近一点方便拿东西。这个万达广场地下停车场规模挺大的，到了之后您可以找找电梯口附近的车位，应该不难找。\n\n对了，现在是晚上8点多，正好是看电影的黄金时段，停车场可能会有点满。如果电梯口附近的位置被占了，也别着急，整个地下停车场都挺方便的。\n\n您有想好要看什么电影了吗？还是到了再看看有什么场次？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "还没定呢，最近好像有几部新片上映，你知道有什么口碑比较好的吗？我看电影比较看重剧情，不太喜欢那种纯特效堆砌的",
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
    "text": "最近确实有几部不错的！如果您喜欢剧情片，我推荐您关注一下：\n\n《默杀》口碑挺好的，是部悬疑犯罪片，剧情紧凑，反转也多，很烧脑。还有《走走停停》，这是部文艺片，讲都市人回乡找寻自我的故事，剧情细腻，挺有共鸣的。\n\n另外《抓娃娃》也挺火的，沈腾主演的喜剧，但不是那种纯搞笑，有一定的社会思考在里面，剧情还算有深度。\n\n您比较倾向哪种类型？悬疑烧脑的、文艺治愈的，还是轻松一点的喜剧？我可以帮您参考一下具体场次和时长。",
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
    "text": "《默杀》听起来不错，我挺喜欢看悬疑片的。不过你说的这个《走走停停》我也有点兴趣，最近工作压力挺大的，看点文艺片放松一下也挺好。你觉得哪个更值得看？",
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
    "text": "这个要看您现在的心情和状态了！\n\n如果您想放松一下，缓解工作压力，我更推荐《走走停停》。这片子节奏舒缓，看完心里会暖暖的，适合下班后放空自己。而且片长也不算长，看完不会太累。\n\n但如果您想要刺激一点，让大脑活跃起来，那《默杀》更合适。悬疑片那种层层推进的紧张感，能让您完全沉浸进去，暂时忘掉工作的烦恼。不过看完可能会想讨论剧情，精神会比较亢奋。\n\n您现在是想彻底放松，还是想换个方式转移注意力？我觉得这是关键。对了，咱们还有10分钟左右就到了,到了可以看看具体场次时间再决定!",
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
    "text": "说得有道理，那我还是看《走走停停》吧，确实想放松一下。对了，这片子大概多长时间？我看完估计几点能出来？",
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
说得有道理，那我还是看《走走停停》吧，确实想放松一下。对了，这片子大概多长时间？我看完估计几点能出来？
</user_text>

<current_stage>
前往停车场途中讨论电影：交流近期上映新片口碑和观影选择建议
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
    "id": "b930857d-514e-4daa-98bf-d4f4e3e54fa1",
    "content": "用户在2024年6月16日计划将电动车充电至90%，并打算在2024年6月17日2024年6月10日（周一）到公司后使用公司充电桩补充电量",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对本次充电和明天充电的具体计划，是发生在特定时间点的事件安排",
      "time_normalized": true
    },
    "invalid_at": "2024-06-17T00:00:00",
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
  }
]
</memories>

---
