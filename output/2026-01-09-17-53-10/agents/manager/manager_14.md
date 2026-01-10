# Manager Prompt #14

- **Agent**: manager
- **ID**: 14
- **Time**: 2026-01-09 18:01:43
- **Session**: 4
- **Turn**: 5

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
2024-06-18T20:23:17
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 4, "speaker": "user", "text": "明天晚上的话，二环路南四段那一带会不会堵？我记得那边好像有个商圈，晚上人挺多的。能不能帮我规划一条避开拥堵的路线？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 4, "speaker": "assistant", "text": "正在为您重新规划避开拥堵的路线...已规划完成！新路线避开了二环路南四段商圈路段，改走内侧道路，全程约13公里，预计需要22分钟。虽然距离稍远一点，但能避开晚高峰的拥堵，反而更快。建议您还是8点20左右出发就可以。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "成都市武侯区二环路南四段88号", "route_preference": "avoid_congestion"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 5, "speaker": "user", "text": "好的，那明天到时候记得提前提醒我一下出发时间，别让我忘了。对了，我想问一下，4S店那边停车方便吗？需要提前了解一下停车位置吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 5, "speaker": "assistant", "text": "好的，我会在明天晚上8点20提前提醒您出发。关于停车的问题，4S店一般都有自己的停车场，而且试驾客户通常可以直接停在展厅门口的访客车位，比较方便。您到了之后可以直接开进去，会有工作人员引导停车位置的，不用担心。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "出发去四川路虎4S店试驾", "time": "2024-06-19 20:20:00", "description": "提前出发去试驾揽胜极光"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "101b8909-b2f5-4204-81fc-4f849dcb38e8", "content": "用户喜欢川菜，但偏好不要太辣、相对清淡的口味", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户对川菜口味的持续性偏好，属于饮食习惯的语义记忆，未来推荐餐厅时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "edb9eb8c-2b93-4d36-963d-fa8345b62e2d", "content": "用户车上配有防滑链", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户车辆配置的长期稳定信息，未来在冰雪天气或类似场景下可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "211b809b-db71-4ad9-b346-b307287b9fc4", "content": "用户有一个女儿", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户家庭成员的长期稳定信息，未来对话中可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b7c3734e-4be7-4a9f-9992-89d6dd614b94", "content": "用户女儿在2024年6月17日发烧", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是发生在具体时间点的健康事件，短期内可能需要跟进关心", "time_normalized": false}, "invalid_at": "2024-06-24T00:00:00", "vector": null}, {"id": "e45e661b-2569-43e8-8638-baf036056af9", "content": "用户在2024年6月19日晚上9点约了四川路虎4S店试驾揽胜极光（对混动版本P300e感兴趣），地址是成都市武侯区二环路南四段88号，建议8点20左右从中海名城出发，已规划避开二环路南四段商圈拥堵的路线（约13公里，预计22分钟）", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "补充试驾行程的路线规划信息，用户特别关注了二环路南四段商圈的拥堵问题并要求规划避堵路线，这是对同一试驾事件的重要补充细节", "time_normalized": false}, "invalid_at": "2024-06-18T00:00:00", "vector": null}, {"id": "ae4c5ab8-6a90-494c-8ef7-41cfe626af5f", "content": "用户居住在中海名城", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的居住地信息，属于长期稳定的地理位置信息，未来推荐周边服务、餐厅、路线规划等场景都可能用到", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "10e5e0a3-ed5b-48c6-8aa7-1e49f2bb4e04", "content": "用户目前开的是宝马5系燃油版", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户当前车辆的长期稳定信息，未来在推荐车辆、维修保养、路线规划等场景可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7438d477-757e-4249-a9f3-a66fd651254e", "content": "用户正在考虑下一辆车换成新能源车型", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的购车意向和偏好，属于持续性的消费倾向，未来推荐车辆、充电桩、新能源政策等场景可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4e29267e-e220-4cfd-9374-09ac4dd2385f", "content": "用户了解二环路南四段有商圈，晚上人流量大容易拥堵", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户对成都本地交通状况的认知，属于地理知识类的语义记忆，未来规划路线时可以参考用户的这一认知", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>


---
