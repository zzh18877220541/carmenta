# Manager Prompt #7

- **Agent**: manager
- **ID**: 7
- **Time**: 2025-12-31 17:10:41
- **Session**: 1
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
- 这条记忆是否在以后存在使用的可能性。如果认为不会使用，则直接输出NoOp

**工具调用与记忆管理**
⚠️ **重要**：即使助手调用了类似 `save_preference`、`save_memory`、`add_schedule` 等"保存"类型的工具，你仍然需要执行记忆操作。
- 工具调用只是助手的**行为模拟**，并没有真正保存到记忆系统
- **你是唯一负责记忆存储的系统**，不要因为看到工具调用就输出 NoOp
- 如果对话中包含有价值的信息，无论助手是否调用了工具，都应该执行相应的记忆操作

## 操作类型：

### 1. **AddMemory**: 添加新记忆
- **情节记忆**: 总是添加新记忆（保留时间线）
    - 情节记忆格式: AddMemory(content="内容", retention_type="episodic", reason="添加原因", create_at="YYYY-MM-DD", update_at=None, invalid_at=“YYYY-MM-DD")
- **语义记忆**: 仅当没有相关现有记忆时添加
    - 语义记忆格式: AddMemory(content="内容", retention_type="episodic", reason="添加原因", create_at="YYYY-MM-DD", update_at=None, invalid_at=None)

### 2. **UpdateMemory**: 更新现有记忆
- **情节记忆**: 通常不更新（除非是对同一事件的补充描述）
- **语义记忆**: 当新信息与现有记忆冲突或补充时更新
- 格式: UpdateMemory(memory_id="现有记忆ID", content="更新后内容", retention_type="semantic", reason="更新原因", update_at="YYYY-MM-DD")

### 3. **DeleteMemory**: 删除过时记忆
- 当信息明确错误或过时时使用
- 格式: DeleteMemory(memory_id="记忆ID", reason="删除原因")

### 4. **NoOp**: 无操作
- 当对话中没有值得记忆的信息时使用
- 格式: NoOp(reason="不操作原因")


请按照以上2步骤仔细分析，先通过可复现性测试分类记忆类型，只允许返回操作指令，不要返回任何其他内容，包括解释或评论。确保每个操作都符合记忆管理原则。
以下是当前对话时间、上一轮对话（作为上下文）、本轮对话以及当前所有记忆：

<TIME>
2024-06-15T18:22:37
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 6, "speaker": "user", "text": "谢谢！对了，这会儿下班路上有点堵，你能不能给我放点轻松的音乐？我想听点民谣或者轻音乐放松一下。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 6, "speaker": "assistant", "text": "好的，正在为您播放轻松的民谣和轻音乐歌单...已开始播放，希望能让您在下班路上放松心情。对了，您平时更喜欢哪位民谣歌手呢？比如赵雷、陈粒这类的，还是更偏爱纯音乐？我可以为您记住偏好，下次直接播放您喜欢的风格。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"singer": "民谣轻音乐歌单"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 7, "speaker": "user", "text": "我比较喜欢赵雷和陈粒的民谣，还有一些像《成都》《董小姐》那种舒缓的。纯音乐的话我也喜欢，像班得瑞那种自然音乐特别适合开车听，不会分散注意力。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 7, "speaker": "assistant", "text": "好的，我记住了！您喜欢赵雷、陈粒这类舒缓的民谣，还有班得瑞的自然音乐。这些确实很适合开车时听，既能放松心情又不会分散注意力。以后我会优先为您推荐这类风格的音乐。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户喜欢赵雷和陈粒的民谣，喜欢《成都》《董小姐》这种舒缓的歌曲，也喜欢班得瑞那种自然音乐，适合开车时听", "category": "music", "tags": ["民谣", "轻音乐", "赵雷", "陈粒", "班得瑞", "驾驶音乐"]}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "c155b2c9-f7ca-4154-9542-b7c6f5549fab", "content": "用户手机号是138开头，尾号8765", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户提供了手机号信息，这是稳定的个人信息，未来可能用于快递查询等服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "821cf416-ff31-49db-951c-877799d240e8", "content": "用户喜欢在下班路上听民谣或轻音乐来放松", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了音乐偏好，这是持续性的兴趣爱好，可用于未来个性化音乐推荐", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
