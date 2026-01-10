# Recaller Prompt #30

- **Agent**: recaller
- **ID**: 30
- **Time**: 2026-01-04 16:05:28
- **Session**: 4
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-18 08:17:36

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，不好了，电量快没了，你帮我赶紧找个最近的快充桩吧！",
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
    "text": "收到！正在为您搜索附近的快充桩...已找到，距离您最近的是天府大道中段的国家电网快充站，距离约2.3公里，有6个空闲充电桩，现在就为您导航过去吧？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "快充桩",
        "city": "成都"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "好的，那就麻烦你现在导航过去吧，我这边还能开多远啊？别半路趴窝了。",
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
    "text": "根据您当前的位置，到天府大道中段国家电网快充站约2.3公里。不过为了确保您能安全到达，我需要确认一下您现在还剩多少电量或续航里程？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您的车辆当前还剩多少电量或续航里程？"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "我看了一下，剩余续航显示还有8公里，应该能到吧？你帮我规划一下最省电的路线，别走拥堵路段。",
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
    "text": "好的，正在为您规划最省电的路线...已规划完成！推荐您走天府大道直行方案，全程2.3公里，路况良好无拥堵，预计5分钟到达，预计耗电约0.5公里续航，您剩余8公里续航完全够用，放心开过去吧！",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "start_lat": 30.572269,
        "start_lng": 104.066541,
        "end_lat": 30.558912,
        "end_lng": 104.072371,
        "route_type": "省电优先"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "对了，面壁同学，我平时充电都习惯充到80%就停了，听说这样对电池好。但是这次电量太低了，我是不是应该充到90%或者100%？你能给我讲讲电池保养方面的注意事项吗？",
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
    "text": "您平时充到80%的习惯非常好！这确实是保护电池最佳的做法。对于锂电池来说，长期保持在20%-80%之间是最健康的状态，可以有效延长电池寿命。\n\n这次电量太低了，我建议您充到90%就可以了，不需要充满100%。因为：\n1. 经常充到100%会加速电池老化\n2. 90%的电量足够您日常使用了\n3. 只有长途出行时才建议充满\n\n另外提醒您几点电池保养注意事项：\n- 尽量避免电量低于10%，像今天这样的情况对电池损耗比较大\n- 快充虽然方便，但日常还是建议多用慢充\n- 夏天高温时，充完电最好别马上开，让电池降降温\n\n您看这次充到90%可以吗？",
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
    "text": "好的，那就充到90%，谢谢你的建议！对了，既然还有几分钟才到，你能不能给我放点音乐？来点轻松的，别太吵，我现在有点紧张。",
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
好的，那就充到90%，谢谢你的建议！对了，既然还有几分钟才到，你能不能给我放点音乐？来点轻松的，别太吵，我现在有点紧张。

### 当前阶段描述
导航前往充电站途中播放适合驾驶场景的音乐歌单

### 记忆库中的所有记忆
```json
[
  {
    "id": "92c22964-83e6-4458-90a3-41578214cd45",
    "content": "用户停车时喜欢找靠近电梯或出口近的位置，方便拿东西；不喜欢特别昏暗的车库",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了持续性的停车偏好，这是一个稳定的习惯特征，在未来停车场导航和推荐时可以使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3bdb5fbd-b945-46c2-b889-eb5a05969db6",
    "content": "用户喜欢听流行音乐和轻摇滚，特别是适合开车兜风的轻松节奏歌曲（不要太激烈），并已收藏兜风歌单以便日后直接使用",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户请求收藏歌单以便日后开车兜风时使用，这是对现有音乐偏好记忆的补充信息，增加了使用场景和行为习惯",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "24a8d258-4d8a-4e68-bd72-b25decd43a7b",
    "content": "用户的车是特斯拉Model Y四驱车型",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提到自己的车型信息，这是稳定的事实性知识，未来在提供驾驶建议、维护提醒等场景中会频繁使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "071425d6-59de-41b9-a978-f8fb675ba562",
    "content": "用户在成都高新区活动，喜欢吃麻辣火锅，越辣越过瘾",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了地理位置和饮食偏好，这是稳定的个人特征，未来推荐餐厅或活动时可以使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c92e7478-75c4-4b61-be81-02945bbbbb17",
    "content": "用户习惯将电动车充电到80%就停止，认为这样对电池好",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了一个持续性的充电习惯和电池保养理念，这是稳定的使用偏好，未来在充电建议、电池管理等场景中可以参考使用",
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
   - 结合 当前时间: 2024-06-18 08:17:36 判断是否需要提醒用户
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
