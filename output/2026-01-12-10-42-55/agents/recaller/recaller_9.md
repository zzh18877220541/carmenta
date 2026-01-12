# Recaller Prompt #9

- **Agent**: recaller
- **ID**: 9
- **Time**: 2026-01-12 10:48:56
- **Session**: 2
- **Turn**: 4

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
2024-06-16 21:15:28
</current_time>

<conversation_history>
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，在吗？我现在有点着急，头疼得厉害，家里的止痛药也吃完了，你能帮我找一下附近还在营业的药店吗？最好是24小时的那种。",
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
    "text": "我在呢！别着急，我马上帮你找附近24小时营业的药店。\n\n不过我需要先确认一下，你现在在哪个位置呢？或者你想找离家近的还是离你现在所在位置近的药店？这样我才能帮你找到最近的。",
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
    "text": "我现在在家呢，就在武侯区科华中路这边。帮我找离家最近的吧，谢谢你！",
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
    "text": "好了，导航已经启动！泉源堂大药房科华中路店就在科华中路139号，我已经帮你规划了最快路线。头疼的话开车要注意安全，慢点开，一会儿就到了！",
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
    "text": "好的，谢谢你！对了，车里有点冷，能帮我把空调温度调高一点吗？我现在头疼，有点怕冷。",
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
    "text": "好了，已经帮你把温度从23度调到26度了，一会儿就会暖和起来。你头疼又怕冷的话要多注意保暖，到了药店可以问问药师，看看除了止痛药还需不需要配点别的药。安全第一，慢慢开！",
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
    "text": "嗯嗯，好多了，谢谢。对了，现在过去大概要多久能到啊？这个药店是确定24小时营业的吧？我可不想白跑一趟。",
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
嗯嗯，好多了，谢谢。对了，现在过去大概要多久能到啊？这个药店是确定24小时营业的吧？我可不想白跑一趟。
</user_text>

<current_stage>
确认预计到达时间并提醒药房营业状态
</current_stage>

<memories>
[
  {
    "id": "b120cea3-5b55-4641-b785-a0163f2ea6e9",
    "content": "用户的公司位于成都市锦江区西部国际金融中心",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户工作地点的重要信息，属于长期稳定的地理位置信息，未来可能在推荐地点、规划路线等场景中使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "91a30851-6cec-445c-a885-1cbe3118361a",
    "content": "用户在2024年6月16日晚上头疼得厉害，家里的止痛药已经吃完",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个发生在具体时间点的健康状况事件，记录下来可以帮助追踪用户的健康状况，如果后续用户提到类似症状可以提供更好的建议",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  },
  {
    "id": "4dbcd372-afd0-4253-8615-0575ecbc967a",
    "content": "用户住在成都市武侯区科华中路附近",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的居住地址信息，属于长期稳定的地理位置信息，未来在推荐地点、规划路线、提供本地服务等场景中都会用到",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c059d370-67fd-4347-90c9-121fbe06f4fb",
    "content": "用户在2024年6月16日晚上头疼时感到怕冷，需要调高车内空调温度到26度",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在头疼时的具体身体感受和需求，与已有的头疼记忆相关联，补充了当时的症状细节（怕冷），这些信息可能对后续健康状况追踪有价值",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  }
]
</memories>

---
