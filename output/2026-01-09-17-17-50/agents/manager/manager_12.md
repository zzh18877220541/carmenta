# Manager Prompt #12

- **Agent**: manager
- **ID**: 12
- **Time**: 2026-01-09 17:23:48
- **Session**: 2
- **Turn**: 7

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
2024-06-16T05:18:22
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 6, "speaker": "user", "text": "对了，一会儿到了新家那边，你能帮我留意一下附近有没有合适临时停车的地方吗？我得来回搬几趟东西，最好是地面的车位，方便装卸。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 6, "speaker": "assistant", "text": "好的，正在帮您搜索江南大道3688号附近的地面停车位...已找到几个合适的位置。新家楼下就有地面临时停车区，另外东侧50米处还有个小型地面停车场，都很方便装卸。到了之后我会提醒您这些位置，您看这样安排可以吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_poi", "description": null, "arguments": {"keyword": "滨江区江南大道3688号附近地面停车场", "location": "滨江区江南大道3688号"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 7, "speaker": "user", "text": "好的，那就麻烦你了。对了，我看现在才5点多，一会儿等7点半搬家公司到老房子那边的时候，我应该能从父母家那边回来吧？你能帮我算算时间吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 7, "speaker": "assistant", "text": "我帮您算一下时间。您现在从父母家出发去新家那边，路程大概28分钟。到了新家后搬运小件物品，假设需要半小时左右，然后再从新家返回老房子绿城西溪诚园，这段路程大约需要25分钟。加起来总共一个半小时左右，现在是5点18分，您最晚6点50左右就能回到老房子，赶在7点半搬家公司到之前完全来得及，时间还挺充裕的。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "898d683a-3422-4dc5-85c8-16b165656ace", "content": "用户的公司是阿里巴巴滨江园区（滨江网商路699号）", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户明确了公司的具体地址是滨江网商路699号，需要更新之前模糊的公司地点信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d6b5c790-e8d3-4a23-afa6-83b7495cccbf", "content": "用户当前（2024年6月15日之前）居住在文三西路588号绿城西溪诚园", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到现在住的地址，这是一个相对稳定的居住信息，属于语义记忆", "time_normalized": false}, "invalid_at": "2024-06-16T00:00:00", "vector": null}, {"id": "00721899-af60-48a7-8f46-63dc15f7cf47", "content": "用户将于2024年6月16日早上7点半搬家，从文三西路588号绿城西溪诚园搬到滨江区江南大道3688号，搬家公司会过来。需要搬运的物品包括：两张床、一套沙发、大件家具和纸箱", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户补充了搬家需要搬运的具体物品清单，这是对同一搬家事件的补充信息，需要更新", "time_normalized": false}, "invalid_at": "2024-06-16T00:00:00", "vector": null}, {"id": "5427a33a-e7ca-4538-b0c3-9f6a7b7ec7ef", "content": "用户从2024年6月16日起居住在滨江区江南大道3688号", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到搬家后的新地址，这是一个相对稳定的居住信息，属于语义记忆", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "ffd9cc3a-89fe-4f5a-88bd-dbc44a1f81b0", "content": "用户希望会议提前半小时提醒，以避免路上堵车迟到", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了对会议提醒时间的偏好（提前半小时），这是一个可能在未来重复使用的偏好设置", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d5fa52dd-85f2-4983-b833-65a387af1380", "content": "用户早高峰通勤时希望避开高架路段，因为高架经常拥堵", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了导航路线规划的偏好，希望以后规划路线时避开高架，这是一个持续性的偏好设置，会在未来多次使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d0e39231-da85-4cd2-9613-0424f94f43ab", "content": "用户在堵车时喜欢听轻松的音乐来缓解烦躁情绪", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户在堵车场景下表达了音乐偏好，这是一个可能在未来类似场景下重复使用的偏好信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "bbd7e884-1df5-4968-8d55-a4c21d01c16f", "content": "用户偏好的空调温度是24度舒适模式", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户要求调节空调到舒服的温度，助手设置为24度舒适模式，这是一个可以在未来使用的温度偏好设置", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "53254081-0eff-4f89-aa2b-fe4c212fa82d", "content": "用户的父母家住在拱墅区莫干山路锦绣新村", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到父母家的地址，这是一个稳定的地理位置信息，未来可能需要用于路线规划或其他场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "92a000fd-14b1-4cc4-9568-c77b1612ab29", "content": "用户的太太（配偶）特别关心家居收纳问题", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到太太关心收纳问题，这是关于家庭成员偏好的稳定信息，未来在提供家居建议时可能有用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e43b2bd3-6499-4e86-a652-7c66291ca203", "content": "用户的新房子（滨江区江南大道3688号）空间比老房子大，但物品较多，特别需要小物件收纳方案", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到新房子的收纳需求特点，这是关于新居住环境的持续性信息，未来提供家居建议时有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "058d15ff-ec4f-4974-8578-0821b33a094f", "content": "用户的太太购买了多种厨房小家电，包括微波炉、空气炸锅、豆浆机等，以及各种锅碗瓢盆", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到太太购买的厨房用品清单，这是关于家庭物品配置的稳定信息，未来在提供厨房收纳或家居建议时有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "a8f02b42-386b-47c0-80e4-3ce53778d2e3", "content": "用户的老房子厨房空间小，物品常堆在台面上，希望在新房子好好规划厨房收纳", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对新房厨房收纳的重视和规划需求，这是一个持续性的家居改善目标，未来提供相关建议时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "bb03dde3-9c14-444c-9f46-37414e1ce0c3", "content": "用户在2024年6月16日搬家时需要来回搬运多趟物品，需要在新家（滨江区江南大道3688号）附近找地面临时停车位方便装卸", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户在搬家当天的具体临时停车需求，是一个发生在特定时间点的单一事件", "time_normalized": false}, "invalid_at": "2024-06-16T00:00:00", "vector": null}]
</MEMORIES>


---
