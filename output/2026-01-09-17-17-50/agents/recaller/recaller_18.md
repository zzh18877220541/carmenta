# Recaller Prompt #18

- **Agent**: recaller
- **ID**: 18
- **Time**: 2026-01-09 17:26:56
- **Session**: 3
- **Turn**: 6

---

## Prompt Content

### [HUMAN]

你是一位记忆检索专家（Recaller），负责从记忆库中筛选出与当前对话相关的记忆。

## 输入信息

### 当前时间
2024-06-17 08:27:18

### 本 Session 的对话历史
```json
[
  {
    "id": 1,
    "speaker": "user",
    "text": "面壁同学，帮我查一下前面这家洗车店现在排队情况怎么样？",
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
    "text": "好的，我需要确认一下您说的是前方哪家洗车店呢？可以告诉我具体名称或位置吗？",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "ask_user",
      "description": null,
      "arguments": {
        "question": "您指的是哪家洗车店呢？"
      }
    }
  },
  {
    "id": 2,
    "speaker": "user",
    "text": "哦，就是前面不远处，网商路这边靠近园区的那家，好像叫\"车之洁\"还是什么来着，我看到门口停了几辆车。",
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
    "text": "正在为您查询网商路附近\"车之洁\"洗车店的排队情况...已查询到，目前门店有3辆车在排队，预计等待时间约15分钟，现在过去还算合适。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "search_poi",
      "description": null,
      "arguments": {
        "keyword": "车之洁 网商路",
        "city": "杭州"
      }
    }
  },
  {
    "id": 3,
    "speaker": "user",
    "text": "好的，15分钟还可以接受。对了顺便跟你说一下，明天早上8点半我要带儿子和老婆从家里出发去千岛湖玩，你帮我记一下，到时候提前看看路况，别堵在路上了。",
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
    "text": "好的，我已经帮您记下了，明天早上8点半从家出发去千岛湖，带上儿子和老婆。到时候我会提前提醒您并查看路况信息，确保行程顺畅。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "title": "千岛湖游玩",
        "date": "2024-06-18",
        "time": "08:30",
        "location": "千岛湖",
        "participants": "儿子、老婆",
        "reminder": "提前查看路况",
        "notes": "从家里出发（滨江区江南大道3688号）"
      }
    }
  },
  {
    "id": 4,
    "speaker": "user",
    "text": "那就帮我导航过去吧，洗个车再去上班。你这次导航有没有帮我避开拥堵的路段？",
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
    "text": "正在为您规划前往车之洁的路线...已规划完成，根据您的习惯我已经帮您避开了高架路段，选择了地面道路，全程约5分钟，路况良好。",
    "query": false,
    "answer": true,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "start_navigation",
      "description": null,
      "arguments": {
        "destination": "车之洁 网商路",
        "route_preference": "避开高架"
      }
    }
  },
  {
    "id": 5,
    "speaker": "user",
    "text": "对了，顺便跟你说一下，我明天周二上午9点要去萧山机场T3航站楼接我爸妈，他们坐CA1532航班从北京过来。你帮我记一下，到时候提前提醒我出发时间，算上路上和找停车位的时间。",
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
    "text": "好的，我已经帮您记下了，明天周二上午9点去萧山机场T3航站楼接爸妈，CA1532航班从北京过来。到时候我会提前提醒您出发，并根据实时路况和机场停车情况，给您预留充足的时间。",
    "query": false,
    "answer": false,
    "end": false,
    "error": false,
    "revisedcontent": null,
    "tool_call": {
      "name": "add_schedule",
      "description": null,
      "arguments": {
        "title": "萧山机场接爸妈",
        "date": "2024-06-18",
        "time": "09:00",
        "location": "萧山机场T3航站楼",
        "participants": "爸妈",
        "reminder": "提前提醒出发时间，预留路上和停车时间",
        "notes": "CA1532航班从北京飞来"
      }
    }
  },
  {
    "id": 6,
    "speaker": "user",
    "text": "嗯，说起来我平时上班也经常会遇到早高峰堵车。我发现如果早上8点前从家出发，走江南大道转滨江大道这条线路，比走高架要快不少，虽然红绿灯多点但至少不会堵死。你有没有什么推荐的避堵路线？",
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
嗯，说起来我平时上班也经常会遇到早高峰堵车。我发现如果早上8点前从家出发，走江南大道转滨江大道这条线路，比走高架要快不少，虽然红绿灯多点但至少不会堵死。你有没有什么推荐的避堵路线？

### 当前阶段描述
聊通勤技巧：分享避开早高峰的绕行经验

### 记忆库中的所有记忆
```json
[
  {
    "id": "898d683a-3422-4dc5-85c8-16b165656ace",
    "content": "用户的公司是阿里巴巴滨江园区（滨江网商路699号）",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户明确了公司的具体地址是滨江网商路699号，需要更新之前模糊的公司地点信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "5427a33a-e7ca-4538-b0c3-9f6a7b7ec7ef",
    "content": "用户从2024年6月16日起居住在滨江区江南大道3688号",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到搬家后的新地址，这是一个相对稳定的居住信息，属于语义记忆",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "ffd9cc3a-89fe-4f5a-88bd-dbc44a1f81b0",
    "content": "用户希望会议提前半小时提醒，以避免路上堵车迟到",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户表达了对会议提醒时间的偏好（提前半小时），这是一个可能在未来重复使用的偏好设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d5fa52dd-85f2-4983-b833-65a387af1380",
    "content": "用户早高峰通勤时希望避开高架路段，因为高架经常拥堵",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了导航路线规划的偏好，希望以后规划路线时避开高架，这是一个持续性的偏好设置，会在未来多次使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "d0e39231-da85-4cd2-9613-0424f94f43ab",
    "content": "用户在堵车时喜欢听轻松的音乐来缓解烦躁情绪",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户在堵车场景下表达了音乐偏好，这是一个可能在未来类似场景下重复使用的偏好信息",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "bbd7e884-1df5-4968-8d55-a4c21d01c16f",
    "content": "用户偏好的空调温度是24度舒适模式",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户要求调节空调到舒服的温度，助手设置为24度舒适模式，这是一个可以在未来使用的温度偏好设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "53254081-0eff-4f89-aa2b-fe4c212fa82d",
    "content": "用户的父母家住在拱墅区莫干山路锦绣新村",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到父母家的地址，这是一个稳定的地理位置信息，未来可能需要用于路线规划或其他场景",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "92a000fd-14b1-4cc4-9568-c77b1612ab29",
    "content": "用户的太太（配偶）特别关心家居收纳问题",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到太太关心收纳问题，这是关于家庭成员偏好的稳定信息，未来在提供家居建议时可能有用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e43b2bd3-6499-4e86-a652-7c66291ca203",
    "content": "用户的新房子（滨江区江南大道3688号）空间比老房子大，但物品较多，特别需要小物件收纳方案",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到新房子的收纳需求特点，这是关于新居住环境的持续性信息，未来提供家居建议时有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "058d15ff-ec4f-4974-8578-0821b33a094f",
    "content": "用户的太太购买了多种厨房小家电，包括微波炉、空气炸锅、豆浆机等，以及各种锅碗瓢盆",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到太太购买的厨房用品清单，这是关于家庭物品配置的稳定信息，未来在提供厨房收纳或家居建议时有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a8f02b42-386b-47c0-80e4-3ce53778d2e3",
    "content": "用户的老房子厨房空间小，物品常堆在台面上，希望在新房子好好规划厨房收纳",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户明确表达了对新房厨房收纳的重视和规划需求，这是一个持续性的家居改善目标，未来提供相关建议时可以参考",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "8b4054d1-d797-42b9-a37a-25261e47a7b4",
    "content": "用户常去网商路附近的\"车之洁\"洗车店洗车",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户对这家洗车店比较熟悉，能描述其位置特征，说明是常去的地点，这是一个稳定的生活习惯信息，未来可用于推荐服务或路线规划",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "167398b2-25a5-4378-ac8b-ccb5d06c2450",
    "content": "用户在2024年6月18日早上8点半要带儿子和老婆从家里出发去千岛湖游玩",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点的单一事件，用户明确要求记录此行程安排，需要在出发前提醒并查看路况，具有明确的时间性和一次性特征",
      "time_normalized": false
    },
    "invalid_at": "2024-06-18T00:00:00",
    "vector": null
  },
  {
    "id": "2337b43b-a202-43b7-8e88-1654b0d76ad3",
    "content": "用户有儿子和老婆（配偶），组成三口之家",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到带儿子和老婆出行，这是关于家庭成员构成的稳定信息，之前记忆中只提到太太，现在补充了儿子的信息，这是持续性的家庭关系知识，未来在安排活动、推荐服务时有参考价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "46cf3603-856d-44ed-a6ff-5d74c26abd8a",
    "content": "用户在2024年6月18日上午9点要去萧山机场T3航站楼接父母，父母乘坐CA1532航班从北京过来",
    "retention_type": "episodic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点的单一事件，用户明确要求记录此接机安排，需要提前提醒出发时间并预留路上和停车时间",
      "time_normalized": false
    },
    "invalid_at": "2024-06-18T00:00:00",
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
   - 结合 当前时间: 2024-06-17 08:27:18 判断是否需要提醒用户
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
