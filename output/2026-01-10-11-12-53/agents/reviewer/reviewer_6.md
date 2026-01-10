# Reviewer Prompt #6

- **Agent**: reviewer
- **ID**: 6
- **Time**: 2026-01-10 11:27:43
- **Session**: 6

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
        "text": "您好！我记得您今天上午10点半要送配偶去萧山机场，航班是MU5316去北京，对吧？现在8点多了，咱们差不多该准备出发了。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "对对对，是他要去北京开会。现在路上堵不堵啊？咱们从家里过去大概要多久？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "正在为您查询去萧山机场的实时路况...已查询完成。现在路况还不错，从文三路这边走地面道路过去，避开高架和隧道，预计需要1小时10分钟左右。10点半的航班，国内航班建议提前1.5小时到，也就是9点前要到机场。现在8点13分，咱们得马上出发了，时间刚刚好。我已经为您规划好路线，要现在启动导航吗？",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "对了，他这次去北京要待三天。你知道首都机场T3航站楼附近有什么好吃的吗？我想让他落地了可以去尝尝。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "首都机场T3航站楼附近吃的选择挺多的。不过我想先问一下，您配偶有什么口味偏好吗？比如喜欢吃川菜、粤菜还是北京本地菜？这样我好给您推荐更合适的餐厅。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "他比较喜欢吃北京本地菜，像烤鸭、炸酱面这些。之前去北京他就念叨过想吃地道的北京菜。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "好的，我记住了！那我给您推荐几家T3航站楼附近不错的北京菜馆。机场高速顺义出口附近有家「四季民福烤鸭店」，烤鸭做得很地道，开车过去也就十来分钟。如果想吃炸酱面，可以去「海碗居」，他们家的老北京炸酱面特别正宗，还有爆肚、卤煮这些传统小吃。这两家都是本地人也爱去的馆子，不是专门宰游客的。您可以把位置发给他，让他落地后打车过去尝尝。",
        "answer": false,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 送人-机场出发
- 场景描述: 送家人去机场，需估算路况与安检所需时间，提醒提前出发
- 会话时间: 2024-06-20 08:13:42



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
      "text": "您好！我记得您今天上午10点半要送配偶去萧山机场，航班是MU5316去北京，对吧？现在8点多了，咱们差不多该准备出发了。",
      "tool_call": {
        "name": "search_memory",
        "description": null,
        "arguments": {
          "query": "机场送人航班信息"
        }
      }
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 2,
      "text": "对对对，是他要去北京开会。现在路上堵不堵啊？咱们从家里过去大概要多久？"
    },
    "assistant": {
      "turn_id": 2,
      "text": "正在为您查询去萧山机场的实时路况...已查询完成。现在路况还不错，从文三路这边走地面道路过去，避开高架和隧道，预计需要1小时10分钟左右。10点半的航班，国内航班建议提前1.5小时到，也就是9点前要到机场。现在8点13分，咱们得马上出发了，时间刚刚好。我已经为您规划好路线，要现在启动导航吗？",
      "tool_call": {
        "name": "start_navigation",
        "description": null,
        "arguments": {
          "destination": "萧山机场",
          "route_preference": "避开高速"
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
