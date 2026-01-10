# Recaller Prompt #11

- **Agent**: recaller
- **ID**: 11
- **Time**: 2026-01-05 16:56:37
- **Session**: 9
- **Turn**: 5

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-21 08:17:36

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，上周末我带孩子去的那个公园叫什么来着？我想再去一次",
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
    "text": "让我帮您查一下上周末的导航记录...嗯，我看到记录显示您是在五天前，也就是6月16日去的翠湖公园，不是上周末哦。是这个地方吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "sqlite_read_query_faceid",
      "description": null,
      "arguments": {
        "query": "SELECT l.name, l.address, l.latitude, l.longitude, pll.visit_time FROM person_location_links pll JOIN locations l ON pll.poi_id = l.poi_id WHERE pll.person_id = :FACE_ID AND l.category = '公园' AND pll.visit_time >= '2024-06-14' AND pll.visit_time < '2024-06-17' ORDER BY pll.visit_time DESC LIMIT 1"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "对对对，就是翠湖公园！那天是周日带儿子去的，他玩得挺开心。帮我导航过去吧，今天再带他去玩玩",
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
    "text": "好的，正在为您导航到翠湖公园...导航已开始，全程约15公里，预计25分钟到达。祝您和孩子玩得开心！",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "翠湖公园",
        "latitude": 25.0453,
        "longitude": 102.7075
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "对了面壁同学，我儿子上次在翠湖公园特别喜欢那个儿童攀爬区，这次去还想带他玩那个。你知道那边还有什么适合小孩子的游乐设施吗？",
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
    "text": "翠湖公园的儿童游乐设施还挺丰富的。除了您儿子喜欢的攀爬区，那边还有沙池、秋千、跷跷板，还有一个小型的滑梯组合。公园里还有个小型的儿童游乐场，有旋转木马和碰碰车，不过这些是要单独收费的。对了，公园湖边还有个喂鸭子的区域，很多小朋友都喜欢在那玩。您儿子多大了？我可以根据年龄推荐更合适的项目。",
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
    "text": "他今年8岁了,上小学二年级。喂鸭子听起来不错,上次去没注意到这个地方。对了,那个儿童游乐场的旋转木马大概多少钱一次?",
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
    "text": "这个我不太确定呢，游乐场的收费项目价格可能会有调整。不过一般公园里的旋转木马大概在10-20元一次，您到了现场可以看一下具体的价目表。8岁的孩子正是活泼好动的年纪，攀爬区和喂鸭子应该都挺适合他的，到时候可以让他多玩玩这些项目。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "翠湖公园儿童游乐场旋转木马的价格"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "那到时候我带点面包去喂鸭子，儿子肯定喜欢。对了，你知道翠湖公园里有没有适合全家一起玩的项目？我老婆也想一起去，想找点大人小孩都能参与的活动",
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
那到时候我带点面包去喂鸭子，儿子肯定喜欢。对了，你知道翠湖公园里有没有适合全家一起玩的项目？我老婆也想一起去，想找点大人小孩都能参与的活动

### 当前阶段描述
行进中讨论适合家庭出行的公园活动建议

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
    "id": "b2a31c81-f38e-496e-8e64-86ec2234b9b0",
    "content": "用户在2024年6月16日（周日）带儿子去了翠湖公园，儿子玩得挺开心",
    "retention_type": "episodic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户补充了重要细节：明确是周日、是带儿子去的、儿子玩得开心，这些信息丰富了这次出行事件的描述",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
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
   - 结合 当前时间: 2024-06-21 08:17:36 判断是否需要提醒用户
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
