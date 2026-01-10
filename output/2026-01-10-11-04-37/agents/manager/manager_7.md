# Manager Prompt #7

- **Agent**: manager
- **ID**: 7
- **Time**: 2026-01-10 11:07:46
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
2024-06-16T18:15:27
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 2, "speaker": "user", "text": "SF1234567890，顺丰的。对了顺便跟你说一下，明天晚上6点左右我要搬家，从现在住的绿城西溪诚园搬到滨江区江南大道3889号的新家，到时候会有搬家公司的货车过来，你帮我记一下，提醒我提前把车挪到路边好让货车进来。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 2, "speaker": "assistant", "text": "正在为您查询顺丰快递SF1234567890的物流信息...已查到，您的包裹目前在驿站待取，可以直接去取件了。另外，我已经帮您记下明天晚上6点左右搬家的事情，会提前提醒您把车从绿城西溪诚园挪到路边，方便搬家货车进入。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "express_tracking", "description": null, "arguments": {"tracking_number": "SF1234567890", "courier_company": "顺丰"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 3, "speaker": "user", "text": "好的，那我先去取了。对了，这次取的是新家的一些家具，正好明天晚上6点左右要搬过去。新家在滨江区江南大道3889号，搬家公司的货车会过来，你到时候提前半小时提醒我把车挪到路边，别挡着货车进小区。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 3, "speaker": "assistant", "text": "好的，我已经帮您设置了明天（6月17日）下午5点半的提醒，会提前半小时通知您把车挪到路边，方便搬家货车进入绿城西溪诚园装运家具。您现在可以先去取包裹了，注意后备箱空间哦。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "搬家挪车提醒", "datetime": "2024-06-17 17:30:00", "description": "搬家公司货车即将到达绿城西溪诚园，需要把车挪到路边，方便货车进入小区装运家具到滨江区江南大道3889号新家"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "c04f0749-0c6e-4178-9116-07fd5eaceb06", "content": "用户的家庭地址原为西湖区文三路369号绿城西溪诚园，将于2024年6月17日搬家至滨江区江南大道3889号", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户提供了新的家庭地址信息，需要更新现有的地址记忆。由于搬家即将发生，更新为包含新旧地址和搬家时间的完整信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3e6c53dd-2fa1-407f-8e6a-0f54d2e4e983", "content": "用户下班后喜欢听轻松的流行音乐来放松心情，平时喜欢周杰伦、林俊杰的歌曲，也喜欢欧美流行歌曲和电音", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户提供了更详细的音乐偏好信息，包括具体喜欢的歌手和音乐类型，这是对现有音乐偏好记忆的补充和细化", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "71200c49-a95f-498c-8a2c-c4bfb7eee520", "content": "用户喜欢听适合开车的歌单，偏好节奏感强的音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户询问适合开车的歌单推荐，表明这是一个使用场景偏好，属于可复现的语义记忆，未来在驾车场景中可以主动推荐相应歌单", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "760e3bdb-644f-43ab-b0a7-245259438136", "content": "用户将于2024年6月17日晚上6点左右从绿城西溪诚园搬家到滨江区江南大道3889号，届时会有搬家公司货车到场，需要提前把车挪到路边以便货车进入", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个具体时间点发生的搬家事件，包含明确的时间、地点和需要执行的行动（挪车），属于典型的情节记忆，需要在事件发生前提醒用户", "time_normalized": false}, "invalid_at": "2024-06-17T00:00:00", "vector": null}]
</MEMORIES>


---
