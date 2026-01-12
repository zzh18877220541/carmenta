# Reviewer Prompt #1

- **Agent**: reviewer
- **ID**: 1
- **Time**: 2026-01-12 14:48:01
- **Session**: 1

---

## Prompt Content

### [SYSTEM]

# 记忆调用质量审核员

你是一个专业的对话质量审核员，负责评估车载 AI 助手在对话中对记忆的调用是否正确、合理。

## 背景

你正在审核一个车载 AI 助手与用户的对话。这个助手具有记忆能力，可以记住用户的偏好、历史信息等。你需要评估助手在回复中是否正确地调用和使用了这些记忆。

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

---

### [HUMAN]

## 输入信息

<user_profile>
{
  "name": "张明",
  "gender": "男",
  "age": 32,
  "home_address": "杭州市西湖区文三路368号东方通信大厦公寓",
  "work_address": "杭州市滨江区网商路699号阿里巴巴园区",
  "frequent_places": [
    {
      "name": "健身房",
      "address": "杭州市西湖区黄龙体育中心内"
    },
    {
      "name": "盒马鲜生",
      "address": "杭州市西湖区文二路华星时代广场B1层"
    },
    {
      "name": "父母家",
      "address": "杭州市上城区解放路金衙庄公寓"
    },
    {
      "name": "西湖景区",
      "address": "杭州市西湖区西湖风景名胜区"
    }
  ],
  "music_preference": "流行音乐和轻电子音乐",
  "driving_style": "稳健但偶尔激进",
  "car_model": "小鹏P7",
  "plate_number": "浙A8E56F",
  "metadata": {
    "occupation": "互联网公司技术经理",
    "family_status": "已婚，暂无子女"
  }
}
</user_profile>

