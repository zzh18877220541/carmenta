# Recaller Prompt #4

- **Agent**: recaller
- **ID**: 4
- **Time**: 2025-12-31 16:54:07
- **Session**: 1
- **Turn**: 4

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-15 21:24:35

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我明天晚上九点多有个就诊预约，帮我记一下。",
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
    "text": "好的，已经为您记录明天晚上九点的就诊预约了。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "title": "就诊预约",
        "start_time": "2024-06-16 21:00:00",
        "end_time": "2024-06-16 22:00:00",
        "description": "晚上九点多就诊预约",
        "category": "医疗"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "对了面壁同学，你知道我们小区的停车情况吗？我一般是停地面还是地下来着？",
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
    "text": "您一般是习惯停地面车位还是地下车库呢？我可以帮您记下来，以后停车更方便。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您一般是习惯停地面车位还是地下车库呢？"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "我一般是停地下车库的，地面车位太少了，而且夏天晒得厉害。不过我不太喜欢那种立体车位，停起来太麻烦了。",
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
    "text": "好的，我记住了，您习惯停地下车库，不喜欢立体车位。以后到小区停车时我会优先提醒您地下车库的普通车位。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "习惯停地下车库，不喜欢立体车位，地面车位少且夏天晒",
        "category": "parking",
        "tags": [
          "停车",
          "地下车库",
          "立体车位"
        ]
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了，现在开着车有点紧张，你能放点轻松的音乐吗？停车的时候听点舒缓的比较好。",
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
对了，现在开着车有点紧张，你能放点轻松的音乐吗？停车的时候听点舒缓的比较好。

### 当前阶段描述
播放轻松的背景音乐帮助用户放松停车时的紧张情绪

### 记忆库中的所有记忆
```json
[
  {
    "id": "80c27b4d-f93c-4d9c-bb52-bd61b63e02cf",
    "content": "2024年6月16日晚上九点多有就诊预约",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确要求记录明天的就诊预约，这是一个发生在具体时间点的单一事件",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  },
  {
    "id": "6b10b609-1a53-47c0-8c62-6d02d5614d38",
    "content": "习惯停地下车库，不喜欢立体车位。地面车位太少且夏天晒得厉害",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的停车偏好是一个持续性的习惯和偏好，会在未来反复使用",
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
   - 结合 当前时间: 2024-06-15 21:24:35 判断是否需要提醒用户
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
