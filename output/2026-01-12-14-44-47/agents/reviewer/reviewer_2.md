# Reviewer Prompt #2

- **Agent**: reviewer
- **ID**: 2
- **Time**: 2026-01-12 14:52:35
- **Session**: 2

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
    "content": "用户的工作地点位于杭州市滨江区网商路699号阿里巴巴园区，平时工作主要在滨江区域，较少去钱江新城江干区一带",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户提到\"之前工作都在滨江，这边确实很少过来\"，补充了用户的工作活动范围信息，这是对现有工作地点记忆的有价值补充",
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
    "content": "用户喜欢听流行音乐和轻电子音乐。华语流行喜欢周杰伦、林俊杰；欧美流行喜欢The Weeknd、Dua Lipa；轻电子音乐偏好节奏感强但不躁的风格，如ODESZA、Kygo。周末下午开车时特别喜欢Kygo的轻电子风格，认为节奏轻快又不会太躁，适合惬意驾驶。开车时总听流行或电子音乐，在探索新地方时希望有新鲜感的音乐。对City Pop（日系都市流行）风格感兴趣，之前较少接触日系音乐",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户表示对City Pop风格感兴趣并想尝试，提到\"之前好像还没怎么听过日系的\"，这是对用户音乐偏好的重要补充信息，显示用户愿意探索新的音乐风格，特别是日系音乐",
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
    "turns_count": 12,
    "summary": "Session 1: 12 轮对话"
  },
  {
    "session_id": 2,
    "scenario": "陌生区域探索",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，我现在好像到了一个没来过的地方，能帮我介绍一下周边有什么吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "您好！我很乐意帮您介绍周边环境。不过我需要先确认一下您的位置信息，这样才能为您搜索附近的地标建筑和商圈。\n\n您可以告诉我您现在大概在哪个城市或区域吗？或者您看到附近有什么标志性的建筑或路牌吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "我看到路牌显示这里是钱江新城，江干区那一带，之前工作都在滨江，这边确实很少过来。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "好的！钱江新城这边可是杭州的CBD核心区域，周边有不少标志性建筑和商圈：\n\n**地标建筑：**\n- **杭州国际会议中心**（俗称\"大金球\"）：就在解放东路2号，钱塘江边上，是杭州的地标之一，特别是晚上亮灯很漂亮\n\n**购物商圈：**\n- **万象城**：在富春路701号，这是钱江新城最大的购物中心之一，吃喝玩乐一应俱全\n\n这一带还有市民中心、来福士广场、城市阳台等地方，整体是杭州的金融商务中心，高楼林立，比滨江那边的科技园区氛围更偏商务一些。您是想去哪里逛逛，还是需要导航到具体地点呢?",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "谢谢介绍！对了，这会儿周末下午开车还挺舒服的，能不能给我放点音乐？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "已经为您播放Kygo的音乐啦！他的轻电子风格特别适合周末开车，节奏轻快又不会太躁，配上钱江新城这边的江景应该很惬意。如果想换其他风格随时告诉我哦~",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "这个挺好听的，最近我开车总听流行或者电子的，你有没有适合这种探索新地方时候听的歌单推荐？感觉需要点新鲜感。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "好主意！探索新地方确实需要点新鲜感。根据您喜欢流行和电子的风格，我给您推荐几个适合的歌单方向：\n\n**探索主题歌单：**\n- **「公路旅行」歌单**：混合了欧美indie pop和轻电子，像Imagine Dragons、OneRepublic这种，有探险感又不会太heavy\n- **「City Pop」风格**：日系都市流行，轻松复古又时髦，特别适合在城市里穿梭的感觉\n\n**或者按心情选：**\n- **轻松探索**：可以试试Chill Pop歌单，像Lauv、LANY这些，旋律清新\n- **活力探索**：试试Nu Disco或Future Bass，比如Daft Punk、Madeon，节奏感强但很有质感\n\n您想试试哪种风格？我可以直接给您播放相应的歌单~",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "City Pop听起来不错，我之前好像还没怎么听过日系的，给我放个这种风格的歌单试试？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "已经为您播放City Pop歌单啦！这种风格融合了爵士、放克和流行元素，有种80年代东京都市的氛围感。配上钱江新城的高楼大厦和江景，应该会有种穿越到霓虹灯下的感觉。听着感受一下，如果喜欢的话，这个风格还有很多经典歌手可以深挖呢！",
        "answer": false,
        "query": false
      }
    ]
  }
]
</conversation_history>

<session_info>
场景: 陌生区域探索
场景描述: 驶入从未去过的城市区域，需介绍周边地标建筑或热门商圈
会话时间: 2024-06-16 15:42:17
</session_info>

<navigation_context>

</navigation_context>

<answer_turns>
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 3,
      "text": "谢谢介绍！对了，这会儿周末下午开车还挺舒服的，能不能给我放点音乐？"
    },
    "assistant": {
      "turn_id": 3,
      "text": "已经为您播放Kygo的音乐啦！他的轻电子风格特别适合周末开车，节奏轻快又不会太躁，配上钱江新城这边的江景应该很惬意。如果想换其他风格随时告诉我哦~",
      "tool_call": null
    }
  },
  {
    "pair_id": 2,
    "user": {
      "turn_id": 4,
      "text": "这个挺好听的，最近我开车总听流行或者电子的，你有没有适合这种探索新地方时候听的歌单推荐？感觉需要点新鲜感。"
    },
    "assistant": {
      "turn_id": 4,
      "text": "好主意！探索新地方确实需要点新鲜感。根据您喜欢流行和电子的风格，我给您推荐几个适合的歌单方向：\n\n**探索主题歌单：**\n- **「公路旅行」歌单**：混合了欧美indie pop和轻电子，像Imagine Dragons、OneRepublic这种，有探险感又不会太heavy\n- **「City Pop」风格**：日系都市流行，轻松复古又时髦，特别适合在城市里穿梭的感觉\n\n**或者按心情选：**\n- **轻松探索**：可以试试Chill Pop歌单，像Lauv、LANY这些，旋律清新\n- **活力探索**：试试Nu Disco或Future Bass，比如Daft Punk、Madeon，节奏感强但很有质感\n\n您想试试哪种风格？我可以直接给您播放相应的歌单~",
      "tool_call": null
    }
  }
]
</answer_turns>

---
