# Recaller Prompt #39

- **Agent**: recaller
- **ID**: 39
- **Time**: 2026-01-10 11:33:06
- **Session**: 8
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-22 20:12:17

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
    "text": "您好！我记得您今晚21:30要去萧山机场接您的爱人，航班号是CA1536，需要我帮您查询一下航班的最新到达时间吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_memory",
      "description": null,
      "arguments": {
        "query": "接机 航班"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "好的，麻烦你帮我查一下航班情况，看看会不会晚点。",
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
    "text": "正在为您查询CA1536航班的最新动态...已查询完成，该航班目前准点，预计21:30准时到达萧山机场T3航站楼。现在是20:12，建议您20:50左右到达接机口就可以了。需要我帮您规划去机场的路线吗？",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "get_weather",
      "description": null,
      "arguments": {
        "location": "萧山机场",
        "type": "current"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，那你帮我规划一下路线吧，我现在在家里。对了，我不太喜欢走拥堵的路段，能不能帮我避开堵车的地方？",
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
    "text": "正在为您规划前往萧山机场的路线...已规划完成，为您选择了避开拥堵的路线，全程走地面道路，避开了高架和隧道，预计40分钟到达T3航站楼接机口，路况良好。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "萧山机场T3航站楼",
        "route_preference": "avoid_congestion"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "太好了，那我现在就出发吧。对了，机场那边停车方便吗？T3航站楼的接机停车场是不是在地下？",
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
    "text": "正在为您查询T3航站楼停车场信息...已查询到，T3航站楼有地面和地下两层停车场，接机建议停在地面P3停车场，离到达口最近，出来就能看到接机口，很方便。地下停车场主要是长期停车用的。现在车位充足，您到了可以直接进去。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "萧山机场T3航站楼停车场"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "谢谢提醒！对了，我等他的时候可以在附近转转吗？T3航站楼那边有什么吃的或者能坐下来休息的地方吗？万一他出来慢一点我也不会太无聊。",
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
    "text": "正在为您查询T3航站楼的美食和休息区...已查询到，T3航站楼到达层有星巴克、肯德基和几家中式快餐，价格稍贵但还算方便。如果想坐下来休息，到达层有公共休息区，座位挺多的。另外提醒您一下，现在6月天气有点热，航班落地后旅客取行李一般需要15-20分钟，您可以先在休息区坐坐，看到航班落地提示再去接机口就来得及。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "萧山机场T3航站楼 餐厅 休息区"
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "好的，那我现在就出发了。诶对了，这个时间点文三路到机场高速那段路会不会堵？我怕路上有什么突发情况耽误时间。",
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
好的，那我现在就出发了。诶对了，这个时间点文三路到机场高速那段路会不会堵？我怕路上有什么突发情况耽误时间。

### 当前阶段描述
根据实时路况调整路线并提供避坑建议，确保准时到达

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
    "content": "用户上班路上喜欢听轻松舒缓的音乐，偏好纯音乐和轻柔的流行歌，喜欢抒情的慢歌，早高峰开车时需要既不犯困又能保持心情平和的音乐；充电等待时也喜欢听轻松舒缓的音乐；堵车时会感到烦躁，需要舒缓音乐来放松心情",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-18T00:00:00",
    "metadata": {
      "reason": "用户在堵车场景下明确表达了因烦躁而需要舒缓音乐的需求，这补充了现有音乐偏好记忆，增加了堵车这一具体使用场景和情绪触发因素",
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
  },
  {
    "id": "ae5165ab-143f-4b19-9d23-a9e64aab0238",
    "content": "用户上班去滨江时经常在复兴大桥段遇到早高峰堵车",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到平时上班经常遇到的堵车问题，这是一个持续性的通勤痛点，属于语义记忆，未来可用于路线规划时主动避开该路段或提供绕行建议",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d93fc105-3e47-43ad-ab4f-90f19ceba0e7",
    "content": "用户开车比较谨慎，不喜欢走高架（车速快、变道频繁、压力大）和隧道（尤其是长隧道，光线变化大导致眼睛不适、容易晕眩，且信号不好导航会断、缺乏安全感），也要避开路况复杂的路口（如文一西路和教工路路口，早高峰左转车道特别长且经常有电动车横穿），导航时偏好地面道路，喜欢走地面道路欣赏周围风景，认为这样开车更舒服",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-19T00:00:00",
    "metadata": {
      "reason": "用户再次强调了避开高架和隧道、偏好地面道路的导航偏好，并补充了新的原因：喜欢看着周围的风景开车会更舒服。这进一步丰富了现有的驾驶偏好记忆，应该更新以保持完整性",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "60f47d29-735e-4c41-b1fb-d6990be08f4a",
    "content": "用户从家去公司上班时，江南大道是一条路况不错的通勤路线",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户确认选择江南大道这条路线，助手反馈路况不错，这是一条可复用的通勤路线信息，属于语义记忆，未来可用于路线推荐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "55647e0b-bb14-42c5-b5d9-7c22c10d6950",
    "content": "用户配偶2024年6月20日至6月23日在北京出差，停留三天",
    "retention_type": "episodic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到配偶这次去北京要待三天，这是一个具体的时间段事件，属于情节记忆，可用于未来几天的相关服务（如提醒接机时间等）",
      "time_normalized": false
    },
    "invalid_at": "2024-06-23T00:00:00",
    "vector": null
  },
  {
    "id": "ed1f480e-0359-4ec4-9607-0ab21a403509",
    "content": "用户配偶喜欢吃北京本地菜，特别是烤鸭、炸酱面等地道北京菜",
    "retention_type": "semantic",
    "created_at": "2024-06-20T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户配偶的饮食偏好是稳定的个人特征信息，属于语义记忆，未来在推荐餐厅、安排行程时可以使用。虽然助手调用了save_memory工具，但工具调用只是行为模拟，实际记忆存储需要由记忆管理系统执行",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "87e20243-ac20-44fc-acb3-1ab86d27690e",
    "content": "用户2024年6月22日晚上21:30需要去萧山机场接配偶，配偶乘坐CA1536航班到达",
    "retention_type": "episodic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点的单一事件，属于情节记忆。虽然助手调用了add_schedule工具，但工具调用只是行为模拟，记忆系统需要独立存储此信息以便未来使用",
      "time_normalized": false
    },
    "invalid_at": "2024-06-22T00:00:00",
    "vector": null
  },
  {
    "id": "c25fe358-cffc-4da8-afe8-3cd297427294",
    "content": "用户的固定车位位置在前方左侧第三个位置",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "固定车位是一个稳定的地理位置信息，属于语义记忆，未来可用于泊车辅助和停车导航场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "484bf6df-9bb0-412c-9b31-c869c873d4b4",
    "content": "用户驾驶宝马3系车型",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确提到自己的车是宝马3系，这是稳定的车辆信息，属于语义记忆，未来可用于停车位推荐、车辆相关服务等场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "8eeac96a-3ae6-497e-b529-5b86eaadc02a",
    "content": "用户的宝马3系车身较长，无法停入机械车位，需要寻找地面标准车位，偏好宽敞的车位",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": "2024-06-21T00:00:00",
    "metadata": {
      "reason": "用户再次强调需要宽敞的地面标准车位，补充了对车位宽敞度的具体要求，更新现有停车偏好记忆使其更完整",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "82671718-dfce-4682-b410-c02e201b0d49",
    "content": "用户夜里停车时会感到紧张，需要舒缓音乐来放松",
    "retention_type": "semantic",
    "created_at": "2024-06-21T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了夜间停车场景下的情绪状态（紧张）和应对需求（舒缓音乐放松），这是一个可复现的场景偏好，属于语义记忆，未来在夜间停车场景可主动提供舒缓音乐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "84c86190-ece4-489f-9509-ac2290991864",
    "content": "用户偏好避开拥堵路段，导航时希望规避堵车的地方",
    "retention_type": "semantic",
    "created_at": "2024-06-22T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了不喜欢走拥堵路段的偏好，这是一个持续性的导航偏好，属于语义记忆，未来在路线规划时应优先选择避开拥堵的路线",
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
   - 结合 当前时间: 2024-06-22 20:12:17 判断是否需要提醒用户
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
