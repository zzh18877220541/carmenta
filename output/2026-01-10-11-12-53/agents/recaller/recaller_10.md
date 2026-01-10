# Recaller Prompt #10

- **Agent**: recaller
- **ID**: 10
- **Time**: 2026-01-10 11:17:06
- **Session**: 2
- **Turn**: 4

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-16 08:27:18

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，电量怎么只剩这么点了？附近有充电桩吗？我得赶紧充上电。对了，明天早上8点半我要从家里出发去父母家，地址是杭州市上城区望江家园东园35幢，到时候提醒我提前充好电，别再像今天这样。",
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
    "text": "好的，我来帮您查找附近的充电桩。不过我需要先确认一下，您现在的位置在哪里呢？还有您家的具体地址是？这样我才能精准地为您找到最近的充电桩，也能为明天去父母家的行程设置充电提醒。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "请问您现在的位置在哪里？另外，您家的地址是？这样我才能帮您查找附近的充电桩，并为明天的出行做好充电提醒。"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "我现在在滨江区网商路附近，就是公司这边。家的地址是西湖区文三路368号华星时代广场。你先帮我找找附近能快充的桩吧，我这电量确实有点急。对了，明天早上8点半我要从家里，就是文三路368号华星时代广场那边出发，去父母家，地址是上城区望江家园东园35幢，你到时候提前提醒我充好电再出门。",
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
    "text": "好的，我已经为您设置了明天早上7点半的充电提醒，确保您8点半从文三路368号出发去望江家园东园35幢时有足够的电量。现在正在为您查找滨江区网商路附近的快充桩...已找到，最近的是网商路地铁站旁的国家电网充电站，距离您约800米，有6个空闲的直流快充桩，充电功率120kW。我现在帮您导航过去吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "title": "去父母家前充电提醒",
        "schedule_time": "2024-06-17 07:30:00",
        "description": "明天早上8点半从家（西湖区文三路368号华星时代广场）出发去父母家（上城区望江家园东园35幢），请提前充好电"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好，那就导航去网商路地铁站那个充电站吧，麻烦帮我规划一下最快的路线，我得赶紧把电充上。",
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
    "text": "好的，正在为您规划去网商路地铁站充电站的最快路线...已规划完成，全程约2.3公里，预计5分钟到达，目前路况畅通。现在就出发，很快就能充上电了。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "网商路地铁站国家电网充电站",
        "route_preference": "最快"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "面壁同学，能帮我放点音乐吗？充电要等一会儿，来点轻松的歌听听吧。",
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
面壁同学，能帮我放点音乐吗？充电要等一会儿，来点轻松的歌听听吧。

### 当前阶段描述
播放音乐：推荐驾驶场景歌单缓解充电等待焦虑

### 记忆库中的所有记忆
```json
[
  {
    "id": "068fcf10-6d1f-4af9-877d-5239897988f5",
    "content": "用户偏好中石化加油站，认为油品更靠谱",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的持续性偏好，属于语义记忆，在未来推荐加油站时可以优先推荐中石化",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4c448dba-8e2a-4851-ac24-422496da3872",
    "content": "用户在滨江上班",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到去滨江上班，这是一个稳定的工作地点信息，属于语义记忆，未来可用于路线规划、推荐服务等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "619f01bf-6e9b-4cab-ab7f-d04ba9fa4978",
    "content": "用户上班路上喜欢听轻松舒缓的音乐，偏好纯音乐和轻柔的流行歌，喜欢抒情的慢歌，早高峰开车时需要既不犯困又能保持心情平和的音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户提供了更详细的音乐偏好信息，对现有的音乐偏好记忆进行补充和细化，更新后可以更精准地为用户推荐音乐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "91e0e526-2d1d-4f72-89e1-e21c57d95eff",
    "content": "用户喜欢谭维维演唱的《如果有来生》",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对特定歌曲和演唱者的喜好，这是一个稳定的音乐偏好，属于语义记忆，未来可用于音乐推荐和歌单定制",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "db4498df-6ddc-4073-933a-15a7f4aa7413",
    "content": "用户父母家地址：杭州市上城区望江家园东园35幢",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户父母家的地址是稳定的地理信息，属于语义记忆，未来可用于导航、行程规划等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "56e2a91d-3ae4-4111-a7a1-1a17e97548c0",
    "content": "用户计划2024年6月17日早上8点半从家（西湖区文三路368号华星时代广场）出发去父母家（上城区望江家园东园35幢）",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "补充了出发地的具体地址信息，使这个情节记忆更加完整准确",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  },
  {
    "id": "25c18f36-af93-426e-b83b-c89b6b932f41",
    "content": "用户需要在出行前确保车辆充好电，曾因电量不足遇到困扰",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了对出行前充电的重视，这是一个持续性的用车习惯偏好，未来可用于出行前的主动提醒",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "fb10b296-b9d9-4d91-b1ae-78b1634d49d0",
    "content": "用户家庭地址：杭州市西湖区文三路368号华星时代广场",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提供了家庭地址，这是稳定的地理信息，属于语义记忆，未来可用于导航、行程规划、充电桩推荐等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "4ba605f5-1469-4c66-9369-000203567c03",
    "content": "用户工作地点在杭州市滨江区网商路附近",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到公司在滨江区网商路附近，这是对现有'用户在滨江上班'记忆的补充，提供了更具体的位置信息，属于语义记忆",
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
   - 结合 当前时间: 2024-06-16 08:27:18 判断是否需要提醒用户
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
