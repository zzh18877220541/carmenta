# Recaller Prompt #50

- **Agent**: recaller
- **ID**: 50
- **Time**: 2026-01-04 16:15:07
- **Session**: 7
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-21 08:38:27

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，我的车电量快不行了，还能跑多远？能帮我找个最近的快充站吗？",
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
    "text": "好的，我来帮您找最近的快充站。请问您的车辆当前剩余电量是多少？另外您现在的位置在哪里？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "请问您的车辆当前剩余电量是多少？另外您现在的位置在哪里？"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "剩余电量只有8%了，续航显示还能跑大概30公里。我现在在天府三街这边，刚准备从公司出发。",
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
    "text": "正在为您查找天府三街附近的快充站...已找到，距离您最近的是天府三街地铁站旁的特来电充电站，约1.2公里，有8个120kW直流快充桩可用。以您当前30公里续航，完全可以到达。需要我为您导航过去吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_position",
      "description": null,
      "arguments": {
        "keyword": "天府三街 快充站",
        "city": "成都"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，麻烦导航过去吧，我现在就出发。",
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
    "text": "正在为您启动导航...导航已开启，目的地特来电充电站，距离1.2公里，预计3分钟到达，请安全驾驶。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "特来电充电站(天府三街地铁站)",
        "latitude": 30.5631,
        "longitude": 104.0668
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "好的，到了充电站我准备充到80%就行，平时我都是这样充的，对电池好一些。你帮我设置一下充电上限80%吧。",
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
    "text": "好的，已为您设置充电上限为80%。这个习惯确实对电池寿命有好处，我已经记住您的偏好了，下次充电时会自动应用这个设置。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "save_preference",
      "description": null,
      "arguments": {
        "preference_text": "用户习惯将电动车充电到80%就停止，认为这样对电池好",
        "category": "charging",
        "tags": [
          "充电",
          "电池保养",
          "80%"
        ]
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "对了面壁同学，等会儿充电估计要半个小时左右，你能不能给我推荐点适合充电时听的歌？我平时喜欢流行音乐和轻摇滚。",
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
    "text": "当然可以！根据您喜欢流行音乐和轻摇滚的偏好，我为您准备了一个适合充电等待的歌单，节奏轻松不会太激烈，正好半小时左右听完。正在为您播放...已开始播放，包含了一些经典的流行和轻摇滚曲目，希望您喜欢。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "music_play",
      "description": null,
      "arguments": {
        "singer": "流行音乐/轻摇滚歌手",
        "song": "充电等待歌单"
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "面壁同学，我现在电量还剩多少？大概还有多久能到充电站？",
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
面壁同学，我现在电量还剩多少？大概还有多久能到充电站？

### 当前阶段描述
监控剩余电量和预计到达时间，提供实时电量消耗提醒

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
    "content": "用户喜欢听流行音乐和轻摇滚，特别是适合开车兜风的轻松节奏歌曲（不要太激烈），也适合充电等待时听；并已收藏兜风歌单以便日后直接使用；上班路上也喜欢听轻松的音乐；车内空调偏好温度为24度",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户在充电场景下再次确认了流行音乐和轻摇滚的偏好，补充了充电等待时的音乐使用场景，与现有音乐偏好记忆高度相关，更新后可以在更多场景下为用户提供个性化音乐推荐",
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
  },
  {
    "id": "06d410f0-323a-4b1c-97f5-c08855cb1a97",
    "content": "用户的公司位于成都高新区天府三街腾讯大厦",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提供了公司地址信息，这是稳定的工作地点，未来在导航、路线规划、通勤建议等场景中会频繁使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1f171a53-89a4-40ee-bde8-8dec2ad82c84",
    "content": "用户在通勤时比较赶时间，路线规划需要优先避开拥堵路段、修路路段和事故路段",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了持续性的路线规划偏好，这是一个稳定的通勤习惯，未来在为用户规划路线时需要优先考虑",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "46580132-072e-4c6e-86b0-70d579e7476f",
    "content": "用户关注科技圈新闻，尤其是互联网行业和AI领域的资讯；用户从事开发工作，对AI技术（如GPT-5等）比较敏感；用户团队使用GitHub Copilot进行代码开发，认为AI代码生成工具能提升效率但需要仔细review不能完全依赖",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": "2024-06-20T00:00:00",
    "metadata": {
      "reason": "用户补充了具体的开发工具使用情况和对AI辅助开发的态度，这是稳定的工作习惯和技术观点，与现有的职业和技术关注记忆高度相关，合并更新后可以更好地为用户推荐开发工具和技术资讯",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "cb1f0b14-c517-4010-8c6f-2f34f24bb1cb",
    "content": "用户认为AI在代码review和单元测试生成这两块帮助最大，尤其是写测试用例，AI能快速生成覆盖各种边界情况的测试",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对AI在开发工作中具体应用场景的评价和偏好，这是稳定的工作习惯和工具使用偏好，未来在推荐开发工具或讨论AI辅助开发时可以参考",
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
   - 结合 当前时间: 2024-06-21 08:38:27 判断是否需要提醒用户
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
