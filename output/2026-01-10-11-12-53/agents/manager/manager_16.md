# Manager Prompt #16

- **Agent**: manager
- **ID**: 16
- **Time**: 2026-01-10 11:20:22
- **Session**: 3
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
2024-06-17T06:42:18
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 5, "speaker": "user", "text": "隧道我也不太喜欢，尤其是那种比较长的隧道，光线变化大，进去的时候眼睛要适应一下，出来又要适应，开着开着有点晕。还有就是隧道里信号不好，导航有时候会断，我会有点没安全感。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 5, "speaker": "assistant", "text": "明白了，我已经记下您的偏好。长隧道光线变化确实容易让眼睛不舒服，而且信号中断也会影响导航体验。以后为您规划路线时，我会尽量避开高架和隧道，优先推荐地面道路。除了这两种，还有其他需要注意的吗？比如一些特别拥堵的路口或者不好走的路段？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "用户不喜欢走隧道，尤其是长隧道，原因：1)光线变化大，进出隧道时眼睛需要适应，容易感到晕眩 2)隧道内信号不好，导航可能中断，会没有安全感。导航时需避开隧道", "retention_type": "semantic"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 6, "speaker": "user", "text": "嗯，其实我还想避开那种路况复杂的路口，比如文一西路和教工路那个路口，早高峰的时候左转车道特别长，而且经常有电动车横穿，我每次过那里都要特别小心。能不能把这些偏好都更新到导航里？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 6, "speaker": "assistant", "text": "好的，我已经把您的所有导航偏好都更新了：避开高架、避开隧道，还有文一西路和教工路这个复杂路口。以后为您规划路线时，我会优先推荐地面道路，并且绕开这些您不喜欢的路段。这样您开车会更舒心，也更安全。现在要不要我用新的偏好重新规划一下今天去父母家的路线？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_memory", "description": null, "arguments": {"content": "用户希望导航时避开文一西路和教工路路口，该路口早高峰左转车道特别长，且经常有电动车横穿，路况复杂", "retention_type": "semantic"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "068fcf10-6d1f-4af9-877d-5239897988f5", "content": "用户偏好中石化加油站，认为油品更靠谱", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的持续性偏好，属于语义记忆，在未来推荐加油站时可以优先推荐中石化", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4c448dba-8e2a-4851-ac24-422496da3872", "content": "用户在滨江上班", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到去滨江上班，这是一个稳定的工作地点信息，属于语义记忆，未来可用于路线规划、推荐服务等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "619f01bf-6e9b-4cab-ab7f-d04ba9fa4978", "content": "用户上班路上喜欢听轻松舒缓的音乐，偏好纯音乐和轻柔的流行歌，喜欢抒情的慢歌，早高峰开车时需要既不犯困又能保持心情平和的音乐；充电等待时也喜欢听轻松舒缓的音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "用户在充电等待场景下也表达了对轻松音乐的偏好，这补充了现有音乐偏好记忆，使其覆盖更多使用场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "91e0e526-2d1d-4f72-89e1-e21c57d95eff", "content": "用户喜欢谭维维演唱的《如果有来生》", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对特定歌曲和演唱者的喜好，这是一个稳定的音乐偏好，属于语义记忆，未来可用于音乐推荐和歌单定制", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "db4498df-6ddc-4073-933a-15a7f4aa7413", "content": "用户父母家地址：杭州市上城区望江家园东园35幢", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户父母家的地址是稳定的地理信息，属于语义记忆，未来可用于导航、行程规划等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "56e2a91d-3ae4-4111-a7a1-1a17e97548c0", "content": "用户计划2024年6月17日早上8点半从家（西湖区文三路368号华星时代广场）出发去父母家（上城区望江家园东园35幢）", "retention_type": "episodic", "created_at": "2024-06-16T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "补充了出发地的具体地址信息，使这个情节记忆更加完整准确", "time_normalized": false}, "invalid_at": "2024-06-17T00:00:00", "vector": null}, {"id": "25c18f36-af93-426e-b83b-c89b6b932f41", "content": "用户需要在出行前确保车辆充好电，曾因电量不足遇到困扰", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了对出行前充电的重视，这是一个持续性的用车习惯偏好，未来可用于出行前的主动提醒", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fb10b296-b9d9-4d91-b1ae-78b1634d49d0", "content": "用户家庭地址：杭州市西湖区文三路368号华星时代广场", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提供了家庭地址，这是稳定的地理信息，属于语义记忆，未来可用于导航、行程规划、充电桩推荐等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4ba605f5-1469-4c66-9369-000203567c03", "content": "用户工作地点在杭州市滨江区网商路附近", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到公司在滨江区网商路附近，这是对现有'用户在滨江上班'记忆的补充，提供了更具体的位置信息，属于语义记忆", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f699e957-08b3-49e5-b428-20708389b1b8", "content": "2024年6月17日是假期最后一天，用户预期路上会很堵", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到今天是假期最后一天，这是一个具体时间点的情境信息，属于情节记忆，可以帮助理解用户当天的出行背景", "time_normalized": false}, "invalid_at": "2024-06-17T00:00:00", "vector": null}, {"id": "ae5165ab-143f-4b19-9d23-a9e64aab0238", "content": "用户上班去滨江时经常在复兴大桥段遇到早高峰堵车", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到平时上班经常遇到的堵车问题，这是一个持续性的通勤痛点，属于语义记忆，未来可用于路线规划时主动避开该路段或提供绕行建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d93fc105-3e47-43ad-ab4f-90f19ceba0e7", "content": "用户开车比较谨慎，不喜欢走高架（车速快、变道频繁、压力大）和隧道（尤其是长隧道，光线变化大导致眼睛不适、容易晕眩，且信号不好导航会断、缺乏安全感），导航时偏好地面道路", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户在本轮对话中补充了对隧道的驾驶偏好，这与现有的高架偏好记忆属于同一类别（导航路线偏好），应该合并更新以保持记忆的完整性和一致性", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>


---
