# Answer_Checker Prompt #16

- **Agent**: answer_checker
- **ID**: 16
- **Time**: 2026-01-12 15:03:14
- **Session**: 5
- **Turn**: 1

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
  }
]
</session_context>

<recalled_memories>
[
  {
    "id": "9a9012ee-1ada-442f-94db-f6cdeae25cd7",
    "content": "用户已婚，配偶（老婆）存在",
    "retention_type": "semantic",
    "created_at": "2024-06-18T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "用户提到要去接老婆，这是关于用户婚姻状态的重要个人信息，属于长期稳定的语义记忆",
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
面壁同学。
</user_text>

<assistant_text>
嗨，我在呢！今晚您要去萧山机场T3航站楼接您爱人对吧？航班号MU5432，预计21:30落地。现在快8点半了，需要我帮您查一下航班的最新到达时间吗？
</assistant_text>

<navigation_query_results>

</navigation_query_results>

---
