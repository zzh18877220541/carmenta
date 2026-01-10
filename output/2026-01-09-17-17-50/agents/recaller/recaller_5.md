# Recaller Prompt #5

- **Agent**: recaller
- **ID**: 5
- **Time**: 2026-01-09 17:20:18
- **Session**: 1
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-15 07:42:35

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，帮我导航去公司，阿里巴巴园区。对了顺便说一下，明天6月16号早上我要搬家，从现在住的文三西路588号绿城西溪诚园搬到滨江区江南大道3688号，到时候会有搬家公司的人过来，你明天早上7点半提醒我一下。",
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
    "text": "好的，正在为您规划去阿里巴巴园区的路线。另外，我已经记下明天早上7点半提醒您搬家的事情了。不过阿里巴巴在杭州有多个园区，您要去的是哪个园区呢？比如西溪园区还是滨江园区？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "阿里巴巴园区的具体地址",
        "reason": "需要确认具体的园区位置才能准确导航"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "我去的是滨江网商路699号那个园区。对了，主要搬的东西是两张床、一套沙发、还有一些大件家具和纸箱，你到时候提醒我的时候也把这些写上，免得我忘了跟搬家公司确认。",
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
    "text": "好的，已经为您设置了明天早上7点半的搬家提醒，包括搬运物品清单：两张床、一套沙发、大件家具和纸箱，到时候方便您跟搬家公司确认。现在正在为您导航去滨江网商路699号阿里巴巴园区...路线已规划完成，全程约25分钟，建议走秋涛路转江南大道，目前路况良好。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "time": "2024-06-16 07:30:00",
        "title": "搬家提醒",
        "description": "从文三西路588号绿城西溪诚园搬到滨江区江南大道3688号，搬家公司会到。需要搬运：两张床、一套沙发、大件家具和纸箱。"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "对了，今天上午9点半我要开技术评审会，下午还有个产品迭代的讨论。这周项目进度比较紧，你能不能提前半小时提醒我一下会议，免得路上堵车迟到了。",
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
    "text": "好的，已经为您设置了今天上午9点的提醒，会提前半小时通知您参加9点半的技术评审会。下午的产品迭代讨论大概几点开始呢？我也帮您设置个提醒。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "time": "2024-06-15 09:00:00",
        "title": "技术评审会",
        "description": "上午9点半技术评审会议，提前半小时提醒"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "这高架又堵上了，每天早上都这样，看来得想办法避开这条路了。以后能不能帮我规划路线的时候尽量避开高架？",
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
    "text": "好的，我已经记住了您的偏好。以后为您规划路线时会尽量避开高架路段，优先选择地面道路。正在为您重新规划去阿里巴巴滨江园区的路线...已规划完成，改走地面道路江南大道，预计28分钟到达，虽然稍微多3分钟，但路况更稳定，不容易堵车。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_memory",
      "description": null,
      "arguments": {
        "memory_type": "导航偏好",
        "content": "用户早高峰通勤时希望避开高架路段，因为高架经常拥堵"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "车里有点闷，帮我把空调调舒服点，再放点轻松的音乐吧，堵车有点烦。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  }
]
```

### 用户刚才说的话（最新一条）
车里有点闷，帮我把空调调舒服点，再放点轻松的音乐吧，堵车有点烦。

### 当前阶段描述
一键优化车内环境：自动调节空调温度和播放舒缓音乐

### 记忆库中的所有记忆
```json
[
  {
    "id": "898d683a-3422-4dc5-85c8-16b165656ace",
    "content": "用户的公司是阿里巴巴滨江园区（滨江网商路699号）",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户明确了公司的具体地址是滨江网商路699号，需要更新之前模糊的公司地点信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d6b5c790-e8d3-4a23-afa6-83b7495cccbf",
    "content": "用户当前（2024年6月15日之前）居住在文三西路588号绿城西溪诚园",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到现在住的地址，这是一个相对稳定的居住信息，属于语义记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
    "vector": null
  },
  {
    "id": "00721899-af60-48a7-8f46-63dc15f7cf47",
    "content": "用户将于2024年6月16日早上7点半搬家，从文三西路588号绿城西溪诚园搬到滨江区江南大道3688号，搬家公司会过来。需要搬运的物品包括：两张床、一套沙发、大件家具和纸箱",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户补充了搬家需要搬运的具体物品清单，这是对同一搬家事件的补充信息，需要更新",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
    "vector": null
  },
  {
    "id": "5427a33a-e7ca-4538-b0c3-9f6a7b7ec7ef",
    "content": "用户从2024年6月16日起居住在滨江区江南大道3688号",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到搬家后的新地址，这是一个相对稳定的居住信息，属于语义记忆",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4d37e7b6-0328-4d9f-a2ae-b71897932dd1",
    "content": "用户在2024年6月15日上午9点半有技术评审会",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到今天上午9点半有技术评审会，这是一个具体时间点的单一事件",
      "time_normalized": false
    },
    "invalid_at": "2024-06-15T00:00:00",
    "vector": null
  },
  {
    "id": "c672218f-6b79-4069-8e9e-f25f189381b0",
    "content": "用户在2024年6月15日下午有产品迭代讨论会议",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到今天下午有产品迭代讨论，虽然具体时间未明确，但这是一个具体日期的事件",
      "time_normalized": false
    },
    "invalid_at": "2024-06-15T00:00:00",
    "vector": null
  },
  {
    "id": "ffd9cc3a-89fe-4f5a-88bd-dbc44a1f81b0",
    "content": "用户希望会议提前半小时提醒，以避免路上堵车迟到",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了对会议提醒时间的偏好（提前半小时），这是一个可能在未来重复使用的偏好设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d5fa52dd-85f2-4983-b833-65a387af1380",
    "content": "用户早高峰通勤时希望避开高架路段，因为高架经常拥堵",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了导航路线规划的偏好，希望以后规划路线时避开高架，这是一个持续性的偏好设置，会在未来多次使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  }
]
```

## 你的任务

从记忆库中筛选出**与当前对话相关且可用**的记忆，帮助助手更好地回答用户。

### 筛选原则

1. **相关性优先**：只选择与用户当前请求直接相关且可用的记忆
   - 用户问"我家在哪" → 选择包含"家"、"住址"相关的记忆
   - 用户问"帮我导航去公司" → 选择包含"公司"、"工作地点"相关的记忆
   - 用户问"播放我喜欢的歌" → 选择包含"音乐偏好"相关的记忆

2. **时间敏感记忆**：检查记忆中是否有即将到期或需要提醒的内容
   - 如果记忆中包含YYYY-MM-DD HH-MM格式的具体的时间
   - 结合 当前时间: 2024-06-15 07:42:35 判断是否需要提醒用户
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

接下来是你的输出：


---
