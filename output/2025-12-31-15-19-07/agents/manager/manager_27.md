# Manager Prompt #27

- **Agent**: manager
- **ID**: 27
- **Time**: 2025-12-31 15:30:54
- **Session**: 4
- **Turn**: 8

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
2024-06-18T15:42:17
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 7, "speaker": "user", "text": "好的，那咱们就去东门停车场。对了，我想着这次带儿子去公园，除了让他玩，也想让他多接触接触大自然。你说像他这个年纪的孩子，在公园里做些什么活动比较有教育意义啊？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 7, "speaker": "assistant", "text": "对于9岁的孩子来说，郊野公园有很多既好玩又有教育意义的活动呢！您可以带他观察不同的植物和昆虫，让他认识大自然的生物多样性；或者在草坪上做些亲子互动游戏，锻炼身体协调能力。如果公园里有科普展板，可以边走边给他讲解。另外，您儿子喜欢动手拼装玩具，可以让他收集一些树叶、小石头之类的自然材料，回家后做手工创作，这样既能培养观察力，又能满足他动手的兴趣。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 8, "speaker": "user", "text": "好的，那我们现在就出发吧。对了，你能实时帮我看着点路况吗？如果前面有堵车的话提前提醒我一声，咱们可以换条路走。还有大概什么时候能到公园，你也跟我说一下，我好跟老婆孩子有个预期。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 8, "speaker": "assistant", "text": "好的，没问题！我会实时监控路况，如果前方有拥堵会及时提醒您。正在为您启动导航...导航已启动，预计16:27到达郊野公园东门，全程约45分钟。我会一路为您关注路况变化，有情况随时告诉您。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "get_system_status", "description": null, "arguments": {"item": "navigation_status"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "744ecc1a-e694-4848-b2be-65d63cf929a0", "content": "用户停车偏好：喜欢停地面停车场（进出方便、光线好），不喜欢地下车库（光线不好）；优先选择车位多的入口，最好离电梯近", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户再次强调了喜欢地面停车场的原因（进出方便）并补充了不喜欢地下车库的新理由（光线不好），完善停车偏好的具体原因", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b7b8d2e5-7092-4f04-98e2-c322adc2f839", "content": "用户有儿子，9岁，小学三年级，特别喜欢动手拼装类玩具（尤其是乐高），喜欢吃荔枝", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "补充儿子的饮食偏好信息，喜欢吃荔枝是一个稳定的口味特征，与已有的儿子信息相关，应合并更新", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d6f73fb3-e650-4541-a369-f166c19e0c93", "content": "用户计划2024年6月18日带儿子和妻子一起去郊野公园玩，目的是让孩子多接触大自然和进行自然教育（观察植物昆虫、收集自然材料做手工），从武侯区科华中路9号王府花园出发，选择东门地面停车场", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "补充此次出行的教育目的和具体停车位置信息，完善同一事件的详细内容", "time_normalized": false}, "invalid_at": "2024-06-19T00:00:00", "vector": null}, {"id": "2ee40a7b-60c4-46bc-a485-5c829f0332f4", "content": "用户计划2024年6月18日去公园时为儿子准备零食和饮料，决定购买水果（荔枝等）、饼干和瓶装水", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户确定了具体的购买清单，从考虑阶段进入决定阶段，需要更新同一事件的详细信息", "time_normalized": false}, "invalid_at": "2024-06-19T00:00:00", "vector": null}, {"id": "c5b76c82-7099-4818-8407-e9de228ab710", "content": "用户在2024年6月17日18:32在伊藤洋华堂超市购物，计划停留约半小时后返回家做饭", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个发生在具体时间点的单次购物事件，包含地点、时长和后续安排", "time_normalized": false}, "invalid_at": "2024-06-18T00:00:00", "vector": null}]
</MEMORIES>

---
