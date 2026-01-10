# Manager Prompt #9

- **Agent**: manager
- **ID**: 9
- **Time**: 2026-01-10 11:08:34
- **Session**: 2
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
2024-06-16T18:15:27
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 4, "speaker": "user", "text": "嗯，搬家确实挺累的，光想想要搬那么多东西就头疼。对了面壁同学，你帮我放点轻松的音乐吧，开了一天会又来取包裹，有点疲惫。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 4, "speaker": "assistant", "text": "正在为您播放轻松的音乐...已为您打开放松歌单，里面有周杰伦、林俊杰的歌曲，还有一些舒缓的流行音乐，希望能帮您缓解疲劳。搬家确实挺辛苦的，您先放松一下，明天我会提前提醒您挪车的。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"playlist": "放松歌单", "reason": "用户工作疲惫需要放松"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 5, "speaker": "user", "text": "哎，这首歌不错，是周杰伦的吧？感觉好久没听他的现场了。对了面壁同学，明天晚上5点半左右，你记得提醒我一下，我要从绿城西溪诚园这边搬家到滨江区江南大道3889号的新家，搬家公司的货车会过来，我得提前把车挪到路边，别挡着他们进小区装东西。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 5, "speaker": "assistant", "text": "对，正是周杰伦的歌，他的现场确实很精彩。您的搬家提醒我已经设置好了，明天下午5点半会准时提醒您挪车，让搬家货车顺利进入绿城西溪诚园装运家具到滨江区江南大道3889号的新家，您放心吧。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "c04f0749-0c6e-4178-9116-07fd5eaceb06", "content": "用户的家庭地址原为西湖区文三路369号绿城西溪诚园，将于2024年6月17日搬家至滨江区江南大道3889号", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户提供了新的家庭地址信息，需要更新现有的地址记忆。由于搬家即将发生，更新为包含新旧地址和搬家时间的完整信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3e6c53dd-2fa1-407f-8e6a-0f54d2e4e983", "content": "用户下班后喜欢听轻松的流行音乐来放松心情，平时喜欢周杰伦、林俊杰的歌曲，也喜欢欧美流行歌曲和电音", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户提供了更详细的音乐偏好信息，包括具体喜欢的歌手和音乐类型，这是对现有音乐偏好记忆的补充和细化", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "71200c49-a95f-498c-8a2c-c4bfb7eee520", "content": "用户喜欢听适合开车的歌单，偏好节奏感强的音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户询问适合开车的歌单推荐，表明这是一个使用场景偏好，属于可复现的语义记忆，未来在驾车场景中可以主动推荐相应歌单", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "760e3bdb-644f-43ab-b0a7-245259438136", "content": "用户将于2024年6月17日晚上6点左右从绿城西溪诚园搬家到滨江区江南大道3889号，届时会有搬家公司货车到场，需要提前半小时（下午5点半）把车挪到路边以便货车进入。此次搬运的物品包括新家的家具（快递单号SF1234567890）", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户补充了搬家事件的更多细节：明确了提醒时间为提前半小时（5点半），以及说明了取的包裹是新家的家具。这是对同一搬家事件的补充描述，需要更新现有情节记忆", "time_normalized": false}, "invalid_at": "2024-06-17T00:00:00", "vector": null}, {"id": "c6a0fbd5-1231-4730-a89f-93517d584ab0", "content": "用户在2024年6月16日开了一天会，感到疲惫", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到今天开了一天会感到疲惫，这是一个具体时间点发生的事件，属于情节记忆", "time_normalized": false}, "invalid_at": "2024-06-16T00:00:00", "vector": null}]
</MEMORIES>


---
