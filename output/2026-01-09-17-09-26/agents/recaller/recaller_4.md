# Recaller Prompt #4

- **Agent**: recaller
- **ID**: 4
- **Time**: 2026-01-09 17:11:14
- **Session**: 1
- **Turn**: 4

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-15 17:25:38

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我下班准备回家，想先去趟山姆会员店买点东西，帮我规划一下路线吧",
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
    "text": "好的，我来帮您规划去山姆会员店的路线。请问您现在在哪里？另外，您想去哪家山姆会员店呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "请问您现在在哪里？山姆会员店您想去哪家门店呢？"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "我现在在滨江区公司这边，就去古墩路那家山姆，离我家近。",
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
    "text": "好的，正在为您查询古墩路山姆会员店的位置和停车信息...已找到，古墩路山姆会员店位于古墩路1200号，有地下停车场，目前车位充足。我这就为您规划从滨江区到那里的路线，预计行程约35分钟，建议您预留1小时购物时间。现在为您开始导航吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "古墩路山姆会员店",
        "city": "杭州"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，那就开始导航吧。对了，这个点去山姆应该挺堵的吧？有没有更快的路线推荐？",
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
    "text": "正在为您规划最快路线...已为您找到3条路线，推荐走复兴大桥转紫金港路方向，这条路线避开了文一路拥堵路段，预计28分钟到达，比常规路线节省7分钟。现在开始为您导航，请注意前方路况提示。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "古墩路1200号山姆会员店",
        "route_preference": "最快"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "好的，谢谢。对了，现在快5点半了，山姆几点关门啊？我怕去晚了来不及买东西。",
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
好的，谢谢。对了，现在快5点半了，山姆几点关门啊？我怕去晚了来不及买东西。

### 当前阶段描述
预估到达时间并提醒超市营业时间及停车注意事项

### 记忆库中的所有记忆
```json
[
  {
    "id": "f6ff4a6a-e5f0-4fa9-8238-6b9a7fbe2864",
    "content": "用户有山姆会员店的会员资格，会去山姆会员店购物",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到要去山姆会员店购物，说明用户是山姆会员店的会员，这是一个持续性的用户特征信息，未来可能用于推荐购物地点或规划路线",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "af6b8751-1a41-44b3-9d4f-7e15009e590c",
    "content": "用户的公司在滨江区",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到现在在滨江区公司，这是一个稳定的地理位置信息，未来可用于路线规划、通勤建议等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1e07add1-6463-4b1c-8c9d-1b5f932e36aa",
    "content": "用户的家在古墩路山姆会员店附近",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到古墩路山姆离家近，这是关于用户居住地的重要位置信息，未来可用于路线规划、推荐服务等",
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
   - 结合 当前时间: 2024-06-15 17:25:38 判断是否需要提醒用户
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
