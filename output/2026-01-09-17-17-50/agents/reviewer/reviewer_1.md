# Reviewer Prompt #1

- **Agent**: reviewer
- **ID**: 1
- **Time**: 2026-01-09 17:20:33
- **Session**: 1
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
  "name": "张明远",
  "gender": "男",
  "age": 38,
  "home_address": "杭州市西湖区文三西路588号绿城西溪诚园",
  "work_address": "杭州市滨江区网商路699号阿里巴巴园区",
  "frequent_places": [
    {
      "name": "儿子学校",
      "address": "杭州市西湖区文一西路求是小学"
    },
    {
      "name": "健身中心",
      "address": "杭州市西湖区文二西路中节能西溪首座B1层"
    },
    {
      "name": "山姆会员店",
      "address": "杭州市西湖区古墩路588号"
    },
    {
      "name": "父母家",
      "address": "杭州市拱墅区莫干山路锦绣新村"
    }
  ],
  "music_preference": "轻音乐和经典老歌",
  "driving_style": "稳健，注重行车安全",
  "car_model": "宝马5系",
  "plate_number": "浙A8K52H",
  "metadata": {
    "occupation": "互联网公司技术总监",
    "family_status": "已婚，有一个儿子"
  }
}
```

### 当前记忆库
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
    "id": "d6b5c790-e8d3-4a23-afa6-83b7495cccbf",
    "content": "用户当前（2024年6月15日之前）居住在文三西路588号绿城西溪诚园",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到现在住的地址，这是一个相对稳定的居住信息，属于语义记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
    "vector": null
  },
  {
    "id": "00721899-af60-48a7-8f46-63dc15f7cf47",
    "content": "用户将于2024年6月16日早上7点半搬家，从文三西路588号绿城西溪诚园搬到滨江区江南大道3688号，搬家公司会过来。需要搬运的物品包括：两张床、一套沙发、大件家具和纸箱",
    "retention_type": "episodic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户补充了搬家需要搬运的具体物品清单，这是对同一搬家事件的补充信息，需要更新",
      "time_normalized": false
    },
    "invalid_at": "2024-06-16T00:00:00",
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
  }
]
```

### 完整对话历史
```json
[
  {
    "session_id": 1,
    "scenario": "早高峰通勤",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，帮我导航去公司，阿里巴巴园区。对了顺便说一下，明天6月16号早上我要搬家，从现在住的文三西路588号绿城西溪诚园搬到滨江区江南大道3688号，到时候会有搬家公司的人过来，你明天早上7点半提醒我一下。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "好的，正在为您规划去阿里巴巴园区的路线。另外，我已经记下明天早上7点半提醒您搬家的事情了。不过阿里巴巴在杭州有多个园区，您要去的是哪个园区呢？比如西溪园区还是滨江园区？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "我去的是滨江网商路699号那个园区。对了，主要搬的东西是两张床、一套沙发、还有一些大件家具和纸箱，你到时候提醒我的时候也把这些写上，免得我忘了跟搬家公司确认。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "好的，已经为您设置了明天早上7点半的搬家提醒，包括搬运物品清单：两张床、一套沙发、大件家具和纸箱，到时候方便您跟搬家公司确认。现在正在为您导航去滨江网商路699号阿里巴巴园区...路线已规划完成，全程约25分钟，建议走秋涛路转江南大道，目前路况良好。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "对了，今天上午9点半我要开技术评审会，下午还有个产品迭代的讨论。这周项目进度比较紧，你能不能提前半小时提醒我一下会议，免得路上堵车迟到了。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "好的，已经为您设置了今天上午9点的提醒，会提前半小时通知您参加9点半的技术评审会。下午的产品迭代讨论大概几点开始呢？我也帮您设置个提醒。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "这高架又堵上了，每天早上都这样，看来得想办法避开这条路了。以后能不能帮我规划路线的时候尽量避开高架？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "好的，我已经记住了您的偏好。以后为您规划路线时会尽量避开高架路段，优先选择地面道路。正在为您重新规划去阿里巴巴滨江园区的路线...已规划完成，改走地面道路江南大道，预计28分钟到达，虽然稍微多3分钟，但路况更稳定，不容易堵车。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "车里有点闷，帮我把空调调舒服点，再放点轻松的音乐吧，堵车有点烦。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "好的，正在为您调节空调...已调至24度，舒适模式。同时为您播放轻音乐放松一下，堵车时听听音乐心情会好些。",
        "answer": false,
        "query": false
      }
    ]
  }
]
```

### 当前会话信息
- 场景: 早高峰通勤
- 场景描述: 早上通勤，需避堵与车内环境（空调/音乐）一键优化
- 会话时间: 2024-06-15 07:42:35



### 待评审的对话对

以下是本次会话中使用了记忆回复的对话对（助手回复标记为 `answer=True`）。
每个对话对包含用户的问题和助手的回复：

```json
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 2,
      "text": "我去的是滨江网商路699号那个园区。对了，主要搬的东西是两张床、一套沙发、还有一些大件家具和纸箱，你到时候提醒我的时候也把这些写上，免得我忘了跟搬家公司确认。"
    },
    "assistant": {
      "turn_id": 2,
      "text": "好的，已经为您设置了明天早上7点半的搬家提醒，包括搬运物品清单：两张床、一套沙发、大件家具和纸箱，到时候方便您跟搬家公司确认。现在正在为您导航去滨江网商路699号阿里巴巴园区...路线已规划完成，全程约25分钟，建议走秋涛路转江南大道，目前路况良好。",
      "tool_call": {
        "name": "add_schedule",
        "description": null,
        "arguments": {
          "time": "2024-06-16 07:30:00",
          "title": "搬家提醒",
          "description": "从文三西路588号绿城西溪诚园搬到滨江区江南大道3688号，搬家公司会到。需要搬运：两张床、一套沙发、大件家具和纸箱。"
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
