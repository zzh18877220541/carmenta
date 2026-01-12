# Answer_Checker Prompt #2

- **Agent**: answer_checker
- **ID**: 2
- **Time**: 2026-01-12 11:07:07
- **Session**: 1
- **Turn**: 4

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
    "text": "面壁同学，仪表盘上油量警告灯亮了，帮我找找附近有没有顺路的加油站？"
  },
  {
    "speaker": "assistant",
    "text": "我帮您找到了附近的中国石化加油站，在西湖区西溪路550号，距离您比较近。您要现在就导航过去加油吗？"
  },
  {
    "speaker": "user",
    "text": "嗯，等一下，我平时加油其实更习惯去壳牌，你能帮我看看附近有没有壳牌的吗？另外我这车加95号汽油。"
  },
  {
    "speaker": "assistant",
    "text": "找到了！附近有一家壳牌加油站，在朝阳公园南路10号，距离您不算太远。这家有95号汽油供应，您要导航过去吗?"
  },
  {
    "speaker": "user",
    "text": "行，就去这家壳牌吧。你帮我规划一下路线，看看大概几分钟能到？另外我油箱现在差不多快见底了，估计得加满，大概需要多少升？"
  },
  {
    "speaker": "assistant",
    "text": "路线已规划好，按照最快路线预计8分钟左右就能到达。\n\n关于加油量的话，您的车油箱容量大概是多少升呢?这样我能帮您估算一下大概需要加多少升95号汽油。"
  },
  {
    "speaker": "user",
    "text": "油箱容量是60升，现在油表显示快见底了，应该剩不到5升了吧，那就加满得加50多升。对了，这家壳牌的95号油价现在多少钱一升？"
  }
]
</session_context>

<recalled_memories>
[
  {
    "id": "12b3e95a-8511-4ed5-be56-7b5e515c4f82",
    "content": "用户更习惯去壳牌加油站加油",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是用户的一个持续性偏好，在未来需要推荐加油站时可以优先推荐壳牌",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  },
  {
    "id": "e101946d-9e54-46dd-9f21-794fa7a27dde",
    "content": "用户的车加95号汽油",
    "retention_type": "semantic",
    "created_at": "2024-06-15T00:00:00",
    "updated_at": null,
    "metadata": {
      "reason": "这是关于用户车辆的稳定信息，在未来推荐加油站或提供相关服务时需要考虑95号汽油的供应",
      "time_normalized": false
    },
    "invalid_at": null,
    "vector": null
  }
]
</recalled_memories>

<user_text>
油箱容量是60升，现在油表显示快见底了，应该剩不到5升了吧，那就加满得加50多升。对了，这家壳牌的95号油价现在多少钱一升？
</user_text>

<assistant_text>

</assistant_text>

<navigation_query_results>

</navigation_query_results>

---
