# Manager Prompt #36

- **Agent**: manager
- **ID**: 36
- **Time**: 2025-12-31 15:34:44
- **Session**: 6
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
2024-06-20T07:18:27
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 5, "speaker": "user", "text": "那今天看来走科华中路还是比较稳妥的，二环路也堵那就没必要绕了。不过我有点担心人民南路那一段，那个路口平时就容易堵，今天返程高峰估计更难走。你能帮我看看有没有办法避开人民南路吗？我真不太喜欢走那条路，红绿灯太多了，走走停停特别费时间。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 5, "speaker": "assistant", "text": "好的，我记住了！您不喜欢走人民南路，红绿灯确实太多了。正在为您重新规划避开人民南路的路线...已规划完成，可以从科华中路直接转西御街，绕过人民南路那个拥堵路口，这样虽然稍微绕一点但能避开那些红绿灯，预计用时30分钟左右。以后给您导航去父母家，我会优先避开人民南路。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "save_preference", "description": null, "arguments": {"preference_text": "用户去父母家时不喜欢走人民南路，因为红绿灯太多，走走停停特别费时间，希望导航时尽量避开人民南路", "category": "driving", "tags": ["路线偏好", "人民南路", "避让", "父母家", "红绿灯"]}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 6, "speaker": "user", "text": "好的，那我就8点半左右出发，走科华中路-西御街这条路线，避开人民南路那些红绿灯。你到时候帮我实时看着路况，如果有什么变化及时提醒我一下。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 6, "speaker": "assistant", "text": "没问题！正在为您重新规划避开人民南路的路线...已规划完成，可以从科华中路直接转西御街，绕过人民南路那个拥堵路口。这条路线全程约9公里，预计用时30分钟左右，虽然稍微绕一点但能避开那些红绿灯。我会在8点半前实时监控路况，有任何变化马上提醒您。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"start_lat": 30.574129, "start_lon": 104.055773, "end_lat": 30.672983, "end_lon": 104.055776}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "744ecc1a-e694-4848-b2be-65d63cf929a0", "content": "用户停车偏好：喜欢停地面停车场（进出方便、光线好），不喜欢地下车库（光线不好）；优先选择车位多的入口，最好离电梯近", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户再次强调了喜欢地面停车场的原因（进出方便）并补充了不喜欢地下车库的新理由（光线不好），完善停车偏好的具体原因", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b7b8d2e5-7092-4f04-98e2-c322adc2f839", "content": "用户有儿子，9岁，小学三年级，特别喜欢动手拼装类玩具（尤其是乐高），喜欢吃荔枝", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "补充儿子的饮食偏好信息，喜欢吃荔枝是一个稳定的口味特征，与已有的儿子信息相关，应合并更新", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "efbbccae-f82b-4ead-8ae5-0d8b48cd142f", "content": "用户有狗狗（宠物狗），会带狗狗出行（包括乘车），出行时需要规划避开宠物限行区域的路线", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": "2024-06-19T00:00:00", "metadata": {"reason": "补充用户带狗狗出行时的路线规划需求，这是一个持续性的出行偏好", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1fb6cd9a-3e86-40b1-ab0d-f20cf16f2e13", "content": "用户计划2024年6月20日早上9点半从成都市武侯区科华中路9号王府花园出发，带狗狗回成都市青羊区宽窄巷子西胜街18号父母家，规划路线为科华中路-人民南路-西御街，全程约8.5公里，预计28分钟到达（当日7点18分查询路况显示整体畅通，局部轻微缓行）", "retention_type": "episodic", "created_at": "2024-06-19T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "补充同一出行事件的实时路况查询结果和更新后的预计用时（从25分钟更新为28分钟）", "time_normalized": false}, "invalid_at": "2024-06-21T00:00:00", "vector": null}, {"id": "6b85cec2-b6e4-4a40-9a27-ba09a89125db", "content": "用户父母家住在成都市青羊区宽窄巷子西胜街18号", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户父母的居住地址是稳定的家庭信息，未来可能在导航、探亲等场景中使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "51e22d7d-96a0-4515-918c-e17620c2ec6a", "content": "用户家庭住址：成都市武侯区科华中路9号王府花园", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到从家里出发并给出了具体地址，这是稳定的居住信息，未来在导航、出行规划等场景中会频繁使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "9d8f7893-1012-4f57-b267-682c9d8833d6", "content": "用户去父母家时的路线偏好：如果科华中路堵车，会选择从二环路绕行，虽然距离远一点但路况好反而更快", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户分享了一个持续性的出行路线决策偏好，这是一个可复现的规则（科华中路堵车→选择二环路），未来在路线规划时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f4b78313-80ab-482e-960c-2e98a2caf697", "content": "用户不喜欢走人民南路，因为红绿灯太多，走走停停特别费时间，希望导航时尽量避开人民南路", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对人民南路的持续性路线偏好，这是一个稳定的出行偏好，未来在路线规划时需要考虑", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
