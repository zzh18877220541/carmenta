# Reviewer Prompt #2

- **Agent**: reviewer
- **ID**: 2
- **Time**: 2026-01-09 18:04:43
- **Session**: 5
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
  },
  {
    "id": "c0b213b1-b379-41b3-b4b0-bf6ab990fd85",
    "content": "用户车辆在2024年6月19日出现右前轮胎压偏低问题（1.8bar，标准值2.3bar）",
    "retention_type": "episodic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是发生在具体时间点的车辆故障事件，短期内可能需要跟进是否已维修处理，过期时间设定为一周后，届时问题应该已经解决",
      "time_normalized": false
    },
    "invalid_at": "2024-06-26T00:00:00",
    "vector": null
  },
  {
    "id": "e3031ddf-4dcb-4825-b084-8631e34770b7",
    "content": "用户的公司位于天府三街附近",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到'快到公司了'且当前位置在天府三街，这是关于用户工作地点的长期稳定信息，未来推荐周边服务、路线规划、通勤相关场景都可能用到",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "5ecb3eb0-8ab7-4eb2-9994-33f501e49796",
    "content": "用户平时开车不多，用车频率较低",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的用车习惯，属于长期稳定的行为特征，未来在推荐保养周期、车险方案、是否需要换车等场景可能需要参考",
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
    "turns_count": 10,
    "summary": "Session 4: 10 轮对话"
  },
  {
    "session_id": 5,
    "scenario": "车辆故障预警",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，我这仪表盘上胎压警示灯突然亮了，这是什么情况？严重吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "正在为您检测胎压状态...检测到右前轮胎压偏低，当前胎压为1.8bar，低于标准值2.3bar。这属于中等警告，建议您尽快找最近的维修点补气，暂时可以低速行驶，但不要上高速。需要我帮您搜索附近的维修点吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "好的，麻烦你帮我找一下附近的维修点吧。我现在在天府三街这边，快到公司了。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "正在为您搜索天府三街附近的维修点...已找到3家最近的维修点：1号车博士汽车服务中心距离您800米，天府三街288号；2号途虎养车工场店距离1.2公里，天府大道中段；3号米其林驰加距离1.5公里，益州大道。建议您去最近的车博士，营业中，大约3分钟车程。需要我为您导航过去吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "好，那就去最近的车博士吧，麻烦帮我导航过去。对了，现在这个路况怎么样？我这胎压低，想走好走一点的路。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "正在为您规划前往车博士的路线...已为您规划完成，考虑到您的胎压偏低，我已选择路况较好的路线。建议走天府三街直行，全程平坦少颠簸，距离800米，预计3分钟到达。当前路况良好，一路绿灯。温馨提示：请保持低速行驶，时速不要超过40公里。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "对了面壁同学，我平时开车也不算多，这车子保养方面有什么要特别注意的吗？像胎压这种问题能提前发现吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "您问得很好！平时用车确实要注意几点：胎压建议每个月自检一次，或者在车机上设置胎压监测提醒，像今天这种情况其实可以提前发现的。另外您说考虑换新能源车，那我也提醒一下，电动车保养比燃油车简单很多，不用换机油，但要注意电池保养——尽量避免长期满电或亏电停放，日常充到80%就够用，这样能延长电池寿命。还有就是冬天续航会打折扣，提前规划充电很重要。您现在这辆宝马5系，建议每5000公里做个常规保养，检查一下刹车油、防冻液这些。前面路口左转就快到车博士了。",
        "answer": true,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 车辆故障预警
- 场景描述: 行驶中胎压报警或故障灯亮起，需解读故障等级并寻找最近维修点
- 会话时间: 2024-06-19 08:27:43



### 待评审的对话对

以下是本次会话中使用了记忆回复的对话对（助手回复标记为 `answer=True`）。
每个对话对包含用户的问题和助手的回复：

```json
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 3,
      "text": "好，那就去最近的车博士吧，麻烦帮我导航过去。对了，现在这个路况怎么样？我这胎压低，想走好走一点的路。"
    },
    "assistant": {
      "turn_id": 3,
      "text": "正在为您规划前往车博士的路线...已为您规划完成，考虑到您的胎压偏低，我已选择路况较好的路线。建议走天府三街直行，全程平坦少颠簸，距离800米，预计3分钟到达。当前路况良好，一路绿灯。温馨提示：请保持低速行驶，时速不要超过40公里。",
      "tool_call": {
        "name": "start_navigation",
        "description": null,
        "arguments": {
          "destination": "车博士汽车服务中心",
          "address": "天府三街288号",
          "route_preference": "避开拥堵路段"
        }
      }
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 4,
      "text": "对了面壁同学，我平时开车也不算多，这车子保养方面有什么要特别注意的吗？像胎压这种问题能提前发现吗？"
    },
    "assistant": {
      "turn_id": 4,
      "text": "您问得很好！平时用车确实要注意几点：胎压建议每个月自检一次，或者在车机上设置胎压监测提醒，像今天这种情况其实可以提前发现的。另外您说考虑换新能源车，那我也提醒一下，电动车保养比燃油车简单很多，不用换机油，但要注意电池保养——尽量避免长期满电或亏电停放，日常充到80%就够用，这样能延长电池寿命。还有就是冬天续航会打折扣，提前规划充电很重要。您现在这辆宝马5系，建议每5000公里做个常规保养，检查一下刹车油、防冻液这些。前面路口左转就快到车博士了。",
      "tool_call": null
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
