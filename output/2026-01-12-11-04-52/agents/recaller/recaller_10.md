# Recaller Prompt #10

- **Agent**: recaller
- **ID**: 10
- **Time**: 2026-01-12 11:11:52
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
2024-06-16 18:23:17
</current_time>

<conversation_history>
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我车电量快没了，赶紧帮我找找附近哪里有能用的快充桩",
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
    "text": "找到了！最近的是特来电超级充电站，在深圳湾科技生态园9栋负二层，支持直流快充。我看您目前电量还有78%，要现在给您导航过去吗?",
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
    "text": "等等，你说的位置不对啊，我现在在杭州，你给我找的是深圳的充电站？重新找一下，我这电量掉得挺快的，找个离我最近的快充桩",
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
    "text": "抱歉抱歉，我搞错了！您现在在杭州，我需要知道您具体在杭州哪个位置，这样才能帮您找最近的快充桩。您能告诉我您现在的具体位置吗？比如附近有什么标志性建筑或者街道？",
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
    "text": "我现在在滨江区网商路这边，刚从公司出来，你看看附近哪个充电站比较快，充电功率高一点的",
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
    "text": "太好了!找到了特来电超级快充站,就在网商路599号网易大厦二期地下停车场,离您非常近!这个是直流快充桩,充电功率高,充得快。我现在就给您导航过去吧?",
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
    "text": "行，导航吧。说实话这电动车平时开着挺爽的，就是偶尔碰到这种电量焦虑的时候有点烦。你说这充电站现在能用吧？我可不想白跑一趟",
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
行，导航吧。说实话这电动车平时开着挺爽的，就是偶尔碰到这种电量焦虑的时候有点烦。你说这充电站现在能用吧？我可不想白跑一趟
</user_text>

<current_stage>
讨论电动汽车相关话题：分享当前紧急补能体验和日常用车心得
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
  }
]
</memories>

---
