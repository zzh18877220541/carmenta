# Manager Prompt #5

- **Agent**: manager
- **ID**: 5
- **Time**: 2026-01-09 17:57:46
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
2024-06-16T08:27:35
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 2, "speaker": "user", "text": "好的，帮我开启雪地模式吧。我现在已经把速度降下来了，但还是感觉方向盘有点飘，是不是还需要注意什么？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 2, "speaker": "assistant", "text": "正在为您开启雪地模式...已开启成功！方向盘发飘是因为轮胎抓地力不足，您要注意保持双手握稳方向盘，转向时动作要轻柔缓慢，千万别猛打方向。还有，尽量沿着前车的车辙走，那里的冰面被压实了会更安全一些。另外保持足够的车距，至少是平时的2-3倍，给自己留出足够的反应时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"part": "driving_mode", "action": "set", "value": "snow_mode"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 3, "speaker": "user", "text": "雪地模式已经开了，我想问一下，我车上有防滑链，这种情况需要装上吗？还是说雪地模式就够了？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 3, "speaker": "assistant", "text": "雪地模式在一般的冰雪路面已经够用了，它会调整车辆的牵引力控制和动力输出。不过如果冰层特别厚，或者您需要爬坡、长距离行驶在结冰路面，建议还是装上防滑链更保险。防滑链能大幅提升轮胎抓地力，尤其是在急刹车和上坡时效果明显。装的话记得装在驱动轮上，装好后先低速试驾一小段，确认没有异响。对了，装了防滑链后车速不要超过40公里每小时哦。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "101b8909-b2f5-4204-81fc-4f849dcb38e8", "content": "用户喜欢川菜，但偏好不要太辣、相对清淡的口味", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户对川菜口味的持续性偏好，属于饮食习惯的语义记忆，未来推荐餐厅时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c522f909-7f1b-4d89-b57a-c44d6e5c5698", "content": "用户在2024年6月16日遇到路面结冰、车辆打滑的情况，已开启雪地模式并降低车速，方向盘有发飘现象", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "补充同一事件的后续处理细节，用户已采取应对措施（开启雪地模式、降低车速），这些是对原有情节记忆的完善", "time_normalized": false}, "invalid_at": "2024-06-16T00:00:00", "vector": null}]
</MEMORIES>


---
