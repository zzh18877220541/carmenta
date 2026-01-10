# Manager Prompt #9

- **Agent**: manager
- **ID**: 9
- **Time**: 2025-12-30 17:25:04
- **Session**: 1
- **Turn**: 9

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
2024-06-18T22:17:34
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 8, "speaker": "user", "text": "我有固定车位的，在地下一层B12号，但是我就是不想每次都停地下车库。地下潮湿不说，进出还得绕一大圈，特别麻烦。我更喜欢停在地面的固定车位，可惜那个位置经常被别人占了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 8, "speaker": "assistant", "text": "明白了，您有地下一层B12号的固定车位，但更想停地面车位对吧。地下车库确实又潮又绕，我理解您的感受。您地面的固定车位在哪个位置呢？我帮您记下来，以后可以提醒您注意那个位置有没有被占。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户在杭州数字娱乐产业园有固定车位B12号（地下一层），但不喜欢停地下车库，觉得地下潮湿且进出要绕一大圈很麻烦，更喜欢停在地面的固定车位，但那个位置经常被别人占了", "category": "parking", "tags": ["停车偏好", "固定车位", "地下车库", "地面车位"]}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 9, "speaker": "user", "text": "我地面的固定车位是在2号楼东侧，编号是A06，就在楼梯口附近，位置挺好的。但经常有访客或者送外卖的临时停那儿，我每次看到都挺无奈的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 9, "speaker": "assistant", "text": "好的，我记住了，您的地面固定车位是A06号，在2号楼东侧楼梯口附近。确实位置挺好的，难怪经常被临时占用。以后您快到小区时，我可以提醒您注意A06车位的情况，如果被占了也好提前有个准备。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户在杭州数字娱乐产业园有地面固定车位A06号，位于2号楼东侧楼梯口附近，位置很好，但经常被访客或送外卖的临时占用，用户对此感到无奈", "category": "parking", "tags": ["固定车位", "地面车位", "A06", "2号楼", "被占用"]}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "ac61a879-1a31-4685-96d5-94b470c72b7b", "content": "用户住在杭州数字娱乐产业园，地址是文一西路75号", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户的居住地址是重要的个人信息，属于长期稳定的事实，未来可能用于导航、位置相关服务等场景", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "effa1186-72aa-4a13-8976-1e6975adf5d2", "content": "用户2024年6月23日（周日）晚上7点半在黄龙体育中心看球赛，座位是西看台C区", "retention_type": "episodic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户补充了球赛的具体时间、地点和座位信息，更新原有的球赛记忆以包含完整详细信息", "time_normalized": false}, "invalid_at": "2024-06-23T00:00:00", "vector": null}, {"id": "c35065cc-c441-420d-8561-8c7aef8e683e", "content": "用户居住的小区（杭州数字娱乐产业园）停车位紧张，很多临时车位被人放地锁占用导致无法停车", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户的停车困扰是一个持续性问题，属于居住环境的长期特征，未来在涉及停车、出行安排时可以提供针对性建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "749a8ff2-f4f0-4a9a-840a-b56c86aff187", "content": "用户在杭州数字娱乐产业园拥有固定车位B12号（位于地下一层），但不喜欢停地下车库（原因：潮湿且进出需要绕一大圈），更偏好停在地面的固定车位，但该位置经常被他人占用", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户的停车偏好和车位信息是长期稳定的事实，包含具体车位号码、停车偏好及原因，未来在停车相关场景中可提供个性化建议", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
