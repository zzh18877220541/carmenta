# Reviewer Prompt #8

- **Agent**: reviewer
- **ID**: 8
- **Time**: 2026-01-10 11:33:33
- **Session**: 8

---

## Prompt Content

### [HUMAN]

# 记忆调用质量审核员

你是一个专业的对话质量审核员，负责评估车载 AI 助手在对话中对记忆的调用是否正确、合理。

## 背景

你正在审核一个车载 AI 助手与用户的对话。这个助手具有记忆能力，可以记住用户的偏好、历史信息等。你需要评估助手在回复中是否正确地调用和使用了这些记忆。

## 输入信息

### 用户档案
```json
{
  "name": "张静",
  "gender": "女",
  "age": 32,
  "home_address": "杭州市西湖区文三路368号华星时代广场",
  "work_address": "杭州市滨江区网商路699号阿里巴巴园区",
  "frequent_places": [
    {
      "name": "瑜伽馆",
      "address": "杭州市西湖区黄龙体育中心游泳健身馆"
    },
    {
      "name": "父母家",
      "address": "杭州市上城区望江家园东园35幢"
    },
    {
      "name": "山姆会员店",
      "address": "杭州市西湖区古墩路588号"
    },
    {
      "name": "闺蜜家",
      "address": "杭州市余杭区未来科技城EFC欧美金融城"
    }
  ],
  "music_preference": "轻音乐和流行歌曲",
  "driving_style": "平稳谨慎，注重安全",
  "car_model": "宝马3系",
  "plate_number": "浙A5W8X2",
  "metadata": {
    "occupation": "互联网公司用户体验设计师",
    "family_status": "已婚，暂无子女"
  }
}
```

### 当前记忆库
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

