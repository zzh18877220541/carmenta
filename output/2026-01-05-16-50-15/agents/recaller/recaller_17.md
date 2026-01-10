# Recaller Prompt #17

- **Agent**: recaller
- **ID**: 17
- **Time**: 2026-01-05 16:59:39
- **Session**: 10
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-22 08:17:32

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我昨天去过哪个充电站来着?能帮我导航过去吗?",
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
    "text": "正在为您查询导航记录...根据记录，您说的是昨天，但实际上是上周六（6月15日）去的国家电网充电站，这个是您要去的地方吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "sqlite_read_query_faceid",
      "description": null,
      "arguments": {
        "query": "SELECT l.name, l.latitude, l.longitude, pll.visit_time FROM person_location_links pll JOIN locations l ON pll.poi_id = l.poi_id WHERE pll.person_id = :FACE_ID AND l.category = '充电站' ORDER BY pll.visit_time DESC LIMIT 5"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "对对对，就是那个国家电网充电站！麻烦导航过去吧。",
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
    "text": "好的，正在为您启动导航前往国家电网充电站...导航已开启，全程约15公里，预计25分钟到达，路况良好。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "国家电网充电站",
        "latitude": 30.2993,
        "longitude": 120.0553
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "这个充电站的快充速度还挺快的，上次充满好像只用了40多分钟。不过周末人多的时候要排队，这次周六去应该会好一些吧？",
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
    "text": "是的，这个充电站的120kW快充桩确实挺给力的。不过您说得对，周末人流量会大一些。今天是周六早上8点多，现在去应该还好，避开了高峰期。建议您到了之后如果看到有空位就直接充，别等到中午人多的时候。对了，您现在电量还剩多少？",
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
    "text": "还剩30%多一点吧，续航显示还有150公里左右。我一般习惯低于30%就去充电，不太敢让它掉到太低。",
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
    "text": "您这个充电习惯挺好的，30%就去充电是比较合理的策略。电池在20%-80%之间充电对电池寿命最好，而且也不用担心续航焦虑。像您这样保持30%以上的电量，既能保护电池，也有足够的应急里程。到了充电站充到80%左右就可以了，既快又省时间。",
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
    "text": "大概还有多久能到？我看导航上好像前面有点堵车。",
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
    "text": "正在查询当前导航状态...根据实时路况，前方文一西路段有轻微拥堵，预计会延迟3-5分钟。不过整体影响不大，预计还需要20分钟左右到达充电站。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_system_status",
      "description": null,
      "arguments": {
        "item": "navigation_status"
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "好的，那我不着急，安全第一。对了，这个充电站旁边有没有便利店什么的？我想充电的时候去买瓶水。",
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
好的，那我不着急，安全第一。对了，这个充电站旁边有没有便利店什么的？我想充电的时候去买瓶水。

### 当前阶段描述
行驶过程中关注路线指引和预计到达时间

### 记忆库中的所有记忆
```json
[
  {
    "id": "c07c8df3-589e-482e-b6cf-0ef1dfe3b7ac",
    "content": "用户驾驶理想L9车型，车身较大，在一些老停车场停车比较费劲，对停车位宽敞度有较高要求",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户补充了关于理想L9车身大、在老停车场停车困难的信息，这是对车辆使用特征的重要补充，有助于未来提供停车场推荐和导航服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "395163e1-6f59-4ad0-bd85-a1a02dffaadb",
    "content": "用户不喜欢有大货车的路段，认为大货车行驶速度慢令人烦躁，偏好导航时避开大货车较多的路段",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的导航路线偏好是持续性的语义记忆，对未来提供导航服务有重要参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c097ddb2-a223-49ad-a1a8-e7e689070814",
    "content": "用户有儿子，今年8岁，上小学二年级",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户提供了儿子的具体年龄和年级信息，这是对原有家庭成员记忆的重要补充，有助于未来提供更精准的年龄适配服务和推荐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "458cb21c-5f4a-457c-bd95-f60272449555",
    "content": "用户喜欢城西宠物乐园（西溪路288号），认为适合带孩子去",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户对特定地点的偏好是持续性的语义记忆，对未来推荐类似场所有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "f8174d85-c5aa-426a-a6c0-2ecca9bc3fcc",
    "content": "文一西路在2024年6月中旬正在修路施工，交通拥堵严重，用户偏好导航时避开该路段",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提出文一西路修路堵车的情况和避开该路段的偏好，这是持续性的导航偏好信息，与现有记忆395163e1（避开大货车路段）类似，都是用户的路线规划偏好，具有未来使用价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1f2e05ad-1d83-4d7a-847a-6fcfdfa65514",
    "content": "用户儿子最近天天缠着用户要养金毛犬，用户曾去宠物店了解情况",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户提供了更具体的信息，明确儿子想养的是金毛犬，并且说明了去宠物店的目的是了解情况，这是对原有语义记忆的细化更新",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "0567b9dc-9587-4f63-b311-b71a52eb08eb",
    "content": "用户担心工作太忙无法照顾宠物",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的生活状态和顾虑是重要的语义记忆，有助于未来提供符合其实际情况的宠物饲养建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c464149d-4067-4634-b77a-57620a9cdd26",
    "content": "用户偏好导航时避开古翠路，因为该路段交通拥堵严重",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提出古翠路堵车严重并要求避开该路段，这是持续性的导航偏好信息，与现有记忆395163e1和f8174d85类似，都是用户的路线规划偏好，具有未来使用价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "8254c5aa-567e-4468-8225-fd33ff5df6ef",
    "content": "用户偏好导航时避开古墩路，因为该路段交通拥堵严重",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提出古墩路堵车严重并要求避开该路段，这是持续性的导航偏好信息，与现有记忆395163e1、f8174d85和c464149d类似，都是用户的路线规划偏好，具有未来使用价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "8a4e9687-9182-4cd4-adec-49c07463bf1c",
    "content": "用户儿子特别喜欢翠湖公园的儿童攀爬区",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "儿子对特定游乐设施的偏好是持续性的语义记忆，有助于未来推荐类似的游乐场所和设施",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "2de2897c-2dd2-4a0c-b7f4-b61bb1434fdb",
    "content": "用户有老婆，一家三口（用户、老婆、8岁儿子）",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到老婆也想一起去翠湖公园，补充了家庭成员信息，这是重要的语义记忆，有助于未来提供适合全家的活动推荐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "988ffc43-74e5-47e5-83df-d5f6e397c099",
    "content": "用户在2024年6月15日（2024年6月15日（周六））去过国家电网充电站",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点发生的单一事件，属于情节记忆。虽然助手调用了查询工具，但这只是行为模拟，需要将这次充电站访问记录保存到记忆系统中，以便未来用户询问历史行程时可以提供准确信息",
      "time_normalized": true
    },
    "invalid_at": "2024-06-15T00:00:00",
    "vector": null
  },
  {
    "id": "3857b7c3-c9fc-46f4-b0d2-f94b7650aa79",
    "content": "国家电网充电站配备120kW快充桩，充满电约需40多分钟，周末人流量较大可能需要排队",
    "retention_type": "semantic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户分享了对国家电网充电站的使用体验，包括快充速度和周末排队情况，这是关于充电站的持续性知识，有助于未来提供充电站推荐和时间规划建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "20728baf-253f-4991-8eda-cacda04e747f",
    "content": "用户习惯在电量低于30%时去充电，不会让电量掉到太低，偏好在20%-80%区间充电以保护电池寿命",
    "retention_type": "semantic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的充电习惯是持续性的行为偏好，属于语义记忆，有助于未来提供充电提醒和电池保养建议",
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
   - 结合 当前时间: 2024-06-22 08:17:32 判断是否需要提醒用户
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
