# Reviewer Prompt #1

- **Agent**: reviewer
- **ID**: 1
- **Time**: 2026-01-12 10:46:39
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
  }
]
</memories>

<conversation_history>
[
  {
    "session_id": 1,
    "scenario": "驿站临时取件",
    "is_current": true,
    "turns": [
      {
        "turn_id": 1,
        "speaker": "user",
        "text": "面壁同学，我下班要去取个快递，帮我查一下最近的菜鸟驿站在哪儿？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 1,
        "speaker": "assistant",
        "text": "好的，我来帮您查找最近的菜鸟驿站。不过我需要知道您现在的位置或者您是从哪里出发呢？比如您是从公司出发，还是从家里出发？这样我才能帮您找到最近的驿站哦。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "user",
        "text": "我现在在公司，就是锦江区那边的西部国际金融中心。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 2,
        "speaker": "assistant",
        "text": "太好了！找到了离您最近的菜鸟驿站，就在您公司楼下的负1层，地址是西部国际金融中心2栋负1层。非常方便，下班直接去取就可以了。\n\n您需要我帮您导航过去，或者查找附近的临时停车点吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "user",
        "text": "帮我看看附近哪里可以临时停车吧，我这个包裹挺大的，可能要停一会儿。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 3,
        "speaker": "assistant",
        "text": "找到了！西部国际金融中心就有自己的地下停车场，地址在东大街下东大街段99号。您可以把车停在地下停车场，这样取完快递直接上来就行，很方便。\n\n另外，既然包裹比较大，需要我帮您提前打开后备箱吗?这样您取完快递可以直接放进去。",
        "answer": true,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "user",
        "text": "好啊，那你帮我打开后备箱吧，省得我待会儿还要腾出手来开。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 4,
        "speaker": "assistant",
        "text": "好的，后备箱已经帮您打开了！您取完快递直接放进去就行。\n\n需要我现在帮您导航到地下停车场吗？",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "user",
        "text": "好的，麻烦你导航一下，我现在就过去。",
        "answer": false,
        "query": false
      },
      {
        "turn_id": 5,
        "speaker": "assistant",
        "text": "好的，已经为您开启导航了！跟着导航指引就能到地下停车场。\n\n到了之后记得：\n1. 后备箱已经打开了，取完快递直接放进去就行\n2. 菜鸟驿站在负1层，应该离停车场很近\n\n祝您顺利取件！",
        "answer": false,
        "query": false
      }
    ]
  }
]
</conversation_history>

<session_info>
场景: 驿站临时取件
场景描述: 下班顺路去快递点取大件包裹，需寻找最近的临停点或后备箱开启准备
会话时间: 2024-06-15 18:20:35
</session_info>

<navigation_context>

</navigation_context>

<answer_turns>
[
  {
    "pair_id": 1,
    "user": {
      "turn_id": 3,
      "text": "帮我看看附近哪里可以临时停车吧，我这个包裹挺大的，可能要停一会儿。"
    },
    "assistant": {
      "turn_id": 3,
      "text": "找到了！西部国际金融中心就有自己的地下停车场，地址在东大街下东大街段99号。您可以把车停在地下停车场，这样取完快递直接上来就行，很方便。\n\n另外，既然包裹比较大，需要我帮您提前打开后备箱吗?这样您取完快递可以直接放进去。",
      "tool_call": null
    }
  }
]
</answer_turns>

---
