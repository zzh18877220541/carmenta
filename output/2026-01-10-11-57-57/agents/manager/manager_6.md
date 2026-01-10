# Manager Prompt #6

- **Agent**: manager
- **ID**: 6
- **Time**: 2026-01-10 12:00:16
- **Session**: 1
- **Turn**: 6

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
2024-06-15T08:42:36
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 5, "speaker": "user", "text": "我平时喜欢听轻音乐和民谣，像赵雷、陈粒那种，或者纯音乐也行。这种天气开车确实需要放松点，但也不能太催眠，你有什么推荐吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 5, "speaker": "assistant", "text": "明白了，您喜欢赵雷、陈粒这种风格。考虑到现在是冰雪路况，我给您推荐一些舒缓但不会太催眠的民谣和轻音乐，既能帮您放松紧张情绪，又能保持适度的注意力。正在为您播放适合当前驾驶场景的音乐...已开始播放，音量已调到合适档位，祝您安全驾驶。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"genre": "轻音乐/民谣", "artist": "赵雷/陈粒", "mood": "舒缓放松"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 6, "speaker": "user", "text": "好的，那就按这个风格来吧。以后下雪天开车的时候，你能不能记住自动给我放这类音乐？每次都要说一遍还挺麻烦的", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 6, "speaker": "assistant", "text": "好的，我已经记住了。以后遇到冰雪天气驾驶时，我会自动为您播放轻音乐和民谣风格的歌曲，既能帮您放松又不会影响注意力。您专心开车就好，安全第一。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "用户希望在冰雪天气驾驶时自动播放轻音乐和民谣（如赵雷、陈粒风格），要求舒缓但不催眠，能放松心情又保持注意力", "retention_type": "semantic", "metadata": {"reason": "用户明确要求在特定场景（冰雪天气驾驶）下自动播放特定风格的音乐，这是一个场景化的个性化偏好设置", "scene": "冰雪天气驾驶"}}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "0cfdd304-b994-4305-9805-6b617ab7adea", "content": "用户在2024年6月15日遇到路面结冰情况", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个具体时间点发生的单一事件，记录用户遇到的路况情况，可能对后续安全提醒有参考价值", "time_normalized": false}, "invalid_at": "2024-06-15T00:00:00", "vector": null}, {"id": "7e09760c-71d0-44d9-8f51-073988fbcf4b", "content": "用户车上配有防滑链，但不确定使用时机", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户车辆配置的持续性信息，属于稳定的事实知识，未来在类似路况下可以提供针对性建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f699b2ac-a144-4401-bafa-24b7cc5213cf", "content": "用户在2024年6月15日驾驶时遇到挡风玻璃起雾和车内温度低的问题", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个具体时间点发生的单一事件，记录用户在冰雪天气驾驶时遇到的具体问题，与已有的路面结冰情节记忆形成完整的事件链", "time_normalized": false}, "invalid_at": "2024-06-15T00:00:00", "vector": null}, {"id": "cdd75882-c3aa-4737-9294-e6669f6b0f75", "content": "用户在紧张的驾驶情况下（如恶劣天气）喜欢通过听舒缓音乐来放松", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的一个持续性偏好，表明用户在特定驾驶场景下的放松方式，未来在类似情况下可以主动提供音乐建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4dc8841e-65cf-484d-b721-70c9bce1f6a6", "content": "用户喜欢听轻音乐和民谣，喜欢的歌手包括赵雷、陈粒，也喜欢纯音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的音乐偏好，属于持续性的兴趣爱好，未来可以用于音乐推荐和个性化服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3d8831d8-8c5e-4203-92fa-6318f613d644", "content": "用户在开车时偏好舒缓但不太催眠的音乐，需要在放松和保持注意力之间取得平衡", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户在驾驶场景下对音乐的具体要求，体现了安全意识，可以与已有的'紧张驾驶时听舒缓音乐'记忆形成补充，未来推荐音乐时需要考虑这个平衡点", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>


---
