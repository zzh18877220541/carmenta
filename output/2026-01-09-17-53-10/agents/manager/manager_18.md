# Manager Prompt #18

- **Agent**: manager
- **ID**: 18
- **Time**: 2026-01-09 18:04:39
- **Session**: 5
- **Turn**: 4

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
2024-06-19T08:27:43
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 3, "speaker": "user", "text": "好，那就去最近的车博士吧，麻烦帮我导航过去。对了，现在这个路况怎么样？我这胎压低，想走好走一点的路。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 3, "speaker": "assistant", "text": "正在为您规划前往车博士的路线...已为您规划完成，考虑到您的胎压偏低，我已选择路况较好的路线。建议走天府三街直行，全程平坦少颠簸，距离800米，预计3分钟到达。当前路况良好，一路绿灯。温馨提示：请保持低速行驶，时速不要超过40公里。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "车博士汽车服务中心", "address": "天府三街288号", "route_preference": "避开拥堵路段"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 4, "speaker": "user", "text": "对了面壁同学，我平时开车也不算多，这车子保养方面有什么要特别注意的吗？像胎压这种问题能提前发现吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 4, "speaker": "assistant", "text": "您问得很好！平时用车确实要注意几点：胎压建议每个月自检一次，或者在车机上设置胎压监测提醒，像今天这种情况其实可以提前发现的。另外您说考虑换新能源车，那我也提醒一下，电动车保养比燃油车简单很多，不用换机油，但要注意电池保养——尽量避免长期满电或亏电停放，日常充到80%就够用，这样能延长电池寿命。还有就是冬天续航会打折扣，提前规划充电很重要。您现在这辆宝马5系，建议每5000公里做个常规保养，检查一下刹车油、防冻液这些。前面路口左转就快到车博士了。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "101b8909-b2f5-4204-81fc-4f849dcb38e8", "content": "用户喜欢川菜，但偏好不要太辣、相对清淡的口味", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户对川菜口味的持续性偏好，属于饮食习惯的语义记忆，未来推荐餐厅时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "edb9eb8c-2b93-4d36-963d-fa8345b62e2d", "content": "用户车上配有防滑链", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户车辆配置的长期稳定信息，未来在冰雪天气或类似场景下可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "211b809b-db71-4ad9-b346-b307287b9fc4", "content": "用户有一个女儿", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户家庭成员的长期稳定信息，未来对话中可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b7c3734e-4be7-4a9f-9992-89d6dd614b94", "content": "用户女儿在2024年6月17日发烧", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是发生在具体时间点的健康事件，短期内可能需要跟进关心", "time_normalized": false}, "invalid_at": "2024-06-24T00:00:00", "vector": null}, {"id": "ae4c5ab8-6a90-494c-8ef7-41cfe626af5f", "content": "用户居住在中海名城", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的居住地信息，属于长期稳定的地理位置信息，未来推荐周边服务、餐厅、路线规划等场景都可能用到", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "10e5e0a3-ed5b-48c6-8aa7-1e49f2bb4e04", "content": "用户目前开的是宝马5系燃油版", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户当前车辆的长期稳定信息，未来在推荐车辆、维修保养、路线规划等场景可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7438d477-757e-4249-a9f3-a66fd651254e", "content": "用户正在考虑下一辆车换成新能源车型", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的购车意向和偏好，属于持续性的消费倾向，未来推荐车辆、充电桩、新能源政策等场景可能需要参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4e29267e-e220-4cfd-9374-09ac4dd2385f", "content": "用户了解二环路南四段有商圈，晚上人流量大容易拥堵", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户对成都本地交通状况的认知，属于地理知识类的语义记忆，未来规划路线时可以参考用户的这一认知", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c0b213b1-b379-41b3-b4b0-bf6ab990fd85", "content": "用户车辆在2024年6月19日出现右前轮胎压偏低问题（1.8bar，标准值2.3bar）", "retention_type": "episodic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "这是发生在具体时间点的车辆故障事件，短期内可能需要跟进是否已维修处理，过期时间设定为一周后，届时问题应该已经解决", "time_normalized": false}, "invalid_at": "2024-06-26T00:00:00", "vector": null}, {"id": "e3031ddf-4dcb-4825-b084-8631e34770b7", "content": "用户的公司位于天府三街附近", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到'快到公司了'且当前位置在天府三街，这是关于用户工作地点的长期稳定信息，未来推荐周边服务、路线规划、通勤相关场景都可能用到", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>


---
