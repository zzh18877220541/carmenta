# Recaller Prompt #18

- **Agent**: recaller
- **ID**: 18
- **Time**: 2025-12-30 18:31:33
- **Session**: 2
- **Turn**: 8

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-16 11:42:35

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我在美团上点了个外卖，想去店里自己取，帮我导航到店里吧。",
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
    "text": "没问题，我这就为您查询路线。请问您是在哪家店点的外卖呢？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "好的，面壁同学这就为您安排。请问您点的是哪家餐厅的外卖？或者您可以告诉我店名的关键字。"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "是杭州西湖区文二路上的老头儿油爆虾，店名叫老头儿油爆虾文二路店。",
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
    "text": "正在为您查询老头儿油爆虾文二路店的位置信息...查询到了，该店位于杭州市西湖区文二路299号，已为您找到最佳位置。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "老头儿油爆虾文二路店"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，那帮我规划一下路线吧，看看现在路上堵不堵，大概多久能到。",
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
    "text": "正在为您规划前往老头儿油爆虾文二路店的路线...已为您规划完成。目前路况良好，全程约2.5公里，预计10分钟后即可到达目的地。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "path_planning",
      "description": null,
      "arguments": {
        "origin": "120.1297,30.2731",
        "destination": "120.1297,30.2731"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "好的，那我们出发吧。对了，现在是中午，路上可能有点闷，帮我放点音乐吧，来点轻快的流行音乐，适合午饭时间听的那种。",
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
    "text": "没问题。我记得您在白天更喜欢节奏感强的曲风，正在为您搜索并播放轻快的午间流行歌单...已经开始播放了，祝您用餐愉快，我们出发吧。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "music_play",
      "description": null,
      "arguments": {
        "tags": [
          "轻快",
          "流行音乐",
          "节奏感强"
        ],
        "reason": "午间时分，根据您的偏好为您播放节奏感强的流行音乐"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "说到餐饮，我最近看到一条新闻，说现在有些餐厅开始用AI机器人送餐和做菜了，你觉得这个技术靠谱吗？",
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
    "text": "确实非常靠谱！现在的AI配送机器人避障能力很强，能有效提升出餐效率。我知道您一直很关注像苹果Vision Pro这类前沿科技，其实AI机器人在餐饮的应用，也是空间计算和智能感知技术的实景落地。这种技术能保证口味标准，还能减少人为接触，特别是在午高峰这种忙碌时段，能帮上大忙呢。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "说起这个老头儿油爆虾，他家的油爆虾确实做得不错。不过我最近在控制饮食，你说这种油爆的菜，怎么吃才能相对健康一点？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 6,
    "speaker": "assistant",
    "text": "油爆虾确实美味，但油盐含量确实偏高。建议您吃的时候可以先用纸巾吸一下表面的油，或者搭配一些清淡的蔬菜。另外，老头儿家的油爆虾精髓在于通过高温快速锁住虾肉鲜甜，如果您在家尝试，可以用空气炸锅喷少量油来模拟高温油爆的效果，这样会健康很多。对了，我注意到您周三晚上预约了消化内科，最近肠胃如果不太舒服，这类油炸食品还是要适量哦。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 7,
    "speaker": "user",
    "text": "面壁同学，车里有点热，帮我把空调温度调低一点吧，调到23度左右就行。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": null
  },
  {
    "id": 7,
    "speaker": "assistant",
    "text": "好的，正在为您调节空调温度...已为您将车内空调调至23度，让您在取餐路上更舒适。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "car_control",
      "description": null,
      "arguments": {
        "domain": "airconditioner",
        "action": "set_temp",
        "param": "{\"temp\": 23}"
      }
    }
  },
  {
    "id": 8,
    "speaker": "user",
    "text": "面壁同学，快到了吧？我看看取餐码，一会儿到了直接报码就能拿了。",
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
面壁同学，快到了吧？我看看取餐码，一会儿到了直接报码就能拿了。

### 当前阶段描述
到达前提醒用户准备取餐，并提供预计停留时间信息

### 记忆库中的所有记忆
```json
[
  {
    "id": "df6a71d4-7c74-4e9c-97f1-be3cec126c71",
    "content": "2024年6月19日（周三）(2024-06-19)晚上10点半有医院预约：浙江省人民医院消化内科，李医生，预约号HZ20240619-1028",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确要求记录的具体时间点的医院预约事件",
      "time_normalized": true
    },
    "invalid_at": "2024-06-19T00:00:00",
    "vector": null
  },
  {
    "id": "3593ee46-14aa-4cdc-b524-ed4e97ad0e93",
    "content": "用户关注科技圈动态，特别是苹果Vision Pro产品线的发展，对空间计算和AI集成等前沿技术感兴趣",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了对科技产品的持续关注和兴趣，这是一个稳定的个人特征和偏好，有助于未来提供相关话题和服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "da176b97-ff41-4304-89e1-f69c79978b62",
    "content": "用户是一个15人技术团队的技术经理，在团队管理中遇到工作节奏同步、时间管理和任务分配方面的困扰",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户的职业角色和当前面临的管理挑战是稳定的个人信息，有助于未来提供针对性的建议和支持",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "3137a254-3b04-47d1-977c-3c96bb3706c6",
    "content": "用户音乐偏好：白天喜欢节奏感强的流行音乐和电子音乐，深夜开车时更喜欢舒缓的音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了稳定的音乐偏好模式，这是一个可复现的、与特定场景相关的持续性偏好，有助于未来提供个性化的音乐推荐和服务",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "0ee8ff72-fe4e-4bcc-9168-351bbd16c82b",
    "content": "用户最近在控制饮食，关注健康饮食方式",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表示正在控制饮食并询问健康吃法，这是一个当前的持续性健康管理状态，对未来饮食建议和健康相关服务有参考价值",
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
   - 结合 当前时间: 2024-06-16 11:42:35 判断是否需要提醒用户
        - 如果记忆中包含的时间与当前时间在同一天，则`has_reminder`输出 true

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
