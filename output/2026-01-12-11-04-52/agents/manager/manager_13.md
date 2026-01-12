# Manager Prompt #13

- **Agent**: manager
- **ID**: 13
- **Time**: 2026-01-12 11:18:02
- **Session**: 2
- **Turn**: 7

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
上一轮用户: {"id": 6, "speaker": "user", "text": "我家在西湖区文三路那边，离公司也就十几公里。对了，我平时充电有个习惯，一般不会充满，好像说是对电池好？你知道这个吗？我一般充到80%就停了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 6, "speaker": "assistant", "text": "您说得对！确实是这样的，经常充到100%或者完全用空对电池寿命都不太好。您这个习惯挺好的，平时充到80%左右既够日常用，又能延长电池寿命。\n\n不过这次您电量快没了，建议可以充到90%以上，应急情况下偶尔充满也没关系。您平时都是充到80%就停，那这次到了充电站，您打算充到多少呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</previous_turn>

<current_turn>
本轮用户: {"id": 7, "speaker": "user", "text": "这次先充到90%吧，反正明天周一还得来公司，到时候在公司充电桩补一下就行。诶对了，现在还有多久能到充电站？我看这电量显示还剩不到15%了，有点虚", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 7, "speaker": "assistant", "text": "您别担心，15%的电量足够到充电站的！根据导航显示，预计18:45左右就能到网易大厦二期地下停车场的充电站，也就是大概20多分钟的样子。这点距离完全够用，您放心开就行！\n\n到了之后找到特来电的快充桩，充到90%应该也就半个多小时，不会耽误您太多时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</current_turn>

<memories>
[{"id": "e9b99011-7297-492a-94aa-06659c483570", "content": "用户已经购买并使用电动车，之前关注过电动车的成本优势（市区通勤油费一千多vs电费两三百），身边有多位同事也已换电动车", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户已经从考虑购买电动车变为实际使用电动车，需要更新记忆以反映当前状态", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "489092f2-fe0c-40f1-a6d7-70f9615fa6ad", "content": "用户开的是电动车，在杭州工作，公司位于滨江区网商路附近", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户提到「刚从公司出来」且位置在滨江区网商路，这是关于用户工作地点的稳定信息，应该更新到现有的位置记忆中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0bcf1769-828d-4051-b284-4719e27b0bb4", "content": "用户偏好使用充电功率高的快充桩", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对高功率快充桩的偏好（「充电功率高一点的」），这是一个可复现的使用偏好，未来在推荐充电站时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f7b8571c-fc43-4850-b681-46cfe9cdd994", "content": "用户对电动车有电量焦虑，担心充电站不可用而白跑一趟", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了对电动车使用的真实感受：平时开着爽但偶尔有电量焦虑，这是一个持续性的心理特征，可以帮助未来更好地理解用户需求并提供针对性建议（如提前提醒充电、推荐可靠充电站等）", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7d8eb171-8735-4352-87b7-69f19fa52f9e", "content": "用户在2024年6月16日因电量不足前往网商路599号网易大厦二期地下停车场的特来电超级快充站充电", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个具体时间点发生的充电事件，记录用户的充电行为和地点偏好，可用于分析用户的充电习惯和常用充电站", "time_normalized": false}, "invalid_at": "2024-06-16T00:00:00", "vector": null}, {"id": "d705d84e-ac97-475e-8321-6249ac4ba57e", "content": "用户平时在公司和家里的充电桩充电，基本够用", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的常规充电习惯，是一个稳定的行为模式，对未来了解用户充电需求有价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f286f34f-a474-4491-b295-7644c1579dcb", "content": "用户父母住在杭州拱墅区", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户家庭成员居住地的稳定信息，未来可用于路线规划和充电提醒", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d15419fb-62c0-4b56-a0aa-9fb5482914e8", "content": "用户在2024年6月16日去拱墅区父母家，来回多开了不少路导致电量不足", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个具体时间点发生的事件，记录了导致本次充电需求的原因", "time_normalized": false}, "invalid_at": "2024-06-16T00:00:00", "vector": null}, {"id": "b15f7697-d895-46d8-8de0-f15fb3f946d2", "content": "用户家住在杭州西湖区文三路附近，离公司约十几公里", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户居住地的稳定信息，对未来路线规划、充电站推荐等场景有价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0ad4a5e4-6371-4f3d-9e0d-1f739e6b0da7", "content": "用户有保护电池的充电习惯，平时充电一般充到80%就停止，不会充满", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的一个持续性充电偏好和习惯，未来在充电建议和电池管理方面可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

---
