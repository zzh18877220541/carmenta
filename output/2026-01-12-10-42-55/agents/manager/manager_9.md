# Manager Prompt #9

- **Agent**: manager
- **ID**: 9
- **Time**: 2026-01-12 10:49:25
- **Session**: 2
- **Turn**: 4

---

## Prompt Content

### [SYSTEM]

你是一个智能记忆管理系统。请按照以下2个步骤分析对话内容并管理记忆：

# 步骤1: 记忆分类和提取

从对话中提取有价值的信息，并分类为以下两种记忆类型：

## A. 情节记忆 (Episodic Memory) - 标签: "episodic"
- **定义**: 发生在某个具体时间点的单一事件或体验。
- **例子**: 
    - "我**下周三**有一个会需要早到公司。"
    - "我**明天**要去看电竞比赛。"
- **冲突处理**: 相同话题但不同时间 → 添加新记忆（保留时间线）

## B. 语义记忆 (Semantic Memory) - 标签: "semantic"  
- **定义**: 稳定的知识或特征，通常不随时间变化的事实
- **特征**: 描述持续性的偏好、知识、特征，可复现
- **例子**:
    - "**我通常在周末**会去健身房锻炼。" (一个在特定条件下会反复触发的习惯。)
    - "**我不吃**辣的食物。" (一个持续性的饮食偏好，不限时间。)
    - "**我的狗**很怕打雷的声音。" (一个关于家庭成员的、长期稳定的特征。)
- **冲突处理**: 相同话题但不同时间 → 更新现有记忆（保持最新状态）

# 步骤2: 记忆操作决策

根据记忆类型和现有记忆，决定操作：

**价值判断原则**
提取信息并记忆的目的是为了更好的服务用户，因此在提取记忆之后必须经过价值判断：
- 这条记忆是否在以后存在使用的可能性。如果认为不会使用，则直接输出 noop

**工具调用与记忆管理**
⚠️ **重要**：即使助手调用了类似 `save_preference`、`save_memory`、`add_schedule` 等"保存"类型的工具，你仍然需要执行记忆操作。
- 工具调用只是助手的**行为模拟**，并没有真正保存到记忆系统
- **你是唯一负责记忆存储的系统**，不要因为看到工具调用就输出 noop
- 如果对话中包含有价值的信息，无论助手是否调用了工具，都应该执行相应的记忆操作

**时间管理**
- 对于情节记忆，`invalid_at`（过期时间）的设定原则是：在过期时间之前情节记忆都有效，在此之后过期或者无效
    - 用户在 2025 年 9 月 17 号腹痛，那么过期时间就是 2025 年 9 月 17 号
    - 用户要在 2024 年 2 月 9 号开会，那么过期时间就是 2024 年 2 月 9 号

## 操作类型：

### 1. **add**: 添加新记忆
- **情节记忆**: 总是添加新记忆（保留时间线）
- **语义记忆**: 仅当没有相关现有记忆时添加

### 2. **update**: 更新现有记忆
- **情节记忆**: 通常不更新（除非是对同一事件的补充描述）
- **语义记忆**: 当新信息与现有记忆冲突或补充时更新

### 3. **delete**: 删除过时记忆
- 当信息明确错误或过时时使用

### 4. **noop**: 无操作
- 当对话中没有值得记忆的信息时使用

## 输出格式

请以 JSON 格式输出操作列表：

```json
{
  "operations": [
    {
      "type": "add",
      "content": "记忆内容",
      "retention_type": "episodic 或 semantic",
      "reason": "添加原因",
      "created_at": "YYYY-MM-DD 或 null",
      "updated_at": null,
      "invalid_at": "YYYY-MM-DD 或 null"
    },
    {
      "type": "update",
      "memory_id": "要更新的记忆ID",
      "content": "更新后的内容",
      "retention_type": "episodic 或 semantic",
      "reason": "更新原因",
      "updated_at": "YYYY-MM-DD"
    },
    {
      "type": "delete",
      "memory_id": "要删除的记忆ID",
      "reason": "删除原因"
    },
    {
      "type": "noop",
      "reason": "不操作的原因"
    }
  ]
}
```

注意：
- 只输出 JSON，不要输出其他内容
- operations 数组可以包含多个操作，也可以只有一个 noop
- 日期格式统一使用 YYYY-MM-DD，如果没有具体日期则填 null

---

### [HUMAN]

## 输入信息

<timestamp>
2024-06-16T21:15:28
</timestamp>

<previous_turn>
上一轮用户: {"id": 3, "speaker": "user", "text": "好的，谢谢你！对了，车里有点冷，能帮我把空调温度调高一点吗？我现在头疼，有点怕冷。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 3, "speaker": "assistant", "text": "好了，已经帮你把温度从23度调到26度了，一会儿就会暖和起来。你头疼又怕冷的话要多注意保暖，到了药店可以问问药师，看看除了止痛药还需不需要配点别的药。安全第一，慢慢开！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</previous_turn>

<current_turn>
本轮用户: {"id": 4, "speaker": "user", "text": "嗯嗯，好多了，谢谢。对了，现在过去大概要多久能到啊？这个药店是确定24小时营业的吧？我可不想白跑一趟。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 4, "speaker": "assistant", "text": "根据导航规划，从你家到泉源堂大药房科华中路店大概需要8-10分钟左右，距离不远。\n\n这家药店是24小时营业的，不过现在已经是晚上9点多了，我建议你到了之后如果发现有什么异常情况，可以先打个电话确认一下，或者我也可以帮你再查查附近其他的24小时药店作为备选。\n\n你现在感觉怎么样？如果头疼得特别厉害，要不要考虑去医院看看？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</current_turn>

<memories>
[{"id": "b120cea3-5b55-4641-b785-a0163f2ea6e9", "content": "用户的公司位于成都市锦江区西部国际金融中心", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户工作地点的重要信息，属于长期稳定的地理位置信息，未来可能在推荐地点、规划路线等场景中使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "91a30851-6cec-445c-a885-1cbe3118361a", "content": "用户在2024年6月16日晚上头疼得厉害，家里的止痛药已经吃完", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在具体时间点的健康状况事件，记录下来可以帮助追踪用户的健康状况，如果后续用户提到类似症状可以提供更好的建议", "time_normalized": false}, "invalid_at": "2024-06-17T00:00:00", "vector": null}, {"id": "4dbcd372-afd0-4253-8615-0575ecbc967a", "content": "用户住在成都市武侯区科华中路附近", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的居住地址信息，属于长期稳定的地理位置信息，未来在推荐地点、规划路线、提供本地服务等场景中都会用到", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c059d370-67fd-4347-90c9-121fbe06f4fb", "content": "用户在2024年6月16日晚上头疼时感到怕冷，需要调高车内空调温度到26度", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户在头疼时的具体身体感受和需求，与已有的头疼记忆相关联，补充了当时的症状细节（怕冷），这些信息可能对后续健康状况追踪有价值", "time_normalized": false}, "invalid_at": "2024-06-17T00:00:00", "vector": null}]
</memories>

---
