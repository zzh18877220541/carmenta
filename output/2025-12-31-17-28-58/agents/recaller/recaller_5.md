# Recaller Prompt #5

- **Agent**: recaller
- **ID**: 5
- **Time**: 2025-12-31 17:37:45
- **Session**: 1
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-15 08:27:34

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，电量只剩5%了，帮我赶紧找找附近的快充桩吧！",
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
    "text": "好的，马上帮您找快充桩！请问您现在在哪个位置呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您当前的位置在哪里呢？这样我才能为您搜索附近的快充桩"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "我现在在科华北路，靠近蓝色加勒比广场这边",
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
    "text": "正在为您搜索科华北路附近的快充桩...已找到，最近的快充站在天府软件园充电站，距离您约1.2公里，有8个空闲直流快充桩，马上为您导航过去！",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "科华北路 蓝色加勒比广场 充电站",
        "city": "成都"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，谢谢！对了，我一般充电充到多少比较合适啊？充到80%还是充满？",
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
    "text": "根据电池保养的角度，建议您日常充电充到80%就可以了，这样能延长电池寿命。只有长途出行需要续航时再充满。我可以帮您设置默认充电上限为80%，到了会自动提醒您，您看可以吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "用户询问充电习惯，想了解日常充电充到80%还是充满比较合适",
        "category": "charging",
        "tags": [
          "充电",
          "电池保养",
          "充电上限"
        ]
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "好的，那就设置成80%吧，这样我平时用也够了，也不用担心伤电池",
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
    "text": "好的，已经为您设置充电上限为80%！以后充电到80%时会提醒您，这样既能满足日常使用，又能更好地保护电池寿命。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "用户设置日常充电上限为80%，这样既够用又能保护电池",
        "category": "charging",
        "tags": [
          "充电上限",
          "80%",
          "电池保护",
          "日常充电"
        ]
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "面壁同学，能放点轻松的音乐吗？这样赶着去充电有点紧张",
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
面壁同学，能放点轻松的音乐吗？这样赶着去充电有点紧张

### 当前阶段描述
行驶途中播放适合紧急场景的音乐，并讨论当前播放歌单的节奏特点

### 记忆库中的所有记忆
```json
[
  {
    "id": "b0fb801c-5627-4e7f-819c-1ff79bac82fb",
    "content": "用户设置日常充电上限为80%，这样既能满足日常使用又能保护电池寿命",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户确认了充电偏好设置，从询问建议转变为明确的充电习惯偏好，需要更新记忆内容以反映用户的实际设置",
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
   - 结合 当前时间: 2024-06-15 08:27:34 判断是否需要提醒用户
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
