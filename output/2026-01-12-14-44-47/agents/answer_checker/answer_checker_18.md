# Answer_Checker Prompt #18

- **Agent**: answer_checker
- **ID**: 18
- **Time**: 2026-01-12 15:04:29
- **Session**: 5
- **Turn**: 3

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
    "text": "面壁同学。"
  },
  {
    "speaker": "assistant",
    "text": "嗨，我在呢！今晚您要去萧山机场T3航站楼接您爱人对吧？航班号MU5432，预计21:30落地。现在快8点半了，需要我帮您查一下航班的最新到达时间吗？"
  },
  {
    "speaker": "user",
    "text": "对对对，帮我查一下吧，看看准点不准点。"
  },
  {
    "speaker": "assistant",
    "text": "好的，我帮您查一下航班MU5432的最新动态。\n\n稍等片刻... 不好意思，我现在无法直接查询实时航班信息。建议您可以：\n\n1. 打开航旅纵横或航空公司APP查看实时动态\n2. 或者我可以帮您导航到机场，路上您可以通过手机查看航班状态\n\n从现在出发到萧山机场T3航站楼，路上大概需要40-50分钟。如果航班准点21:30落地，旅客取完行李出来大约需要20-30分钟，也就是22:00左右。\n\n您现在要出发吗？还是再等等看航班情况？"
  },
  {
    "speaker": "user",
    "text": "那现在就出发吧，帮我导航到萧山机场T3航站楼，走最快的路线。"
  }
]
</session_context>

<recalled_memories>
[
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
  },
  {
    "id": "f954484d-d00e-4a88-8240-92b9cdcc9bf1",
    "content": "用户需要在2024年6月19日晚上去萧山机场T3航站楼接配偶，航班号MU5432，预计21:30落地",
    "retention_type": "episodic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是一个具体时间点的单一事件，用户明确要求提醒，属于情节记忆",
      "time_normalized": false
    },
    "invalid_at": "2024-06-19T00:00:00",
    "vector": null
  }
]
</recalled_memories>

<user_text>
那现在就出发吧，帮我导航到萧山机场T3航站楼，走最快的路线。
</user_text>

<assistant_text>
已为您规划好最快路线，预计40分钟左右到达。航班MU5432预计21:30落地，您这个时间出发刚刚好，到了之后还有点时间等您爱人取行李。

路上注意安全，需要我给您放点音乐吗？
</assistant_text>

<navigation_query_results>

</navigation_query_results>

---
