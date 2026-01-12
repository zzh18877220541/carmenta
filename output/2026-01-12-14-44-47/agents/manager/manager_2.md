# Manager Prompt #2

- **Agent**: manager
- **ID**: 2
- **Time**: 2026-01-12 14:45:53
- **Session**: 1
- **Turn**: 2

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
2024-06-15T22:45:32
</timestamp>

<previous_turn>
上一轮用户: {"id": 1, "speaker": "user", "text": "面壁同学，在吗？我现在要从公司开车回家，这么晚了路上会不会有什么需要注意的？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 1, "speaker": "assistant", "text": "在的！这么晚了还在加班辛苦了。夜间驾驶确实需要注意一些事项，比如保持注意力集中、注意车速、留意路况等。\n\n为了给您更好的建议，我需要了解一下：您公司和家的具体位置是哪里呢？这样我可以帮您查看路线情况，包括路程距离、是否有24小时营业的加油站等信息。\n\n另外，如果路程比较远的话，建议您注意休息，感觉疲劳的话可以找安全的地方停车休息一下哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</previous_turn>

<current_turn>
本轮用户: {"id": 2, "speaker": "user", "text": "哦对，我现在在滨江区网商路699号阿里巴巴园区这边，要回西湖区文三路368号东方通信大厦公寓。路程应该不算太远吧？我这车是小鹏P7，电量还剩40%左右，不知道够不够。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 2, "speaker": "assistant", "text": "已经为您规划好路线了！从阿里巴巴园区到文三路东方通信大厦公寓，距离大约15公里左右，正常情况下20-30分钟能到，路程不算远。\n\n关于电量，小鹏P7的NEDC续航大概在500-700公里之间，40%的电量跑15公里是完全没问题的。不过我也帮您查了一下，途经复兴大桥附近有一个特来电24小时超级充电站，如果您担心电量的话可以顺路补一下电。\n\n夜间驾驶的话，有几点需要注意：\n1. **注意车速**，夜间视线不如白天，建议适当降低车速\n2. **正确使用灯光**，会车时记得切换近光灯\n3. **保持注意力**，如果感觉疲劳一定要休息，别硬撑\n4. **注意行人和非机动车**，夜间有些行人穿着不显眼\n\n您现在感觉精神状态怎么样？如果有点困的话，建议先在公司休息一下再出发哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</current_turn>

<memories>
[{"id": "fe5da46f-5447-4760-8ad4-22e822a87863", "content": "用户在2024年6月15日晚上22:45从公司开车回家", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个具体时间点发生的单一事件，属于情节记忆", "time_normalized": false}, "invalid_at": "2024-06-15T00:00:00", "vector": null}, {"id": "987cc5df-6eb1-41f5-8b2e-b046e03831fb", "content": "用户有时会加班到很晚", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "从对话中可以推断用户有加班的工作习惯，这是一个持续性的工作特征", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

---
