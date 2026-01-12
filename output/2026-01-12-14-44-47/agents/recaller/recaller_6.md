# Recaller Prompt #6

- **Agent**: recaller
- **ID**: 6
- **Time**: 2026-01-12 14:47:27
- **Session**: 1
- **Turn**: 6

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
2024-06-15 22:45:32
</current_time>

<conversation_history>
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，在吗？我现在要从公司开车回家，这么晚了路上会不会有什么需要注意的？",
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
    "text": "在的！这么晚了还在加班辛苦了。夜间驾驶确实需要注意一些事项，比如保持注意力集中、注意车速、留意路况等。\n\n为了给您更好的建议，我需要了解一下：您公司和家的具体位置是哪里呢？这样我可以帮您查看路线情况，包括路程距离、是否有24小时营业的加油站等信息。\n\n另外，如果路程比较远的话，建议您注意休息，感觉疲劳的话可以找安全的地方停车休息一下哦。",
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
    "text": "哦对，我现在在滨江区网商路699号阿里巴巴园区这边，要回西湖区文三路368号东方通信大厦公寓。路程应该不算太远吧？我这车是小鹏P7，电量还剩40%左右，不知道够不够。",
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
    "text": "已经为您规划好路线了！从阿里巴巴园区到文三路东方通信大厦公寓，距离大约15公里左右，正常情况下20-30分钟能到，路程不算远。\n\n关于电量，小鹏P7的NEDC续航大概在500-700公里之间，40%的电量跑15公里是完全没问题的。不过我也帮您查了一下，途经复兴大桥附近有一个特来电24小时超级充电站，如果您担心电量的话可以顺路补一下电。\n\n夜间驾驶的话，有几点需要注意：\n1. **注意车速**，夜间视线不如白天，建议适当降低车速\n2. **正确使用灯光**，会车时记得切换近光灯\n3. **保持注意力**，如果感觉疲劳一定要休息，别硬撑\n4. **注意行人和非机动车**，夜间有些行人穿着不显眼\n\n您现在感觉精神状态怎么样？如果有点困的话，建议先在公司休息一下再出发哦。",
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
    "text": "精神状态还行，就是车里有点闷，能不能帮我把空调打开？温度调到25度左右就好，风量别太大。",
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
    "text": "已经帮您打开空调并设置到25度了,风量调到了适中档位。车内很快就会凉爽舒适了。\n\n夜间驾驶保持车内温度舒适很重要,太闷确实容易犯困。如果途中觉得温度不合适,随时跟我说调整哦。准备好出发了吗?",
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
    "text": "好多了，谢谢。对了，这么晚开车回去有点无聊，能不能给我放点音乐？最好是那种不会让人犯困但也不会太吵的，我平时挺喜欢听流行音乐和轻电子的。",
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
    "text": "已经为您播放\"夜间驾驶\"歌单了，这个歌单里的歌曲节奏适中，既能保持清醒又不会太吵。\n\n既然您喜欢流行音乐和轻电子，我想多了解一下您的偏好，以后可以给您推荐更合适的音乐：\n- 流行音乐方面，您有特别喜欢的歌手吗？比如华语的还是欧美的？\n- 轻电子音乐这块，您是喜欢那种偏氛围感的，还是节奏感强一点的？\n\n这样以后不同心情、不同场景，我都能给您放最合适的音乐啦！",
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
    "text": "华语流行我比较喜欢周杰伦、林俊杰这些，欧美的话像The Weeknd、Dua Lipa也不错。轻电子音乐我更喜欢那种节奏感强一点的，但又不要太躁，就是能让人保持清醒又不会烦躁的那种。你能不能根据我现在这种深夜开车的状态，给我整理一个专属歌单？",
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
    "text": "好的！根据您的喜好，我给您推荐一个\"深夜驾驶\"专属歌单：\n\n**华语流行**：周杰伦的《夜曲》《一路向北》，林俊杰的《江南》《她说》，这些歌节奏适中又好听\n\n**欧美流行**：The Weeknd的《Blinding Lights》《Starboy》，Dua Lipa的《Levitating》《Don't Start Now》，节奏感很棒\n\n**轻电子**：可以加一些像ODESZA、Kygo这类的，有律动但不会太躁\n\n我已经记住您的偏好了，以后深夜驾驶的时候，我就知道给您放什么风格的音乐啦！现在想先听哪位歌手的歌呢？我可以直接给您播放。\n\n另外，如果路上觉得困了，一定要告诉我，咱们可以换点更提神的音乐，或者找个安全的地方休息一下。安全第一哦！",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "推荐得不错！那就先来点The Weeknd的Blinding Lights吧，这首歌节奏感挺强的，应该能让我保持清醒。对了，你刚才说的ODESZA和Kygo我之前好像听过几首，挺对我胃口的，待会儿可以多放几首他们的歌。",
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
推荐得不错！那就先来点The Weeknd的Blinding Lights吧，这首歌节奏感挺强的，应该能让我保持清醒。对了，你刚才说的ODESZA和Kygo我之前好像听过几首，挺对我胃口的，待会儿可以多放几首他们的歌。
</user_text>

<current_stage>
根据用户偏好推荐适合夜间驾驶的歌单或歌手
</current_stage>

<memories>
[
  {
    "id": "fe5da46f-5447-4760-8ad4-22e822a87863",
    "content": "用户在2024年6月15日晚上22:45从公司开车回家",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点发生的单一事件，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-15T00:00:00",
    "vector": null
  },
  {
    "id": "987cc5df-6eb1-41f5-8b2e-b046e03831fb",
    "content": "用户有时会加班到很晚",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "从对话中可以推断用户有加班的工作习惯，这是一个持续性的工作特征",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c4480a30-e6a0-46b6-96bb-36f70c03f390",
    "content": "用户的公司位于杭州市滨江区网商路699号阿里巴巴园区",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户工作地点的稳定信息，属于长期有效的地理位置知识",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "74cacf18-36a5-42ad-bdc8-e2e71c491bf7",
    "content": "用户的家位于杭州市西湖区文三路368号东方通信大厦公寓",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户居住地址的稳定信息，属于长期有效的地理位置知识",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "dd2d4ae3-c218-4922-9cc1-db3d3c4b576f",
    "content": "用户拥有一辆小鹏P7电动汽车",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的车辆信息，属于稳定的个人资产信息，在未来的出行建议中可能会用到",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1fb03817-9dee-4be9-8074-facd15e8b5e6",
    "content": "用户偏好的车内空调温度是25度左右，风量适中",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对车内环境的持续性偏好设置，属于可复现的个人习惯，未来在类似场景下可以主动按此偏好设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "7760ed85-41d3-4aca-86ad-06c6f2f4fb55",
    "content": "用户喜欢听流行音乐和轻电子音乐。华语流行喜欢周杰伦、林俊杰；欧美流行喜欢The Weeknd、Dua Lipa；轻电子音乐偏好节奏感强但不躁的风格，如ODESZA、Kygo",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户提供了更详细的音乐偏好信息，包括具体喜欢的歌手和风格，需要更新现有的音乐偏好记忆以便未来提供更精准的推荐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b4dc62b6-7727-49da-a453-603bb7f559e9",
    "content": "用户在夜间驾驶时偏好节奏适中、不会让人犯困但也不会太吵的音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在特定场景（夜间驾驶）下的音乐偏好，属于可复现的情境化习惯，未来在类似场景下可以主动推荐合适的音乐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  }
]
</memories>

---
