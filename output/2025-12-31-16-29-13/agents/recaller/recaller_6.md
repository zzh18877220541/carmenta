# Recaller Prompt #6

- **Agent**: recaller
- **ID**: 6
- **Time**: 2025-12-31 16:31:59
- **Session**: 1
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-17 07:28:45

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，早上好，帮我导航到公司",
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
    "text": "好的，请问您的公司地址是哪里呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您的公司地址是哪里呢？"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "余杭区文一西路969号阿里巴巴西溪园区",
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
    "text": "好的，正在为您查询阿里巴巴西溪园区的位置...已找到，余杭区文一西路969号，马上为您规划路线",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "余杭区文一西路969号阿里巴巴西溪园区"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "现在是早高峰，帮我查一下路上堵不堵，选一条最快的路线吧",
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
    "text": "好的，正在为您查询实时路况并规划最优路线...已查询完成，当前文一西路部分路段车流量较大，为您规划了避开拥堵的快速路线，预计28分钟到达，比常规路线节省约10分钟",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "destination": "余杭区文一西路969号阿里巴巴西溪园区",
        "route_preference": "fastest"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了，路线上有没有隧道？我不太喜欢走隧道，早高峰隧道里容易堵",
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
    "text": "好的，我注意到规划的路线中包含隧道路段。您是否需要避开隧道？我可以为您重新规划一条避开隧道的路线",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您是否需要避开隧道路段？我可以为您重新规划路线"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "嗯，是的，帮我避开隧道吧，重新规划一条路线",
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
    "text": "好的，正在为您重新规划避开隧道的路线...已规划完成，新路线全程走地面道路，预计32分钟到达，路况良好",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "destination": "余杭区文一西路969号阿里巴巴西溪园区",
        "route_preference": "fastest",
        "avoid_tunnel": true
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "好的，那就走这条路线吧。对了，帮我把空调打开，调到24度，顺便放点轻音乐",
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
好的，那就走这条路线吧。对了，帮我把空调打开，调到24度，顺便放点轻音乐

### 当前阶段描述
开启空调系统并调整至舒适温度，自动播放用户偏好音乐歌单

### 记忆库中的所有记忆
```json
[
  {
    "id": "9e201ebb-bb9d-4068-8c2e-5a156665d135",
    "content": "用户的公司地址是余杭区文一西路969号阿里巴巴西溪园区",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "公司地址是用户的稳定工作地点信息，属于长期有效的语义记忆，未来导航和日程安排场景中会频繁使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3a765afe-5e0f-4a68-9c9d-f74fc8c53785",
    "content": "用户不喜欢走隧道，认为早高峰隧道里容易堵",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的路线偏好，属于持续性的出行习惯，未来路线规划时需要考虑",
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
   - 结合 当前时间: 2024-06-17 07:28:45 判断是否需要提醒用户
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
