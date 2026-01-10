# Manager Prompt #9

- **Agent**: manager
- **ID**: 9
- **Time**: 2026-01-10 11:16:58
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
2024-06-16T08:27:18
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 2, "speaker": "user", "text": "我现在在滨江区网商路附近，就是公司这边。家的地址是西湖区文三路368号华星时代广场。你先帮我找找附近能快充的桩吧，我这电量确实有点急。对了，明天早上8点半我要从家里，就是文三路368号华星时代广场那边出发，去父母家，地址是上城区望江家园东园35幢，你到时候提前提醒我充好电再出门。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 2, "speaker": "assistant", "text": "好的，我已经为您设置了明天早上7点半的充电提醒，确保您8点半从文三路368号出发去望江家园东园35幢时有足够的电量。现在正在为您查找滨江区网商路附近的快充桩...已找到，最近的是网商路地铁站旁的国家电网充电站，距离您约800米，有6个空闲的直流快充桩，充电功率120kW。我现在帮您导航过去吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "去父母家前充电提醒", "schedule_time": "2024-06-17 07:30:00", "description": "明天早上8点半从家（西湖区文三路368号华星时代广场）出发去父母家（上城区望江家园东园35幢），请提前充好电"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 3, "speaker": "user", "text": "好，那就导航去网商路地铁站那个充电站吧，麻烦帮我规划一下最快的路线，我得赶紧把电充上。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 3, "speaker": "assistant", "text": "好的，正在为您规划去网商路地铁站充电站的最快路线...已规划完成，全程约2.3公里，预计5分钟到达，目前路况畅通。现在就出发，很快就能充上电了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "网商路地铁站国家电网充电站", "route_preference": "最快"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "068fcf10-6d1f-4af9-877d-5239897988f5", "content": "用户偏好中石化加油站，认为油品更靠谱", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的持续性偏好，属于语义记忆，在未来推荐加油站时可以优先推荐中石化", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4c448dba-8e2a-4851-ac24-422496da3872", "content": "用户在滨江上班", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到去滨江上班，这是一个稳定的工作地点信息，属于语义记忆，未来可用于路线规划、推荐服务等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "619f01bf-6e9b-4cab-ab7f-d04ba9fa4978", "content": "用户上班路上喜欢听轻松舒缓的音乐，偏好纯音乐和轻柔的流行歌，喜欢抒情的慢歌，早高峰开车时需要既不犯困又能保持心情平和的音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户提供了更详细的音乐偏好信息，对现有的音乐偏好记忆进行补充和细化，更新后可以更精准地为用户推荐音乐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "91e0e526-2d1d-4f72-89e1-e21c57d95eff", "content": "用户喜欢谭维维演唱的《如果有来生》", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对特定歌曲和演唱者的喜好，这是一个稳定的音乐偏好，属于语义记忆，未来可用于音乐推荐和歌单定制", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "db4498df-6ddc-4073-933a-15a7f4aa7413", "content": "用户父母家地址：杭州市上城区望江家园东园35幢", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户父母家的地址是稳定的地理信息，属于语义记忆，未来可用于导航、行程规划等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "56e2a91d-3ae4-4111-a7a1-1a17e97548c0", "content": "用户计划2024年6月17日早上8点半从家（西湖区文三路368号华星时代广场）出发去父母家（上城区望江家园东园35幢）", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "补充了出发地的具体地址信息，使这个情节记忆更加完整准确", "time_normalized": false}, "invalid_at": "2024-06-17T00:00:00", "vector": null}, {"id": "25c18f36-af93-426e-b83b-c89b6b932f41", "content": "用户需要在出行前确保车辆充好电，曾因电量不足遇到困扰", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了对出行前充电的重视，这是一个持续性的用车习惯偏好，未来可用于出行前的主动提醒", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fb10b296-b9d9-4d91-b1ae-78b1634d49d0", "content": "用户家庭地址：杭州市西湖区文三路368号华星时代广场", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提供了家庭地址，这是稳定的地理信息，属于语义记忆，未来可用于导航、行程规划、充电桩推荐等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4ba605f5-1469-4c66-9369-000203567c03", "content": "用户工作地点在杭州市滨江区网商路附近", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到公司在滨江区网商路附近，这是对现有'用户在滨江上班'记忆的补充，提供了更具体的位置信息，属于语义记忆", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>


---
