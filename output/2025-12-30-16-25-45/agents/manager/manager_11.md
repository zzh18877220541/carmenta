# Manager Prompt #11

- **Agent**: manager
- **ID**: 11
- **Time**: 2025-12-30 16:29:27
- **Session**: 1
- **Turn**: 11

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
2024-06-10T15:42:17
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 10, "speaker": "user", "text": "对了，我发现每周五下午学校门口都特别堵，你有什么推荐的停车位置吗？我听说附近的小巷子里有时候能找到车位。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 10, "speaker": "assistant", "text": "确实，文三路小学周五下午特别堵。我建议您可以把车停在学院路西侧的巷子里，那边有不少停车位，步行到校门口大概3分钟。或者教工路上的华商超市停车场也可以临时停车，前半小时免费。需要我为您规划具体的停车路线吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 11, "speaker": "user", "text": "说起来接孩子，我发现每周五下午文三路小学门口都特别堵，你有什么推荐的绕行路线吗？我上次试了走教工路，感觉还是有点堵。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 11, "speaker": "assistant", "text": "确实，文三路小学周五下午的交通状况确实让人头疼。除了教工路，我建议您可以尝试走学院路-文二路绕行，那边车流相对少一些。或者提前15分钟出发，把车停在教工路上的华商超市停车场，步行到校门口也就3分钟，这样既避免了堵车又不用担心临时停车超时。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "8c2c7718-c3de-4475-a675-df718e098907", "content": "用户的孩子在文三路小学上学", "retention_type": "semantic", "created_at": "2024-06-10T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到去孩子学校是文三路小学，这是关于家庭成员的稳定信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "a69f7a57-2156-494d-a12e-1c2b6a3e2a3e", "content": "用户全家计划2024-06-14下午去千岛湖郊游，需要准备露营装备", "retention_type": "episodic", "created_at": "2024-06-10T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到周五下午要去千岛湖郊游并准备露营装备，这是具体时间点的单一事件", "time_normalized": false}, "invalid_at": "2024-06-14T00:00:00", "vector": null}, {"id": "9afb1bc8-4c04-4777-9e0a-355d7af8c950", "content": "用户全家计划2024-06-14 15:00去千岛湖景区露营，需要带帐篷和烧烤架", "retention_type": "episodic", "created_at": "2024-06-10T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到周五下午三点全家要去千岛湖露营并带装备，这是具体时间点的单一事件", "time_normalized": false}, "invalid_at": "2024-06-14T00:00:00", "vector": null}, {"id": "78b60720-858e-421e-9370-f4855a9e423c", "content": "用户的孩子最近在数学方面进步很大，上周小测验拿了满分，但语文阅读理解还需要加强", "retention_type": "semantic", "created_at": "2024-06-10T00:00:00", "updated_at": null, "metadata": {"reason": "记录孩子当前的学习状况和进步情况，这是持续性的特征信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "044e18d1-a513-4980-8a1f-3e76d6824d71", "content": "用户的孩子最近对编程很感兴趣，用户正在考虑给孩子报编程课外班", "retention_type": "semantic", "created_at": "2024-06-10T00:00:00", "updated_at": null, "metadata": {"reason": "记录孩子新的兴趣发展方向和家长的教育考虑，这是持续性的特征信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d8d5bf90-28a3-4f8f-8814-d1940a25e0b9", "content": "用户的孩子最近在学校参加了机器人社团，老师说他动手能力很强，但性格有点内向不太敢表达自己的想法", "retention_type": "semantic", "created_at": "2024-06-10T00:00:00", "updated_at": null, "metadata": {"reason": "记录孩子参与社团活动和性格特点，这是持续性的特征信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "20ddfb8a-2420-48ec-ba36-d563ed4f8779", "content": "用户担心给孩子报太多兴趣班会压力太大，观察到孩子同学都在学奥数、编程、机器人，担心孩子落后", "retention_type": "semantic", "created_at": "2024-06-10T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户对孩子教育方式的担忧和观察，这是持续性的教育观念特征", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "51007732-3c4f-46c4-85a6-3e86c11ff7c5", "content": "文三路小学下午4点左右接送高峰特别堵", "retention_type": "semantic", "created_at": "2024-06-10T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到学校门口交通拥堵的规律性现象，这是可复现的交通特征信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "8e532329-02a2-4585-8e31-73d857cfaf77", "content": "文三路小学每2024年6月14日（周五）下午学校门口都特别堵", "retention_type": "semantic", "created_at": "2024-06-10T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到学校门口每周五下午的规律性拥堵现象，这是可复现的交通特征信息", "time_normalized": true}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
