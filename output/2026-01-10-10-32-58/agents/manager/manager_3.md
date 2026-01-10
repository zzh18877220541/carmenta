# Manager Prompt #3

- **Agent**: manager
- **ID**: 3
- **Time**: 2026-01-10 10:34:28
- **Session**: 2
- **Turn**: 3

---

## Prompt Content

### [HUMAN]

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

以下是当前对话时间、上一轮对话（作为上下文）、本轮对话以及当前所有记忆：

<TIME>
2024-06-16T07:52:18
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 2, "speaker": "user", "text": "哦对，我预约的是今天上午10点，在滨江区的宝马4S店，想试驾新款的X3。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 2, "speaker": "assistant", "text": "好的，我记下了！今天上午10点在滨江区宝马4S店试驾新款X3。现在是7点52分，距离预约还有2小时左右，需要我帮您规划一下去4S店的路线吗？这样可以预留足够的时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"type": "schedule", "content": "用户预约今天上午10点在滨江区宝马4S店试驾新款X3"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 3, "speaker": "user", "text": "好的，麻烦帮我导航过去吧。我想早点到，路上时间够吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 3, "speaker": "assistant", "text": "正在为您规划前往滨江区宝马4S店的路线...已规划完成！根据您的偏好避开了高速，全程约35分钟，预计8点半左右到达，时间非常充裕，您可以提前熟悉一下店里的环境。现在出发正合适！", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "滨江区宝马4S店", "route_preference": "avoid_highway"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "6bdc7874-6868-4f1e-bb57-f9e4e3753c67", "content": "用户偏好在路线规划时避开高架和隧道，认为这些路段在上下班时间特别容易拥堵", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2026-01-09T18:37:53.252066", "metadata": {"reason": "这是用户的一个持续性导航偏好，不限于某个具体时间点，会在未来多次路线规划中使用。虽然助手调用了save_memory工具，但记忆系统需要独立保存此偏好信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "aa17ba3e-0552-4e44-852f-172f92f8e6c1", "content": "浙江省人民医院停车比较紧张，特别是上午就诊高峰期，地下车库入口在朝晖路那边相对好停，建议提前半小时到达", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2026-01-09T18:37:53.252099", "metadata": {"reason": "这是关于浙江省人民医院停车情况的知识性信息，属于可复用的地点特征，未来如果再去该医院可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c783a7c1-e0fe-41ca-a7a6-465c74850d3b", "content": "用户偏好在路线规划时不走高速，选择普通道路", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": "2026-01-09T18:37:53.252121", "metadata": {"reason": "这是用户的一个持续性导航偏好，类似于已有的避开高架隧道偏好，属于可在未来多次路线规划中使用的语义记忆。虽然助手调用了导航工具，但记忆系统需要独立保存此偏好信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "bdd84460-524b-46ff-9f8f-062836195b19", "content": "用户有一个儿子，今年9岁，上三年级，对航天非常感兴趣，学校科学课正在学习神舟飞船，梦想长大后当航天员；最近数学成绩有所下滑，做题时容易粗心大意", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "补充儿子的学习状况信息，数学粗心是一个持续性的学习特征，未来在教育建议和学习辅导方面有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "09efc4a9-4fea-4ffa-b30f-568a8cddd1f7", "content": "用户计划在2024年6月22日2024年6月22日（周六）带儿子去浙江省科技馆参观航天航空展区", "retention_type": "episodic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户明确确定了具体日期（这周六）和地点（省科技馆），需要更新之前模糊的周末计划为具体的行程安排", "time_normalized": true}, "invalid_at": "2024-06-23T00:00:00", "vector": null}, {"id": "84296d93-6857-4398-8e43-5a6bfdba039e", "content": "用户预约在2024年6月16日上午10点，在滨江区宝马4S店试驾新款X3", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在具体时间点的单一事件，属于情节记忆。虽然助手调用了save_memory工具，但记忆系统需要独立保存此预约信息，以便在未来提供相关提醒和服务", "time_normalized": false}, "invalid_at": "2024-06-16T00:00:00", "vector": null}]
</MEMORIES>


---
