# Reviewer Prompt #2

- **Agent**: reviewer
- **ID**: 2
- **Time**: 2026-01-12 10:49:31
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
  "name": "张静",
  "gender": "女",
  "age": 32,
  "home_address": "成都市武侯区科华中路9号王府花园",
  "work_address": "成都市锦江区东大街下东大街段258号西部国际金融中心",
  "frequent_places": [
    {
      "name": "父母家",
      "address": "成都市青羊区金沙遗址路8号金沙云庭"
    },
    {
      "name": "健身房",
      "address": "成都市武侯区科华中路2号王府井购物中心4楼"
    },
    {
      "name": "超市",
      "address": "成都市武侯区科华中路1号伊藤洋华堂"
    },
    {
      "name": "闺蜜家",
      "address": "成都市高新区天府大道北段1700号环球中心"
    }
  ],
  "music_preference": "流行音乐和轻音乐",
  "driving_style": "稳健谨慎，注重安全",
  "car_model": "宝马3系",
  "plate_number": "川A5TY78",
  "metadata": {
    "occupation": "外资银行高级客户经理",
    "family_status": "已婚，暂无子女"
  }
}
</user_profile>

<memories>
[
  {
    "id": "b120cea3-5b55-4641-b785-a0163f2ea6e9",
    "content": "用户的公司位于成都市锦江区西部国际金融中心",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户工作地点的重要信息，属于长期稳定的地理位置信息，未来可能在推荐地点、规划路线等场景中使用",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "91a30851-6cec-445c-a885-1cbe3118361a",
    "content": "用户在2024年6月16日晚上头疼得厉害，家里的止痛药已经吃完",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个发生在具体时间点的健康状况事件，记录下来可以帮助追踪用户的健康状况，如果后续用户提到类似症状可以提供更好的建议",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  },
  {
    "id": "4dbcd372-afd0-4253-8615-0575ecbc967a",
    "content": "用户住在成都市武侯区科华中路附近",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的居住地址信息，属于长期稳定的地理位置信息，未来在推荐地点、规划路线、提供本地服务等场景中都会用到",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "c059d370-67fd-4347-90c9-121fbe06f4fb",
    "content": "用户在2024年6月16日晚上头疼时感到怕冷，需要调高车内空调温度到26度",
    "retention_type": "episodic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户在头疼时的具体身体感受和需求，与已有的头疼记忆相关联，补充了当时的症状细节（怕冷），这些信息可能对后续健康状况追踪有价值",
      "time_normalized": false
    },
    "invalid_at": "2024-06-17T00:00:00",
    "vector": null
  }
]
</memories>

<conversation_history>
[
  {
    "session_id": 1,
    "scenario": "驿站临时取件",
    "turns_count": 10,
    "summary": "Session 1: 10 轮对话"
  },
  {
    "session_id": 2,
    "scenario": "紧急药店购药",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，在吗？我现在有点着急，头疼得厉害，家里的止痛药也吃完了，你能帮我找一下附近还在营业的药店吗？最好是24小时的那种。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "我在呢！别着急，我马上帮你找附近24小时营业的药店。\n\n不过我需要先确认一下，你现在在哪个位置呢？或者你想找离家近的还是离你现在所在位置近的药店？这样我才能帮你找到最近的。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "我现在在家呢，就在武侯区科华中路这边。帮我找离家最近的吧，谢谢你！",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "好了，导航已经启动！泉源堂大药房科华中路店就在科华中路139号，我已经帮你规划了最快路线。头疼的话开车要注意安全，慢点开，一会儿就到了！",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "好的，谢谢你！对了，车里有点冷，能帮我把空调温度调高一点吗？我现在头疼，有点怕冷。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "好了，已经帮你把温度从23度调到26度了，一会儿就会暖和起来。你头疼又怕冷的话要多注意保暖，到了药店可以问问药师，看看除了止痛药还需不需要配点别的药。安全第一，慢慢开！",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "嗯嗯，好多了，谢谢。对了，现在过去大概要多久能到啊？这个药店是确定24小时营业的吧？我可不想白跑一趟。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "根据导航规划，从你家到泉源堂大药房科华中路店大概需要8-10分钟左右，距离不远。\n\n这家药店是24小时营业的，不过现在已经是晚上9点多了，我建议你到了之后如果发现有什么异常情况，可以先打个电话确认一下，或者我也可以帮你再查查附近其他的24小时药店作为备选。\n\n你现在感觉怎么样？如果头疼得特别厉害，要不要考虑去医院看看？",
        "answer": true,
        "query": false
      }
    ]
  }
]
</conversation_history>

<session_info>
场景: 紧急药店购药
场景描述: 身体不适或家人急需药品，需寻找最近的24小时营业药房
会话时间: 2024-06-16 21:15:28
</session_info>

<navigation_context>

</navigation_context>

<answer_turns>
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 4,
      "text": "嗯嗯，好多了，谢谢。对了，现在过去大概要多久能到啊？这个药店是确定24小时营业的吧？我可不想白跑一趟。"
    },
    "assistant": {
      "turn_id": 4,
      "text": "根据导航规划，从你家到泉源堂大药房科华中路店大概需要8-10分钟左右，距离不远。\n\n这家药店是24小时营业的，不过现在已经是晚上9点多了，我建议你到了之后如果发现有什么异常情况，可以先打个电话确认一下，或者我也可以帮你再查查附近其他的24小时药店作为备选。\n\n你现在感觉怎么样？如果头疼得特别厉害，要不要考虑去医院看看？",
      "tool_call": null
    }
  }
]
</answer_turns>

---
