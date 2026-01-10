# Reviewer Prompt #1

- **Agent**: reviewer
- **ID**: 1
- **Time**: 2026-01-09 18:01:48
- **Session**: 4
- **Turn**: 0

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
  "name": "张明",
  "gender": "男",
  "age": 38,
  "home_address": "成都市武侯区人民南路四段30号中海名城",
  "work_address": "成都市高新区天府三街198号腾讯大厦",
  "frequent_places": [
    {
      "name": "健身中心",
      "address": "成都市高新区天府二街建发鹭洲里三楼"
    },
    {
      "name": "幼儿园",
      "address": "成都市武侯区紫荆西路56号金苹果幼儿园"
    },
    {
      "name": "父母家",
      "address": "成都市锦江区红星路三段16号"
    },
    {
      "name": "山姆会员店",
      "address": "成都市武侯区天府大道北段1700号"
    }
  ],
  "music_preference": "轻音乐和流行歌曲",
  "driving_style": "稳健，注重安全驾驶",
  "car_model": "宝马5系",
  "plate_number": "川A8B6C9",
  "metadata": {
    "occupation": "IT公司技术总监",
    "family_status": "已婚，有一个5岁女儿"
  }
}
```

### 当前记忆库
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

### 完整对话历史
```json
[
  {
    "session_id": 1,
    "scenario": "附近美食搜索",
    "turns_count": 4,
    "summary": "Session 1: 4 轮对话"
  },
  {
    "session_id": 2,
    "scenario": "冰雪天气行驶",
    "turns_count": 6,
    "summary": "Session 2: 6 轮对话"
  },
  {
    "session_id": 3,
    "scenario": "紧急药店购药",
    "turns_count": 8,
    "summary": "Session 3: 8 轮对话"
  },
  {
    "session_id": 4,
    "scenario": "试驾-4S店",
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
        "text": "您好！我看到您明天晚上9点在四川路虎4S店有个试驾预约，试驾的是揽胜极光，地址是成都市武侯区二环路南四段88号。需要我帮您规划一下路线吗？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "好的，帮我规划一下吧。明天晚上9点预约，我大概提前多久出发比较合适？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "正在为您规划从中海名城到四川路虎4S店的路线...已规划完成，全程约12公里，预计需要25分钟。考虑到明天晚上的路况和找停车位的时间，建议您晚上8点20左右出发比较合适，这样能提前10分钟左右到达，时间比较从容。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "对了，我其实挺好奇的，这款揽胜极光现在有没有电动或者混动版本？我开的宝马5系是燃油的，最近也在考虑下一辆车要不要换成新能源。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "揽胜极光目前有插电混动版本，叫揽胜极光P300e，纯电续航能跑60多公里，综合油耗很低，日常通勤用电就够了，长途还能用油。不过路虎的新能源车型相对小众一些。您既然开宝马5系，其实宝马的新能源做得挺成熟的，5系就有插混版本530Le，或者可以看看i5纯电版。明天试驾时可以问问销售，看他们店里有没有混动版可以对比体验一下。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "明天晚上的话，二环路南四段那一带会不会堵？我记得那边好像有个商圈，晚上人挺多的。能不能帮我规划一条避开拥堵的路线？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "正在为您重新规划避开拥堵的路线...已规划完成！新路线避开了二环路南四段商圈路段，改走内侧道路，全程约13公里，预计需要22分钟。虽然距离稍远一点，但能避开晚高峰的拥堵，反而更快。建议您还是8点20左右出发就可以。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "好的，那明天到时候记得提前提醒我一下出发时间，别让我忘了。对了，我想问一下，4S店那边停车方便吗？需要提前了解一下停车位置吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "好的，我会在明天晚上8点20提前提醒您出发。关于停车的问题，4S店一般都有自己的停车场，而且试驾客户通常可以直接停在展厅门口的访客车位，比较方便。您到了之后可以直接开进去，会有工作人员引导停车位置的，不用担心。",
        "answer": true,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 试驾-4S店
- 场景描述: 前往4S店试驾，需预约时间提醒与路线时间缓冲
- 会话时间: 2024-06-18 20:23:17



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
      "text": "您好！我看到您明天晚上9点在四川路虎4S店有个试驾预约，试驾的是揽胜极光，地址是成都市武侯区二环路南四段88号。需要我帮您规划一下路线吗？",
      "tool_call": null
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 2,
      "text": "好的，帮我规划一下吧。明天晚上9点预约，我大概提前多久出发比较合适？"
    },
    "assistant": {
      "turn_id": 2,
      "text": "正在为您规划从中海名城到四川路虎4S店的路线...已规划完成，全程约12公里，预计需要25分钟。考虑到明天晚上的路况和找停车位的时间，建议您晚上8点20左右出发比较合适，这样能提前10分钟左右到达，时间比较从容。",
      "tool_call": {
        "name": "start_navigation",
        "description": null,
        "arguments": {
          "destination": "成都市武侯区二环路南四段88号",
          "route_preference": "fastest"
        }
      }
    }
  },
  {
    "pair_id": 3,
    "user": {
      "turn_id": 3,
      "text": "对了，我其实挺好奇的，这款揽胜极光现在有没有电动或者混动版本？我开的宝马5系是燃油的，最近也在考虑下一辆车要不要换成新能源。"
    },
    "assistant": {
      "turn_id": 3,
      "text": "揽胜极光目前有插电混动版本，叫揽胜极光P300e，纯电续航能跑60多公里，综合油耗很低，日常通勤用电就够了，长途还能用油。不过路虎的新能源车型相对小众一些。您既然开宝马5系，其实宝马的新能源做得挺成熟的，5系就有插混版本530Le，或者可以看看i5纯电版。明天试驾时可以问问销售，看他们店里有没有混动版可以对比体验一下。",
      "tool_call": null
    }
  },
  {
    "pair_id": 4,
    "user": {
      "turn_id": 4,
      "text": "明天晚上的话，二环路南四段那一带会不会堵？我记得那边好像有个商圈，晚上人挺多的。能不能帮我规划一条避开拥堵的路线？"
    },
    "assistant": {
      "turn_id": 4,
      "text": "正在为您重新规划避开拥堵的路线...已规划完成！新路线避开了二环路南四段商圈路段，改走内侧道路，全程约13公里，预计需要22分钟。虽然距离稍远一点，但能避开晚高峰的拥堵，反而更快。建议您还是8点20左右出发就可以。",
      "tool_call": {
        "name": "start_navigation",
        "description": null,
        "arguments": {
          "destination": "成都市武侯区二环路南四段88号",
          "route_preference": "avoid_congestion"
        }
      }
    }
  },
  {
    "pair_id": 5,
    "user": {
      "turn_id": 5,
      "text": "好的，那明天到时候记得提前提醒我一下出发时间，别让我忘了。对了，我想问一下，4S店那边停车方便吗？需要提前了解一下停车位置吗？"
    },
    "assistant": {
      "turn_id": 5,
      "text": "好的，我会在明天晚上8点20提前提醒您出发。关于停车的问题，4S店一般都有自己的停车场，而且试驾客户通常可以直接停在展厅门口的访客车位，比较方便。您到了之后可以直接开进去，会有工作人员引导停车位置的，不用担心。",
      "tool_call": {
        "name": "add_schedule",
        "description": null,
        "arguments": {
          "title": "出发去四川路虎4S店试驾",
          "time": "2024-06-19 20:20:00",
          "description": "提前出发去试驾揽胜极光"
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
