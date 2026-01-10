# Manager Prompt #15

- **Agent**: manager
- **ID**: 15
- **Time**: 2026-01-09 17:17:34
- **Session**: 4
- **Turn**: 2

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
2024-06-18T15:42:27
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 1, "speaker": "user", "text": "面壁同学，今天天气不错，我想出去随便开开车放松一下，你能帮我推荐个风景好的路线吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 1, "speaker": "assistant", "text": "好的，很高兴为您推荐兜风路线！我看您家在古墩路附近，公司在滨江区，周边确实有不少风景不错的路线。不过想先确认一下，您想开多久呢？另外您更喜欢什么样的风景，比如湖景、山景还是田园风光？这样我能给您推荐更合适的路线。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "ask_user", "description": null, "arguments": {"question": "您想开多久呢？另外您更喜欢什么样的风景，比如湖景、山景还是田园风光？", "reason": "需要了解用户偏好的驾驶时长和风景类型，以便推荐合适的兜风路线"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 2, "speaker": "user", "text": "嗯，我想开个一小时左右吧，不要太远。风景的话，我比较喜欢湖景，看着水面会让人心情舒畅。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 2, "speaker": "assistant", "text": "正在为您规划路线...已为您找到一条很适合的湖景兜风路线！推荐您从古墩路出发，沿着天目山路往西湖方向开，经过西溪湿地，然后沿着杨公堤、北山街绕西湖一圈，全程大约50分钟，沿途可以欣赏西溪湿地和西湖的湖光山色，非常惬意。现在为您启动导航，祝您兜风愉快！", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "西湖", "route_preference": "风景优美"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "f6ff4a6a-e5f0-4fa9-8238-6b9a7fbe2864", "content": "用户有山姆会员店的会员资格，会去山姆会员店购物", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到要去山姆会员店购物，说明用户是山姆会员店的会员，这是一个持续性的用户特征信息，未来可能用于推荐购物地点或规划路线", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "af6b8751-1a41-44b3-9d4f-7e15009e590c", "content": "用户的公司在滨江区", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到现在在滨江区公司，这是一个稳定的地理位置信息，未来可用于路线规划、通勤建议等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1e07add1-6463-4b1c-8c9d-1b5f932e36aa", "content": "用户的家在古墩路山姆会员店附近", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到古墩路山姆离家近，这是关于用户居住地的重要位置信息，未来可用于路线规划、推荐服务等", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4a61a10c-5b90-44d2-8a0a-12e109b156a9", "content": "用户常去的星巴克门店：西湖银泰店（杭州市西湖区延安路530号西湖银泰城1层）", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户主动提到这家星巴克门店，表明可能是常去的地点，这是一个持续性的偏好信息，未来可用于推荐附近服务、规划路线等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "6be5d83a-63dd-4369-a965-e0d89c073c9c", "content": "用户的饮食偏好：喜欢清淡口味，喜欢粤菜、日料、江浙菜；不喜欢太辣的川菜湘菜，不喜欢油太重的菜", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户明确表达的饮食偏好和口味特征，属于长期稳定的个人特征，未来在推荐餐厅、点餐建议等场景中有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7b46a5e8-970a-46da-9ce7-46eeabec656b", "content": "用户注重健康饮食，偏好低热量、高纤维的食物选择（如燕麦奶、全麦面包等）", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户主动强调自己的饮食是健康选择，并详细说明了选择燕麦拿铁和全麦三明治的健康考量，这反映了用户持续性的健康饮食偏好，未来可用于餐饮推荐、饮食建议等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7c124ca8-dd76-4f6b-9d8f-ee00513aa8c7", "content": "用户每周去瑜伽馆锻炼", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到每周去瑜伽馆锻炼，这是一个持续性的运动习惯，未来可用于健康建议、日程规划、周边服务推荐等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "a396b775-96af-44be-bc0b-83423b5d5981", "content": "用户久坐办公室工作，因此注重通过饮食控制和运动来保持健康", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到久坐办公室需要控制饮食和运动，这是关于用户工作状态和健康管理理念的重要信息，可用于健康建议、生活方式推荐等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "189866f2-37aa-4ff5-b12b-4ecfb784d83c", "content": "用户对燕麦奶的口感不太习惯，觉得与牛奶有区别", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到燕麦奶口感不太习惯，这是关于用户饮品偏好的细节信息，未来在推荐饮品时可以作为参考", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>


---
