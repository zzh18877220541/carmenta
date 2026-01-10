# Manager Prompt #42

- **Agent**: manager
- **ID**: 42
- **Time**: 2025-12-31 15:38:27
- **Session**: 7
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
2024-06-21T08:15:43
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 5, "speaker": "user", "text": "我公司在锦江区东大街，西部国际金融中心那边。从洗车店过去，走二环路绕行大概要多久？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 5, "speaker": "assistant", "text": "正在为您规划从科华中路洗车店经二环路到西部国际金融中心的路线...已规划完成，经二环路绕行全程约12公里，预计用时25分钟。加上洗车20分钟，您大约9点05分能到公司，时间很充裕，完全能赶上10点的会。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"origin": "科华中路洗车店", "destination": "锦江区东大街西部国际金融中心"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 6, "speaker": "user", "text": "嗯，我平时上班也是走这条路，对科华中路的路况还算熟悉。早上8点半到9点这段时间确实容易堵，特别是从科华中路往东大街方向。不过你说的二环路绕行这个方案我觉得挺靠谱的，虽然远一点但是二环路早高峰一般不会太堵。那你帮我导航到那个洗车店吧，我现在就过去。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 6, "speaker": "assistant", "text": "好的，正在为您导航到科华中路洗车店...导航已启动。根据您的通勤经验，早高峰时段科华中路往东大街方向确实容易拥堵，洗完车后走二环路绕行是个明智的选择，既能避开拥堵又能保证按时到公司开会。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "科华中路洗车店", "latitude": 30.630099, "longitude": 104.067273}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "744ecc1a-e694-4848-b2be-65d63cf929a0", "content": "用户停车偏好：喜欢停地面停车场（进出方便、光线好），不喜欢地下车库（光线不好）；优先选择车位多的入口，最好离电梯近", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户再次强调了喜欢地面停车场的原因（进出方便）并补充了不喜欢地下车库的新理由（光线不好），完善停车偏好的具体原因", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b7b8d2e5-7092-4f04-98e2-c322adc2f839", "content": "用户有儿子，9岁，小学三年级，特别喜欢动手拼装类玩具（尤其是乐高），喜欢吃荔枝", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-16T00:00:00", "metadata": {"reason": "补充儿子的饮食偏好信息，喜欢吃荔枝是一个稳定的口味特征，与已有的儿子信息相关，应合并更新", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "efbbccae-f82b-4ead-8ae5-0d8b48cd142f", "content": "用户有狗狗（宠物狗），会带狗狗出行（包括乘车），出行时需要规划避开宠物限行区域的路线", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": "2024-06-19T00:00:00", "metadata": {"reason": "补充用户带狗狗出行时的路线规划需求，这是一个持续性的出行偏好", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1fb6cd9a-3e86-40b1-ab0d-f20cf16f2e13", "content": "用户计划2024年6月20日早上8点半左右从成都市武侯区科华中路9号王府花园出发，带狗狗回成都市青羊区宽窄巷子西胜街18号父母家，规划路线为科华中路-西御街（避开人民南路），全程约9公里，预计30分钟到达", "retention_type": "episodic", "created_at": "2024-06-19T00:00:00", "updated_at": "2024-06-20T00:00:00", "metadata": {"reason": "更新同一出行事件的出发时间（从9点半改为8点半）和路线规划（改为避开人民南路，走科华中路-西御街），以及更新后的距离和预计用时", "time_normalized": false}, "invalid_at": "2024-06-21T00:00:00", "vector": null}, {"id": "6b85cec2-b6e4-4a40-9a27-ba09a89125db", "content": "用户父母家住在成都市青羊区宽窄巷子西胜街18号", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户父母的居住地址是稳定的家庭信息，未来可能在导航、探亲等场景中使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "51e22d7d-96a0-4515-918c-e17620c2ec6a", "content": "用户家庭住址：成都市武侯区科华中路9号王府花园", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到从家里出发并给出了具体地址，这是稳定的居住信息，未来在导航、出行规划等场景中会频繁使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "9d8f7893-1012-4f57-b267-682c9d8833d6", "content": "用户去父母家时的路线偏好：如果科华中路堵车，会选择从二环路绕行，虽然距离远一点但路况好反而更快", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户分享了一个持续性的出行路线决策偏好，这是一个可复现的规则（科华中路堵车→选择二环路），未来在路线规划时可以使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f4b78313-80ab-482e-960c-2e98a2caf697", "content": "用户不喜欢走人民南路，因为红绿灯太多，走走停停特别费时间，希望导航时尽量避开人民南路", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对人民南路的持续性路线偏好，这是一个稳定的出行偏好，未来在路线规划时需要考虑", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f98b322c-583f-423a-8c46-7f7b8abdebf1", "content": "用户家附近有一家洗车店位于科华中路上，离用户家（王府花园）不远", "retention_type": "semantic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到科华中路上有一家离家不远的洗车店，这是一个稳定的地理位置信息，未来在洗车、周边服务推荐等场景中可能使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d6b44125-84e1-47ce-b195-ddc7b77215f8", "content": "用户出行路线偏好：洗完车后如果需要往市区方向走，在早高峰时段会选择从二环路绕行以避开科华中路的拥堵", "retention_type": "semantic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "用户关注早高峰时段的路况规划，这是一个可复现的出行决策偏好（早高峰+往市区方向→选择二环路绕行），与已有记忆9d8f7893中的'科华中路堵车选择二环路'形成补充，但侧重点不同（一个是去父母家场景，一个是洗车后往市区方向），值得单独记录", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "757993eb-4ea7-4c8b-9bd4-a4b8eac072ea", "content": "用户2024年6月21日上午10点有会议，需要按时到达公司", "retention_type": "episodic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到今天上午10点有会议需要按时到公司，这是一个具体时间点的单一事件，属于情节记忆", "time_normalized": false}, "invalid_at": "2024-06-21T00:00:00", "vector": null}, {"id": "9038c9b3-8ed6-4837-b806-45969bba9c60", "content": "用户公司位于成都市锦江区东大街西部国际金融中心", "retention_type": "semantic", "created_at": "2024-06-21T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提供了公司的具体地址，这是稳定的工作地点信息，未来在导航、通勤路线规划等场景中会频繁使用", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
