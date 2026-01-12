# Manager Prompt #6

- **Agent**: manager
- **ID**: 6
- **Time**: 2026-01-12 11:08:48
- **Session**: 1
- **Turn**: 6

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
2024-06-15T10:23:45
</timestamp>

<previous_turn>
上一轮用户: {"id": 5, "speaker": "user", "text": "说起加油，我有时候也在想，要是当初买了纯电车会不会更方便一些？你看我这特斯拉Model Y虽然不是燃油车，但每次找加油站还是挺麻烦的。电动车直接在家充电或者在公司充，感觉补能体验应该会好很多吧？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 5, "speaker": "assistant", "text": "哈哈，您说的特斯拉Model Y可是纯电动车啊，不需要加油的。我看您刚才说油箱60升、要加95号汽油，您实际开的应该是燃油车或者混动车吧？能跟我确认一下您的车具体是什么型号吗？\n\n不过您说的电动车补能体验确实有优势，在家充电或者公司充电确实方便，不用专门跑加油站。但电动车也有自己的痛点，比如长途出行要规划充电桩，快充也得半小时起步，不像加油几分钟就搞定。各有利弊吧，关键看您的用车场景。您平时主要是市区通勤还是经常跑长途？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</previous_turn>

<current_turn>
本轮用户: {"id": 6, "speaker": "user", "text": "哈哈，你说得对，我口误了。我这车确实是燃油车，不是特斯拉。不过我确实挺关注电动车的，身边好几个同事都换了电动车。他们说市区通勤的话，电动车成本确实低很多，我算了一下，我每个月光油费就得一千多，要是换电动车充电可能就两三百块钱。而且现在充电桩也越来越多了，你觉得从长远来看，电动车会不会完全取代燃油车？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 6, "speaker": "assistant", "text": "这个问题挺有意思的。从趋势上看，电动化肯定是大方向，尤其是在中国这样政策支持力度大、充电基础设施建设快的市场。但\"完全取代\"可能还需要比较长的时间。\n\n您刚才提到的使用成本确实是电动车的一大优势,市区通勤的话电费比油费便宜太多了。而且电动车加速快、静音好、保养简单,这些都是实实在在的好处。\n\n不过燃油车也还有自己的优势:\n- **补能速度快**,加油几分钟搞定,长途出行不用焦虑\n- **基础设施成熟**,加油站到处都是\n- **适应性强**,极寒极热天气对续航影响小\n\n我觉得未来可能会是这样:城市通勤为主的用户会越来越多选择电动车,而经常跑长途、对补能时间敏感的用户可能还会保留燃油车或者选择增程式、插电混动这种折中方案。\n\n对了,咱们快到壳牌加油站了,您是准备加满吗?按55升左右算的话,大概得四五百块钱。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</current_turn>

<memories>
[{"id": "12b3e95a-8511-4ed5-be56-7b5e515c4f82", "content": "用户更习惯去壳牌加油站加油", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的一个持续性偏好，在未来需要推荐加油站时可以优先推荐壳牌", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e101946d-9e54-46dd-9f21-794fa7a27dde", "content": "用户的车加95号汽油", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户车辆的稳定信息，在未来推荐加油站或提供相关服务时需要考虑95号汽油的供应", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e67444c3-4dcb-41a6-a073-1b784809b55c", "content": "用户的车油箱容量是60升", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户车辆的稳定信息，在未来估算加油量、油耗等场景中会用到", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "e9b99011-7297-492a-94aa-06659c483570", "content": "用户曾考虑过购买纯电车，认为电动车在家或公司充电会更方便", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这反映了用户对电动车的态度和购车考虑因素，在未来讨论换车、用车体验等话题时有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "13294b67-f4c4-45f2-8bec-938c3c1a0b40", "content": "用户认为找加油站比较麻烦，对补能便利性有较高要求", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的一个痛点和偏好，在推荐服务或讨论用车体验时可以作为参考", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

---