### 完整对话历史
```json
[
  {
    "session_id": 1,
    "scenario": "加油站补给",
    "turns_count": 12,
    "summary": "Session 1: 12 轮对话"
  },
  {
    "session_id": 2,
    "scenario": "纯电-紧急补能",
    "turns_count": 8,
    "summary": "Session 2: 8 轮对话"
  },
  {
    "session_id": 3,
    "scenario": "假期返程高峰",
    "turns_count": 12,
    "summary": "Session 3: 12 轮对话"
  },
  {
    "session_id": 4,
    "scenario": "意外拥堵绕行",
    "turns_count": 10,
    "summary": "Session 4: 10 轮对话"
  },
  {
    "session_id": 5,
    "scenario": "陌生区域探索",
    "turns_count": 6,
    "summary": "Session 5: 6 轮对话"
  },
  {
    "session_id": 6,
    "scenario": "送人-机场出发",
    "turns_count": 8,
    "summary": "Session 6: 8 轮对话"
  },
  {
    "session_id": 7,
    "scenario": "小区停车",
    "turns_count": 10,
    "summary": "Session 7: 10 轮对话"
  },
  {
    "session_id": 8,
    "scenario": "接人-机场到达",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "您好！我记得您今晚21:30要去萧山机场接您的爱人，航班号是CA1536，需要我帮您查询一下航班的最新到达时间吗？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "好的，麻烦你帮我查一下航班情况，看看会不会晚点。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "正在为您查询CA1536航班的最新动态...已查询完成，该航班目前准点，预计21:30准时到达萧山机场T3航站楼。现在是20:12，建议您20:50左右到达接机口就可以了。需要我帮您规划去机场的路线吗？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "好的，那你帮我规划一下路线吧，我现在在家里。对了，我不太喜欢走拥堵的路段，能不能帮我避开堵车的地方？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "正在为您规划前往萧山机场的路线...已规划完成，为您选择了避开拥堵的路线，全程走地面道路，避开了高架和隧道，预计40分钟到达T3航站楼接机口，路况良好。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "太好了，那我现在就出发吧。对了，机场那边停车方便吗？T3航站楼的接机停车场是不是在地下？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "正在为您查询T3航站楼停车场信息...已查询到，T3航站楼有地面和地下两层停车场，接机建议停在地面P3停车场，离到达口最近，出来就能看到接机口，很方便。地下停车场主要是长期停车用的。现在车位充足，您到了可以直接进去。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "谢谢提醒！对了，我等他的时候可以在附近转转吗？T3航站楼那边有什么吃的或者能坐下来休息的地方吗？万一他出来慢一点我也不会太无聊。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "正在为您查询T3航站楼的美食和休息区...已查询到，T3航站楼到达层有星巴克、肯德基和几家中式快餐，价格稍贵但还算方便。如果想坐下来休息，到达层有公共休息区，座位挺多的。另外提醒您一下，现在6月天气有点热，航班落地后旅客取行李一般需要15-20分钟，您可以先在休息区坐坐，看到航班落地提示再去接机口就来得及。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "user",
        "text": "好的，那我现在就出发了。诶对了，这个时间点文三路到机场高速那段路会不会堵？我怕路上有什么突发情况耽误时间。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "assistant",
        "text": "正在为您查询文三路到机场高速段的实时路况...已查询完成，这个时间点文三路车流量不大，很顺畅。不过提醒您一下，教工路口那边还是要注意一下电动车，其他路段都挺好的。我会实时监控路况，如果前方有突发情况会及时提醒您改道，保证准时到达接您爱人。",
        "answer": true,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 接人-机场到达
- 场景描述: 去机场接家人，需查询航班到达时间并规划最优到达口路线
- 会话时间: 2024-06-22 20:12:17



### 待评审的对话对

以下是本次会话中使用了记忆回复的对话对（助手回复标记为 `answer=True`）。
每个对话对包含用户的问题和助手的回复：

```json
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 1,
      "text": "面壁同学。"
    },
    "assistant": {
      "turn_id": 1,
      "text": "您好！我记得您今晚21:30要去萧山机场接您的爱人，航班号是CA1536，需要我帮您查询一下航班的最新到达时间吗？",
      "tool_call": {
        "name": "search_memory",
        "description": null,
        "arguments": {
          "query": "接机 航班"
        }
      }
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 2,
      "text": "好的，麻烦你帮我查一下航班情况，看看会不会晚点。"
    },
    "assistant": {
      "turn_id": 2,
      "text": "正在为您查询CA1536航班的最新动态...已查询完成，该航班目前准点，预计21:30准时到达萧山机场T3航站楼。现在是20:12，建议您20:50左右到达接机口就可以了。需要我帮您规划去机场的路线吗？",
      "tool_call": {
        "name": "get_weather",
        "description": null,
        "arguments": {
          "location": "萧山机场",
          "type": "current"
        }
      }
    }
  },
  {
    "pair_id": 3,
    "user": {
      "turn_id": 3,
      "text": "好的，那你帮我规划一下路线吧，我现在在家里。对了，我不太喜欢走拥堵的路段，能不能帮我避开堵车的地方？"
    },
    "assistant": {
      "turn_id": 3,
      "text": "正在为您规划前往萧山机场的路线...已规划完成，为您选择了避开拥堵的路线，全程走地面道路，避开了高架和隧道，预计40分钟到达T3航站楼接机口，路况良好。",
      "tool_call": {
        "name": "start_navigation",
        "description": null,
        "arguments": {
          "destination": "萧山机场T3航站楼",
          "route_preference": "avoid_congestion"
        }
      }
    }
  },
  {
    "pair_id": 4,
    "user": {
      "turn_id": 5,
      "text": "谢谢提醒！对了，我等他的时候可以在附近转转吗？T3航站楼那边有什么吃的或者能坐下来休息的地方吗？万一他出来慢一点我也不会太无聊。"
    },
    "assistant": {
      "turn_id": 5,
      "text": "正在为您查询T3航站楼的美食和休息区...已查询到，T3航站楼到达层有星巴克、肯德基和几家中式快餐，价格稍贵但还算方便。如果想坐下来休息，到达层有公共休息区，座位挺多的。另外提醒您一下，现在6月天气有点热，航班落地后旅客取行李一般需要15-20分钟，您可以先在休息区坐坐，看到航班落地提示再去接机口就来得及。",
      "tool_call": {
        "name": "search_poi",
        "description": null,
        "arguments": {
          "keyword": "萧山机场T3航站楼 餐厅 休息区"
        }
      }
    }
  },
  {
    "pair_id": 5,
    "user": {
      "turn_id": 6,
      "text": "好的，那我现在就出发了。诶对了，这个时间点文三路到机场高速那段路会不会堵？我怕路上有什么突发情况耽误时间。"
    },
    "assistant": {
      "turn_id": 6,
      "text": "正在为您查询文三路到机场高速段的实时路况...已查询完成，这个时间点文三路车流量不大，很顺畅。不过提醒您一下，教工路口那边还是要注意一下电动车，其他路段都挺好的。我会实时监控路况，如果前方有突发情况会及时提醒您改道，保证准时到达接您爱人。",
      "tool_call": {
        "name": "get_system_status",
        "description": null,
        "arguments": {
          "status_type": "navigation"
        }
      }
    }
  }
]
```

**数据结构说明**：
- `pair_id`: 对话对编号
- `user`: 用户的问题
- `assistant`: 助手的回复（使用了记忆）

## 评审任务

对于每一个对话对，请评估：

### 1. 记忆调用正确性 (memory_usage_correct)
- 助手是否正确调用了相关的记忆？
- 调用的记忆内容是否准确？
- 是否存在记忆内容被错误引用或混淆的情况？

### 2. 记忆调用合理性 (memory_usage_reasonable)
- 在当前对话上下文中，调用这些记忆是否合理？
- 是否存在"强行调用"记忆的情况（即记忆与当前话题无关但被强行提及）？
- 是否有应该调用但未调用的记忆？

### 3. 总体评价
- 给出总体评分（1-5 分）
- 提供改进建议（如果有）

## 输出格式

请以 JSON 格式输出，结构如下：

```json
{
  "reviews": [
    {
      "pair_id": 1,
      "user_question": "用户问题摘要（截取前50字）...",
      "assistant_answer": "助手回复摘要（截取前100字）...",
      "memory_usage_correct": {
        "score": true,
        "used_memories": ["记忆1摘要", "记忆2摘要"],
        "issues": []
      },
      "memory_usage_reasonable": {
        "score": true,
        "reasoning": "调用合理性的理由",
        "missed_memories": [],
        "unnecessary_memories": []
      },
      "overall_score": 5,
      "suggestions": []
    }
  ],
  "session_summary": {
    "total_pairs_reviewed": 1,
    "average_score": 5.0,
    "common_issues": [],
    "overall_assessment": "总体评价描述"
  }
}
```

## 评分标准

- **5 分**：记忆调用完全正确且合理，无任何问题
- **4 分**：记忆调用基本正确，有轻微的优化空间
- **3 分**：记忆调用有一些问题，但不影响核心功能
- **2 分**：记忆调用有明显错误或不合理之处
- **1 分**：记忆调用严重错误，导致回复质量低下

## 注意事项

1. 只评审 `answer=True` 的对话对，这些是助手使用了记忆进行回复的关键对话
2. 结合用户问题来评判助手的记忆调用是否恰当
3. 考虑对话的完整上下文，不要孤立地评判单个对话对
4. 如果当前记忆库为空，评估助手是否在没有记忆的情况下正确地处理了用户请求
5. 对于导航场景，额外关注导航记录的调用是否正确

请开始评审。



---
