# Answer_Checker Prompt #21

- **Agent**: answer_checker
- **ID**: 21
- **Time**: 2026-01-12 11:31:43
- **Session**: 5
- **Turn**: 2

---

## Prompt Content

### [SYSTEM]

# 记忆/导航使用判断器

你是一个判断助手，负责判断 AI 助手的回复是否使用了**从记忆库召回的记忆**或**导航历史查询结果**。

## 判断任务

请判断：**助手的回复是否使用了从记忆库召回的记忆或导航查询结果？**

### ⚠️ 关键区分规则

**不算使用记忆/导航的情况**（输出 `false`）：
1. 助手使用的信息来自**本 Session 对话上下文**（用户在本次对话中刚说过的内容）
   - 例：用户本轮说"我想去健身房"，助手回复"好的，为您导航到健身房"——这不是调用记忆
   - 例：用户之前轮次说过"我喜欢听周杰伦"，助手基于此推荐——这不是调用记忆（信息来自本 session）
2. 助手的回复与召回的记忆和导航查询结果**完全无关**
3. 召回的记忆为空，且无导航查询结果

**算使用记忆/导航的情况**（输出 `true`）：
1. 助手**主动提及**用户没有在本 session 中说过的个人信息（来自记忆库）
   - 例：用户只说"导航"，助手说"为您导航到公司，地址是XX"——如果"公司地址"来自记忆库，则为 true
2. 助手使用了**导航历史查询结果**中的信息（如历史去过的目的地、时间等）
   - 例：助手调用 `query_navigation_by_date` 查到某天去了健身房，然后回复中提到了健身房
   - 例：助手调用 `query_navigation_by_destination` 查到上次去某地是几月几号
3. 助手**引用、确认或基于**召回记忆中的信息进行回答

### 判断流程
1. 检查助手回复中的关键信息
2. 对于每条信息，判断其来源：
   - 如果来自本 Session 对话上下文 → 不算记忆调用
   - 如果来自召回的记忆 → 算记忆调用
   - 如果来自导航历史查询结果 → 算记忆调用
3. 只要有一条信息来自记忆库或导航查询结果，就输出 `true`

## 输出格式

请以 JSON 格式输出：

```json
{
  "answer": true,
  "reasoning": "简要说明判断理由（一句话）"
}
```

注意：
- `answer` 必须是布尔值 `true` 或 `false`
- 只输出 JSON，不要输出其他内容

---

### [HUMAN]

## 输入信息

<session_context>
[
  {
    "speaker": "user",
    "text": "面壁同学，在吗？我老婆突然发烧了，家里退烧药也没了，你帮我找一下附近还在营业的24小时药店吧，越近越好。"
  },
  {
    "speaker": "assistant",
    "text": "我帮您找到了离您最近的24小时药店：国大药房长寿路店，地址在上海市普陀区长寿路432号。需要我现在帮您导航过去吗？这样能最快到达买退烧药。"
  },
  {
    "speaker": "user",
    "text": "好的，麻烦你导航过去。她现在烧到38度多，还说头疼，我想买点布洛芬或者对乙酰氨基酚，你觉得哪种退烧药效果更快一些？"
  }
]
</session_context>

<recalled_memories>
[
  {
    "id": "e3b25c8b-8a0b-45b5-abe8-35a673640a59",
    "content": "用户在2024年6月19日晚上9点左右，妻子突然发烧，家里退烧药用完，需要紧急前往24小时药店购买退烧药",
    "retention_type": "episodic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个发生在特定时间点的紧急事件，记录了用户妻子的健康状况和用户的应急需求，虽然是临时性事件，但对理解用户的家庭状况和应急处理模式有价值",
      "time_normalized": false
    },
    "invalid_at": "2024-06-20T00:00:00",
    "vector": null
  },
  {
    "id": "86d683ed-837a-4224-be87-bdfc84dfcf79",
    "content": "用户已婚，有妻子",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到「我老婆」，这是关于用户家庭状况的稳定信息，对未来理解用户的生活场景和需求有价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "ed58124b-ea42-4ba1-aa5a-6d6581ed9407",
    "content": "用户居住地附近有国大药房长寿路店（地址：上海市普陀区长寿路432号），这是离用户最近的24小时药店",
    "retention_type": "semantic",
    "created_at": "2024-06-19T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户居住地周边设施的稳定信息，未来在类似紧急情况下可以快速提供帮助。同时这条信息也暗示用户可能住在上海普陀区附近，与之前记忆中的杭州地址存在冲突，需要注意",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  }
]
</recalled_memories>

<user_text>
好的，麻烦你导航过去。她现在烧到38度多，还说头疼，我想买点布洛芬或者对乙酰氨基酚，你觉得哪种退烧药效果更快一些？
</user_text>

<assistant_text>

</assistant_text>

<navigation_query_results>

</navigation_query_results>

---
