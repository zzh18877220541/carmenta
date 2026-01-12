# Recaller Prompt #11

- **Agent**: recaller
- **ID**: 11
- **Time**: 2026-01-12 14:51:55
- **Session**: 2
- **Turn**: 5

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
2024-06-16 15:42:17
</current_time>

<conversation_history>
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我现在好像到了一个没来过的地方，能帮我介绍一下周边有什么吗？",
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
    "text": "您好！我很乐意帮您介绍周边环境。不过我需要先确认一下您的位置信息，这样才能为您搜索附近的地标建筑和商圈。\n\n您可以告诉我您现在大概在哪个城市或区域吗？或者您看到附近有什么标志性的建筑或路牌吗？",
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
    "text": "我看到路牌显示这里是钱江新城，江干区那一带，之前工作都在滨江，这边确实很少过来。",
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
    "text": "好的！钱江新城这边可是杭州的CBD核心区域，周边有不少标志性建筑和商圈：\n\n**地标建筑：**\n- **杭州国际会议中心**（俗称\"大金球\"）：就在解放东路2号，钱塘江边上，是杭州的地标之一，特别是晚上亮灯很漂亮\n\n**购物商圈：**\n- **万象城**：在富春路701号，这是钱江新城最大的购物中心之一，吃喝玩乐一应俱全\n\n这一带还有市民中心、来福士广场、城市阳台等地方，整体是杭州的金融商务中心，高楼林立，比滨江那边的科技园区氛围更偏商务一些。您是想去哪里逛逛，还是需要导航到具体地点呢?",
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
    "text": "谢谢介绍！对了，这会儿周末下午开车还挺舒服的，能不能给我放点音乐？",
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
    "text": "已经为您播放Kygo的音乐啦！他的轻电子风格特别适合周末开车，节奏轻快又不会太躁，配上钱江新城这边的江景应该很惬意。如果想换其他风格随时告诉我哦~",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "这个挺好听的，最近我开车总听流行或者电子的，你有没有适合这种探索新地方时候听的歌单推荐？感觉需要点新鲜感。",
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
    "text": "好主意！探索新地方确实需要点新鲜感。根据您喜欢流行和电子的风格，我给您推荐几个适合的歌单方向：\n\n**探索主题歌单：**\n- **「公路旅行」歌单**：混合了欧美indie pop和轻电子，像Imagine Dragons、OneRepublic这种，有探险感又不会太heavy\n- **「City Pop」风格**：日系都市流行，轻松复古又时髦，特别适合在城市里穿梭的感觉\n\n**或者按心情选：**\n- **轻松探索**：可以试试Chill Pop歌单，像Lauv、LANY这些，旋律清新\n- **活力探索**：试试Nu Disco或Future Bass，比如Daft Punk、Madeon，节奏感强但很有质感\n\n您想试试哪种风格？我可以直接给您播放相应的歌单~",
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
    "text": "City Pop听起来不错，我之前好像还没怎么听过日系的，给我放个这种风格的歌单试试？",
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
City Pop听起来不错，我之前好像还没怎么听过日系的，给我放个这种风格的歌单试试？
</user_text>

<current_stage>
讨论音乐偏好并推荐适合探索陌生区域时听的歌单
</current_stage>

<memories>
[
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
    "content": "用户的工作地点位于杭州市滨江区网商路699号阿里巴巴园区，平时工作主要在滨江区域，较少去钱江新城江干区一带",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户提到\"之前工作都在滨江，这边确实很少过来\"，补充了用户的工作活动范围信息，这是对现有工作地点记忆的有价值补充",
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
    "content": "用户喜欢听流行音乐和轻电子音乐。华语流行喜欢周杰伦、林俊杰；欧美流行喜欢The Weeknd、Dua Lipa；轻电子音乐偏好节奏感强但不躁的风格，如ODESZA、Kygo。周末下午开车时特别喜欢Kygo的轻电子风格，认为节奏轻快又不会太躁，适合惬意驾驶。开车时总听流行或电子音乐，在探索新地方时希望有新鲜感的音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户提到\"最近我开车总听流行或者电子的\"，这进一步确认了用户在驾驶场景下的音乐偏好习惯，并且表达了在探索新地方时需要新鲜感的需求，这是对现有音乐偏好记忆的补充和细化",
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