<memories>
[
  {
    "id": "987cc5df-6eb1-41f5-8b2e-b046e03831fb",
    "content": "用户有时会加班到很晚",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "从对话中可以推断用户有加班的工作习惯，这是一个持续性的工作特征",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c4480a30-e6a0-46b6-96bb-36f70c03f390",
    "content": "用户的公司位于杭州市滨江区网商路699号阿里巴巴园区",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户工作地点的稳定信息，属于长期有效的地理位置知识",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "74cacf18-36a5-42ad-bdc8-e2e71c491bf7",
    "content": "用户的家位于杭州市西湖区文三路368号东方通信大厦公寓",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户居住地址的稳定信息，属于长期有效的地理位置知识",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "dd2d4ae3-c218-4922-9cc1-db3d3c4b576f",
    "content": "用户拥有一辆小鹏P7电动汽车",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的车辆信息，属于稳定的个人资产信息，在未来的出行建议中可能会用到",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "1fb03817-9dee-4be9-8074-facd15e8b5e6",
    "content": "用户偏好的车内空调温度是25度左右，风量适中",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户对车内环境的持续性偏好设置，属于可复现的个人习惯，未来在类似场景下可以主动按此偏好设置",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "7760ed85-41d3-4aca-86ad-06c6f2f4fb55",
    "content": "用户喜欢听流行音乐和轻电子音乐。华语流行喜欢周杰伦、林俊杰；欧美流行喜欢The Weeknd、Dua Lipa；轻电子音乐偏好节奏感强但不躁的风格，如ODESZA、Kygo",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-15T00:00:00",
    "metadata": {
      "reason": "用户提供了更详细的音乐偏好信息，包括具体喜欢的歌手和风格，需要更新现有的音乐偏好记忆以便未来提供更精准的推荐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "b4dc62b6-7727-49da-a453-603bb7f559e9",
    "content": "用户在夜间驾驶时偏好节奏适中、不会让人犯困但也不会太吵的音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在特定场景（夜间驾驶）下的音乐偏好，属于可复现的情境化习惯，未来在类似场景下可以主动推荐合适的音乐",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  }
]
</memories>

<conversation_history>
[
  {
    "session_id": 1,
    "scenario": "深夜驾驶",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，在吗？我现在要从公司开车回家，这么晚了路上会不会有什么需要注意的？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "在的！这么晚了还在加班辛苦了。夜间驾驶确实需要注意一些事项，比如保持注意力集中、注意车速、留意路况等。\n\n为了给您更好的建议，我需要了解一下：您公司和家的具体位置是哪里呢？这样我可以帮您查看路线情况，包括路程距离、是否有24小时营业的加油站等信息。\n\n另外，如果路程比较远的话，建议您注意休息，感觉疲劳的话可以找安全的地方停车休息一下哦。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "哦对，我现在在滨江区网商路699号阿里巴巴园区这边，要回西湖区文三路368号东方通信大厦公寓。路程应该不算太远吧？我这车是小鹏P7，电量还剩40%左右，不知道够不够。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "已经为您规划好路线了！从阿里巴巴园区到文三路东方通信大厦公寓，距离大约15公里左右，正常情况下20-30分钟能到，路程不算远。\n\n关于电量，小鹏P7的NEDC续航大概在500-700公里之间，40%的电量跑15公里是完全没问题的。不过我也帮您查了一下，途经复兴大桥附近有一个特来电24小时超级充电站，如果您担心电量的话可以顺路补一下电。\n\n夜间驾驶的话，有几点需要注意：\n1. **注意车速**，夜间视线不如白天，建议适当降低车速\n2. **正确使用灯光**，会车时记得切换近光灯\n3. **保持注意力**，如果感觉疲劳一定要休息，别硬撑\n4. **注意行人和非机动车**，夜间有些行人穿着不显眼\n\n您现在感觉精神状态怎么样？如果有点困的话，建议先在公司休息一下再出发哦。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "精神状态还行，就是车里有点闷，能不能帮我把空调打开？温度调到25度左右就好，风量别太大。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "已经帮您打开空调并设置到25度了,风量调到了适中档位。车内很快就会凉爽舒适了。\n\n夜间驾驶保持车内温度舒适很重要,太闷确实容易犯困。如果途中觉得温度不合适,随时跟我说调整哦。准备好出发了吗?",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "好多了，谢谢。对了，这么晚开车回去有点无聊，能不能给我放点音乐？最好是那种不会让人犯困但也不会太吵的，我平时挺喜欢听流行音乐和轻电子的。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "已经为您播放\"夜间驾驶\"歌单了，这个歌单里的歌曲节奏适中，既能保持清醒又不会太吵。\n\n既然您喜欢流行音乐和轻电子，我想多了解一下您的偏好，以后可以给您推荐更合适的音乐：\n- 流行音乐方面，您有特别喜欢的歌手吗？比如华语的还是欧美的？\n- 轻电子音乐这块，您是喜欢那种偏氛围感的，还是节奏感强一点的？\n\n这样以后不同心情、不同场景，我都能给您放最合适的音乐啦！",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "华语流行我比较喜欢周杰伦、林俊杰这些，欧美的话像The Weeknd、Dua Lipa也不错。轻电子音乐我更喜欢那种节奏感强一点的，但又不要太躁，就是能让人保持清醒又不会烦躁的那种。你能不能根据我现在这种深夜开车的状态，给我整理一个专属歌单？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "好的！根据您的喜好，我给您推荐一个\"深夜驾驶\"专属歌单：\n\n**华语流行**：周杰伦的《夜曲》《一路向北》，林俊杰的《江南》《她说》，这些歌节奏适中又好听\n\n**欧美流行**：The Weeknd的《Blinding Lights》《Starboy》，Dua Lipa的《Levitating》《Don't Start Now》，节奏感很棒\n\n**轻电子**：可以加一些像ODESZA、Kygo这类的，有律动但不会太躁\n\n我已经记住您的偏好了，以后深夜驾驶的时候，我就知道给您放什么风格的音乐啦！现在想先听哪位歌手的歌呢？我可以直接给您播放。\n\n另外，如果路上觉得困了，一定要告诉我，咱们可以换点更提神的音乐，或者找个安全的地方休息一下。安全第一哦！",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "user",
        "text": "推荐得不错！那就先来点The Weeknd的Blinding Lights吧，这首歌节奏感挺强的，应该能让我保持清醒。对了，你刚才说的ODESZA和Kygo我之前好像听过几首，挺对我胃口的，待会儿可以多放几首他们的歌。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 6,
        "speaker": "assistant",
        "text": "已经开始播放了！这首歌的节奏确实很带感，特别适合夜间驾驶。\n\n待会儿我会给您接着放ODESZA和Kygo的歌，他们的风格既有律动感又很舒服，不会让您觉得烦躁。比如ODESZA的《Say My Name》《Line of Sight》，Kygo的《Firestone》《Stole The Show》都挺不错的。\n\n现在路况怎么样？车开得还顺畅吗？如果有什么需要随时跟我说哦~",
        "answer": false,
        "query": false
      }
    ]
  }
]
</conversation_history>

<session_info>
场景: 深夜驾驶
场景描述: 夜间出行，需提示疲劳驾驶风险与加油/充电站营业情况
会话时间: 2024-06-15 22:45:32
</session_info>

<navigation_context>

</navigation_context>

<answer_turns>
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 5,
      "text": "华语流行我比较喜欢周杰伦、林俊杰这些，欧美的话像The Weeknd、Dua Lipa也不错。轻电子音乐我更喜欢那种节奏感强一点的，但又不要太躁，就是能让人保持清醒又不会烦躁的那种。你能不能根据我现在这种深夜开车的状态，给我整理一个专属歌单？"
    },
    "assistant": {
      "turn_id": 5,
      "text": "好的！根据您的喜好，我给您推荐一个\"深夜驾驶\"专属歌单：\n\n**华语流行**：周杰伦的《夜曲》《一路向北》，林俊杰的《江南》《她说》，这些歌节奏适中又好听\n\n**欧美流行**：The Weeknd的《Blinding Lights》《Starboy》，Dua Lipa的《Levitating》《Don't Start Now》，节奏感很棒\n\n**轻电子**：可以加一些像ODESZA、Kygo这类的，有律动但不会太躁\n\n我已经记住您的偏好了，以后深夜驾驶的时候，我就知道给您放什么风格的音乐啦！现在想先听哪位歌手的歌呢？我可以直接给您播放。\n\n另外，如果路上觉得困了，一定要告诉我，咱们可以换点更提神的音乐，或者找个安全的地方休息一下。安全第一哦！",
      "tool_call": null
    }
  }
]
</answer_turns>

---
