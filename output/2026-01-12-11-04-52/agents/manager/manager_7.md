# Manager Prompt #7

- **Agent**: manager
- **ID**: 7
- **Time**: 2026-01-12 11:10:39
- **Session**: 2
- **Turn**: 1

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
2024-06-16T18:23:17
</timestamp>

<previous_turn>
上一轮用户: null
上一轮助手: null
</previous_turn>

<current_turn>
本轮用户: {"id": 1, "speaker": "user", "text": "面壁同学，我车电量快没了，赶紧帮我找找附近哪里有能用的快充桩", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 1, "speaker": "assistant", "text": "找到了！最近的是特来电超级充电站，在深圳湾科技生态园9栋负二层，支持直流快充。我看您目前电量还有78%，要现在给您导航过去吗?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</current_turn>

<memories>
[{"id": "12b3e95a-8511-4ed5-be56-7b5e515c4f82", "content": "用户更习惯去壳牌加油站加油", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的一个持续性偏好，在未来需要推荐加油站时可以优先推荐壳牌", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e101946d-9e54-46dd-9f21-794fa7a27dde", "content": "用户的车加95号汽油", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户车辆的稳定信息，在未来推荐加油站或提供相关服务时需要考虑95号汽油的供应", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e67444c3-4dcb-41a6-a073-1b784809b55c", "content": "用户的车油箱容量是60升", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户车辆的稳定信息，在未来估算加油量、油耗等场景中会用到", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e9b99011-7297-492a-94aa-06659c483570", "content": "用户关注电动车，身边有多位同事已换电动车。用户认为电动车市区通勤成本低（每月油费一千多vs电费两三百），对电动车未来发展趋势感兴趣", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "原记忆只记录了用户考虑过购买纯电车，新对话提供了更多信息：用户持续关注电动车、身边同事的影响、具体的成本对比分析，这些都是更有价值的语义信息，应该更新以保持最新状态", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "13294b67-f4c4-45f2-8bec-938c3c1a0b40", "content": "用户认为找加油站比较麻烦，对补能便利性有较高要求", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的一个痛点和偏好，在推荐服务或讨论用车体验时可以作为参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4aada05a-03bd-4ec7-b6df-7eef024649fa", "content": "用户每个月油费支出约一千多元", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的稳定用车成本信息，在未来讨论用车经济性、换车建议等场景中有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

---
