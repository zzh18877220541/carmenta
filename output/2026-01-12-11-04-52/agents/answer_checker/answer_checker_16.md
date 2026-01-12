# Answer_Checker Prompt #16

- **Agent**: answer_checker
- **ID**: 16
- **Time**: 2026-01-12 11:26:50
- **Session**: 4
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
    "text": "面壁同学，怎么突然堵成这样了？前面发生什么事了吗？"
  },
  {
    "speaker": "assistant",
    "text": "根据实时路况信息，前方确实出现了交通拥堵。看起来可能是突发交通事故或者道路施工导致的。您现在距离目的地张江高科技园区还有5.2公里。\n\n别着急，我可以帮您查找绕行路线，看看是等一等还是绕行更合适。您想让我规划一条绕行路线吗?"
  },
  {
    "speaker": "user",
    "text": "帮我查一下现在这条路要堵多久，我看看是等还是绕路比较划算"
  }
]
</session_context>

<recalled_memories>
[
  {
    "id": "489092f2-fe0c-40f1-a6d7-70f9615fa6ad",
    "content": "用户开的是电动车，在杭州工作，公司位于滨江区网商路附近",
    "retention_type": "semantic",
    "created_at": "2024-06-16T00:00:00",
    "updated_at": "2024-06-16T00:00:00",
    "metadata": {
      "reason": "用户提到「刚从公司出来」且位置在滨江区网商路，这是关于用户工作地点的稳定信息，应该更新到现有的位置记忆中",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "53c2b6f2-ed43-451d-abea-63b6fdd772ec",
    "content": "用户开的是特斯拉Model Y",
    "retention_type": "semantic",
    "created_at": "2024-06-17T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到自己的车型是Model Y，这是关于用户车辆的稳定信息，可以补充到现有的电动车记忆中，对未来充电桩兼容性、停车位推荐等场景有价值",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "a90ff64d-5bbe-4fc6-8c0a-a88086b50b0f",
    "content": "用户在2024年6月18日早上8点半左右前往张江高科技园区途中遇到交通拥堵，距离目的地还有5.2公里",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个发生在特定时间点的交通事件，记录用户的出行情况和遇到的问题，可能对未来路线规划和出行时间建议有参考价值",
      "time_normalized": false
    },
    "invalid_at": "2024-06-19T00:00:00",
    "vector": null
  }
]
</recalled_memories>

<user_text>
帮我查一下现在这条路要堵多久，我看看是等还是绕路比较划算
</user_text>

<assistant_text>
根据实时路况信息，目前这条路段因为前方事故，预计会延误大约15-20分钟。如果继续等待，您大概要到9点10分左右才能到达张江高科技园区。

我可以帮您规划一条绕行路线，预计绕行会增加约3公里路程，但可以节省大约10分钟时间，8点55分左右就能到。

您觉得是继续等待还是选择绕行呢?
</assistant_text>

<navigation_query_results>

</navigation_query_results>

---
