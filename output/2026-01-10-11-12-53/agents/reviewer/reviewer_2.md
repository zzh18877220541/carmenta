# Reviewer Prompt #2

- **Agent**: reviewer
- **ID**: 2
- **Time**: 2026-01-10 11:17:24
- **Session**: 2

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
    "content": "用户上班路上喜欢听轻松舒缓的音乐，偏好纯音乐和轻柔的流行歌，喜欢抒情的慢歌，早高峰开车时需要既不犯困又能保持心情平和的音乐；充电等待时也喜欢听轻松舒缓的音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户在充电等待场景下也表达了对轻松音乐的偏好，这补充了现有音乐偏好记忆，使其覆盖更多使用场景",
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
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，电量怎么只剩这么点了？附近有充电桩吗？我得赶紧充上电。对了，明天早上8点半我要从家里出发去父母家，地址是杭州市上城区望江家园东园35幢，到时候提醒我提前充好电，别再像今天这样。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "好的，我来帮您查找附近的充电桩。不过我需要先确认一下，您现在的位置在哪里呢？还有您家的具体地址是？这样我才能精准地为您找到最近的充电桩，也能为明天去父母家的行程设置充电提醒。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "我现在在滨江区网商路附近，就是公司这边。家的地址是西湖区文三路368号华星时代广场。你先帮我找找附近能快充的桩吧，我这电量确实有点急。对了，明天早上8点半我要从家里，就是文三路368号华星时代广场那边出发，去父母家，地址是上城区望江家园东园35幢，你到时候提前提醒我充好电再出门。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "好的，我已经为您设置了明天早上7点半的充电提醒，确保您8点半从文三路368号出发去望江家园东园35幢时有足够的电量。现在正在为您查找滨江区网商路附近的快充桩...已找到，最近的是网商路地铁站旁的国家电网充电站，距离您约800米，有6个空闲的直流快充桩，充电功率120kW。我现在帮您导航过去吗？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "好，那就导航去网商路地铁站那个充电站吧，麻烦帮我规划一下最快的路线，我得赶紧把电充上。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "好的，正在为您规划去网商路地铁站充电站的最快路线...已规划完成，全程约2.3公里，预计5分钟到达，目前路况畅通。现在就出发，很快就能充上电了。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "面壁同学，能帮我放点音乐吗？充电要等一会儿，来点轻松的歌听听吧。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "好的，正在为您播放轻松舒缓的音乐...已为您打开驾驶场景歌单，现在播放的是抒情慢歌，让您在充电等待时放松一下心情。",
        "answer": true,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 纯电-紧急补能
- 场景描述: 电量告急，需快速匹配可用直流快充桩并导航
- 会话时间: 2024-06-16 08:27:18



### 待评审的对话对

以下是本次会话中使用了记忆回复的对话对（助手回复标记为 `answer=True`）。
每个对话对包含用户的问题和助手的回复：

```json
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 2,
      "text": "我现在在滨江区网商路附近，就是公司这边。家的地址是西湖区文三路368号华星时代广场。你先帮我找找附近能快充的桩吧，我这电量确实有点急。对了，明天早上8点半我要从家里，就是文三路368号华星时代广场那边出发，去父母家，地址是上城区望江家园东园35幢，你到时候提前提醒我充好电再出门。"
    },
    "assistant": {
      "turn_id": 2,
      "text": "好的，我已经为您设置了明天早上7点半的充电提醒，确保您8点半从文三路368号出发去望江家园东园35幢时有足够的电量。现在正在为您查找滨江区网商路附近的快充桩...已找到，最近的是网商路地铁站旁的国家电网充电站，距离您约800米，有6个空闲的直流快充桩，充电功率120kW。我现在帮您导航过去吗？",
      "tool_call": {
        "name": "add_schedule",
        "description": null,
        "arguments": {
          "title": "去父母家前充电提醒",
          "schedule_time": "2024-06-17 07:30:00",
          "description": "明天早上8点半从家（西湖区文三路368号华星时代广场）出发去父母家（上城区望江家园东园35幢），请提前充好电"
        }
      }
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 4,
      "text": "面壁同学，能帮我放点音乐吗？充电要等一会儿，来点轻松的歌听听吧。"
    },
    "assistant": {
      "turn_id": 4,
      "text": "好的，正在为您播放轻松舒缓的音乐...已为您打开驾驶场景歌单，现在播放的是抒情慢歌，让您在充电等待时放松一下心情。",
      "tool_call": {
        "name": "music_play",
        "description": null,
        "arguments": {
          "genre": "轻松舒缓",
          "scene": "驾驶场景"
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
