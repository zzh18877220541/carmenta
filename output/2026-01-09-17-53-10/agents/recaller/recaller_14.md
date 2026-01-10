# Recaller Prompt #14

- **Agent**: recaller
- **ID**: 14
- **Time**: 2026-01-09 18:01:27
- **Session**: 4
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-18 20:23:17

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学。",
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
    "text": "您好！我看到您明天晚上9点在四川路虎4S店有个试驾预约，试驾的是揽胜极光，地址是成都市武侯区二环路南四段88号。需要我帮您规划一下路线吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "好的，帮我规划一下吧。明天晚上9点预约，我大概提前多久出发比较合适？",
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
    "text": "正在为您规划从中海名城到四川路虎4S店的路线...已规划完成，全程约12公里，预计需要25分钟。考虑到明天晚上的路况和找停车位的时间，建议您晚上8点20左右出发比较合适，这样能提前10分钟左右到达，时间比较从容。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "成都市武侯区二环路南四段88号",
        "route_preference": "fastest"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "对了，我其实挺好奇的，这款揽胜极光现在有没有电动或者混动版本？我开的宝马5系是燃油的，最近也在考虑下一辆车要不要换成新能源。",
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
    "text": "揽胜极光目前有插电混动版本，叫揽胜极光P300e，纯电续航能跑60多公里，综合油耗很低，日常通勤用电就够了，长途还能用油。不过路虎的新能源车型相对小众一些。您既然开宝马5系，其实宝马的新能源做得挺成熟的，5系就有插混版本530Le，或者可以看看i5纯电版。明天试驾时可以问问销售，看他们店里有没有混动版可以对比体验一下。",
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
    "text": "明天晚上的话，二环路南四段那一带会不会堵？我记得那边好像有个商圈，晚上人挺多的。能不能帮我规划一条避开拥堵的路线？",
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
    "text": "正在为您重新规划避开拥堵的路线...已规划完成！新路线避开了二环路南四段商圈路段，改走内侧道路，全程约13公里，预计需要22分钟。虽然距离稍远一点，但能避开晚高峰的拥堵，反而更快。建议您还是8点20左右出发就可以。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "成都市武侯区二环路南四段88号",
        "route_preference": "avoid_congestion"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "好的，那明天到时候记得提前提醒我一下出发时间，别让我忘了。对了，我想问一下，4S店那边停车方便吗？需要提前了解一下停车位置吗？",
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
好的，那明天到时候记得提前提醒我一下出发时间，别让我忘了。对了，我想问一下，4S店那边停车方便吗？需要提前了解一下停车位置吗？

### 当前阶段描述
估算到达时间并提醒用户预约时间安排

### 记忆库中的所有记忆
```json
[
  {
    "id": "101b8909-b2f5-4204-81fc-4f849dcb38e8",
    "content": "用户喜欢川菜，但偏好不要太辣、相对清淡的口味",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对川菜口味的持续性偏好，属于饮食习惯的语义记忆，未来推荐餐厅时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "edb9eb8c-2b93-4d36-963d-fa8345b62e2d",
    "content": "用户车上配有防滑链",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户车辆配置的长期稳定信息，未来在冰雪天气或类似场景下可能需要参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "211b809b-db71-4ad9-b346-b307287b9fc4",
    "content": "用户有一个女儿",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户家庭成员的长期稳定信息，未来对话中可能需要参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b7c3734e-4be7-4a9f-9992-89d6dd614b94",
    "content": "用户女儿在2024年6月17日发烧",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是发生在具体时间点的健康事件，短期内可能需要跟进关心",
      "time_normalized": false
    },
    "invalid_at": "2024-06-24T00:00:00",
    "vector": null
  },
  {
    "id": "e45e661b-2569-43e8-8638-baf036056af9",
    "content": "用户在2024年6月19日晚上9点约了四川路虎4S店试驾揽胜极光（对混动版本P300e感兴趣），地址是成都市武侯区二环路南四段88号，建议8点20左右从中海名城出发，已规划避开二环路南四段商圈拥堵的路线（约13公里，预计22分钟）",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "补充试驾行程的路线规划信息，用户特别关注了二环路南四段商圈的拥堵问题并要求规划避堵路线，这是对同一试驾事件的重要补充细节",
      "time_normalized": false
    },
    "invalid_at": "2024-06-18T00:00:00",
    "vector": null
  },
  {
    "id": "ae4c5ab8-6a90-494c-8ef7-41cfe626af5f",
    "content": "用户居住在中海名城",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的居住地信息，属于长期稳定的地理位置信息，未来推荐周边服务、餐厅、路线规划等场景都可能用到",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "10e5e0a3-ed5b-48c6-8aa7-1e49f2bb4e04",
    "content": "用户目前开的是宝马5系燃油版",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户当前车辆的长期稳定信息，未来在推荐车辆、维修保养、路线规划等场景可能需要参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "7438d477-757e-4249-a9f3-a66fd651254e",
    "content": "用户正在考虑下一辆车换成新能源车型",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的购车意向和偏好，属于持续性的消费倾向，未来推荐车辆、充电桩、新能源政策等场景可能需要参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4e29267e-e220-4cfd-9374-09ac4dd2385f",
    "content": "用户了解二环路南四段有商圈，晚上人流量大容易拥堵",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对成都本地交通状况的认知，属于地理知识类的语义记忆，未来规划路线时可以参考用户的这一认知",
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
   - 结合 当前时间: 2024-06-18 20:23:17 判断是否需要提醒用户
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
