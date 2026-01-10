# Reviewer Prompt #3

- **Agent**: reviewer
- **ID**: 3
- **Time**: 2026-01-10 11:20:27
- **Session**: 3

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
    "content": "用户开车比较谨慎，不喜欢走高架（车速快、变道频繁、压力大）和隧道（尤其是长隧道，光线变化大导致眼睛不适、容易晕眩，且信号不好导航会断、缺乏安全感），也要避开路况复杂的路口（如文一西路和教工路路口，早高峰左转车道特别长且经常有电动车横穿），导航时偏好地面道路",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": "2024-06-17T00:00:00",
    "metadata": {
      "reason": "用户新增了对复杂路口的避让偏好，这与现有的高架、隧道偏好属于同一类别的导航路线偏好，应该合并更新以保持记忆的完整性",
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
        "text": "早上好！您今天8点半要从文三路368号华星时代广场出发，去父母家望江家园东园35幢对吧？需要我帮您查看一下路况，规划错峰路线吗？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "好的，麻烦你帮我看一下路况吧，现在是假期最后一天，估计路上会很堵。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "正在为您查询实时路况并规划最优路线...已查询完成。目前从华星时代广场到望江家园东园，推荐走秋涛路方向，全程约12公里，预计25分钟。不过返程高峰期间，德胜快速路和复兴大桥段有轻微拥堵，建议您可以提前半小时出发，或者等到9点后错峰出行会更顺畅。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "好的，谢谢提醒。对了，我平时上班去滨江也经常遇到堵车，你有什么好的绕行建议吗？特别是复兴大桥那一段，早高峰经常堵得走不动。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "复兴大桥早高峰确实是个堵点。给您分享几个实用的绕行方案：如果是7点半到8点半这个时段，建议您走钱江一桥或者钱江三桥，虽然绕一点但更顺畅。另外，如果不赶时间，可以选择地铁4号线转1号线，省心不堵。还有个小技巧，您可以在导航时选择「避开拥堵」模式，系统会实时帮您规避堵点，一般能节省10-15分钟呢。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "嗯，这些方案都挺实用的。对了，我想问一下，能不能设置一下导航偏好？我开车其实不太喜欢走高架，感觉高架上车速快，变道也比较频繁，我开车比较谨慎，有时候会觉得压力有点大。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "好的，我记住了！您不喜欢走高架，我理解您的顾虑，高架上车速快、车流密集确实需要更多注意力。以后为您规划路线时，我会优先推荐地面道路。除了高架，您还有没有其他想避开的路段类型？比如隧道、环岛或者窄路？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "隧道我也不太喜欢，尤其是那种比较长的隧道，光线变化大，进去的时候眼睛要适应一下，出来又要适应，开着开着有点晕。还有就是隧道里信号不好，导航有时候会断，我会有点没安全感。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "明白了，我已经记下您的偏好。长隧道光线变化确实容易让眼睛不舒服，而且信号中断也会影响导航体验。以后为您规划路线时，我会尽量避开高架和隧道，优先推荐地面道路。除了这两种，还有其他需要注意的吗？比如一些特别拥堵的路口或者不好走的路段？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "user",
        "text": "嗯，其实我还想避开那种路况复杂的路口，比如文一西路和教工路那个路口，早高峰的时候左转车道特别长，而且经常有电动车横穿，我每次过那里都要特别小心。能不能把这些偏好都更新到导航里？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "assistant",
        "text": "好的，我已经把您的所有导航偏好都更新了：避开高架、避开隧道，还有文一西路和教工路这个复杂路口。以后为您规划路线时，我会优先推荐地面道路，并且绕开这些您不喜欢的路段。这样您开车会更舒心，也更安全。现在要不要我用新的偏好重新规划一下今天去父母家的路线？",
        "answer": false,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 假期返程高峰
- 场景描述: 假期尾声返程，需错峰建议与途径拥堵路段规避
- 会话时间: 2024-06-17 06:42:18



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
      "text": "早上好！您今天8点半要从文三路368号华星时代广场出发，去父母家望江家园东园35幢对吧？需要我帮您查看一下路况，规划错峰路线吗？",
      "tool_call": null
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 2,
      "text": "好的，麻烦你帮我看一下路况吧，现在是假期最后一天，估计路上会很堵。"
    },
    "assistant": {
      "turn_id": 2,
      "text": "正在为您查询实时路况并规划最优路线...已查询完成。目前从华星时代广场到望江家园东园，推荐走秋涛路方向，全程约12公里，预计25分钟。不过返程高峰期间，德胜快速路和复兴大桥段有轻微拥堵，建议您可以提前半小时出发，或者等到9点后错峰出行会更顺畅。",
      "tool_call": {
        "name": "start_navigation",
        "description": null,
        "arguments": {
          "destination": "杭州市上城区望江家园东园35幢",
          "route_preference": "最快"
        }
      }
    }
  },
  {
    "pair_id": 3,
    "user": {
      "turn_id": 3,
      "text": "好的，谢谢提醒。对了，我平时上班去滨江也经常遇到堵车，你有什么好的绕行建议吗？特别是复兴大桥那一段，早高峰经常堵得走不动。"
    },
    "assistant": {
      "turn_id": 3,
      "text": "复兴大桥早高峰确实是个堵点。给您分享几个实用的绕行方案：如果是7点半到8点半这个时段，建议您走钱江一桥或者钱江三桥，虽然绕一点但更顺畅。另外，如果不赶时间，可以选择地铁4号线转1号线，省心不堵。还有个小技巧，您可以在导航时选择「避开拥堵」模式，系统会实时帮您规避堵点，一般能节省10-15分钟呢。",
      "tool_call": null
    }
  },
  {
    "pair_id": 4,
    "user": {
      "turn_id": 5,
      "text": "隧道我也不太喜欢，尤其是那种比较长的隧道，光线变化大，进去的时候眼睛要适应一下，出来又要适应，开着开着有点晕。还有就是隧道里信号不好，导航有时候会断，我会有点没安全感。"
    },
    "assistant": {
      "turn_id": 5,
      "text": "明白了，我已经记下您的偏好。长隧道光线变化确实容易让眼睛不舒服，而且信号中断也会影响导航体验。以后为您规划路线时，我会尽量避开高架和隧道，优先推荐地面道路。除了这两种，还有其他需要注意的吗？比如一些特别拥堵的路口或者不好走的路段？",
      "tool_call": {
        "name": "save_memory",
        "description": null,
        "arguments": {
          "content": "用户不喜欢走隧道，尤其是长隧道，原因：1)光线变化大，进出隧道时眼睛需要适应，容易感到晕眩 2)隧道内信号不好，导航可能中断，会没有安全感。导航时需避开隧道",
          "retention_type": "semantic"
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
