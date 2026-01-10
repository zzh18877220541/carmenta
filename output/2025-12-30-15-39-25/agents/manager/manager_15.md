# Manager Prompt #15

- **Agent**: manager
- **ID**: 15
- **Time**: 2025-12-30 15:46:12
- **Session**: 1
- **Turn**: 15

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
2024-06-14T15:42:18
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 14, "speaker": "user", "text": "我发现下午3点40分左右去接孩子反而更容易找到停车位，那时候第一批家长都走了。面壁同学，你觉得这个时间点怎么样？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 14, "speaker": "assistant", "text": "您这个发现很实用呢！下午3点40分确实是个不错的错峰时间点，那时候第一批家长基本都接完孩子了，临时停车区反而有空位。我建议您还可以试试周二周四稍微晚点去，周一周三周五稍微早点，这样能更好地避开高峰期。另外学校东侧那个公共停车场靠近出口的位置也很不错，接完孩子出来特别方便！", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 15, "speaker": "user", "text": "面壁同学，孩子马上要上车了，记得帮我自动开启儿童锁确保安全。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 15, "speaker": "assistant", "text": "好的，正在为您自动开启儿童锁...儿童锁已开启，确保行车安全。孩子上车后请记得提醒他系好安全带哦！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "car_control", "description": null, "arguments": {"domain": "childlock", "action": "turn_on"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "4389b0a6-a596-4422-b04b-77c9ad5689ab", "content": "用户的孩子在西溪实验小学就读", "retention_type": "semantic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户孩子的学校信息，这是重要的家庭背景信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0e98674d-c425-4481-a3b6-e59fae1007dd", "content": "用户需要从公司前往西溪实验小学的路线规划，要求避开拥堵路段", "retention_type": "episodic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户当前的出行需求和路线规划请求", "time_normalized": false}, "invalid_at": "2024-06-14T00:00:00", "vector": null}, {"id": "da4a6f57-1276-4be6-bd83-ec05916108ca", "content": "用户公司在阿里巴巴西溪园区，文一西路969号", "retention_type": "semantic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户工作地点信息，这是重要的个人背景信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "2f5d45a8-39a7-4b7a-8987-3546577d77b2", "content": "西溪实验小学周边限行时间为工作日15:30-17:00", "retention_type": "semantic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录学校周边的限行时间信息，这是重要的交通规则信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7096c323-bd35-4256-8d3c-d2fcff40f857", "content": "用户孩子2024年6月15日（周六）下午3点在西溪实验小学操场参加校园运动会，座位在操场东侧看台第三排，需要提前找好停车位", "retention_type": "episodic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户孩子明天下午3点参加校园运动会的具体安排和座位位置", "time_normalized": true}, "invalid_at": "2024-06-15T00:00:00", "vector": null}, {"id": "401a6b50-0dfb-4a74-8bc2-773e8b87b9b5", "content": "用户孩子数学成绩进步明显，但英语口语需要加强", "retention_type": "semantic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户孩子的学习状况和需要提升的方面", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "4dd77eed-d246-49f5-839b-556cb2c3b936", "content": "用户孩子上三年级，英语口语需要提升日常对话能力和发音标准度", "retention_type": "semantic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户孩子的年级和具体英语学习需求", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "55fb75f1-a113-4853-a609-8f50b4c5eee3", "content": "西溪实验小学门口临时停车区在校门右侧50米，限停15分钟", "retention_type": "semantic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录学校周边具体的停车规则和位置信息", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c437f710-00f8-49c9-8532-0d9fe3e6ff52", "content": "用户需要在2024年6月15日下午2:50前往西溪实验小学东侧公共停车场占车位，因为运动会期间停车位更抢手", "retention_type": "episodic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户明天下午2:50的停车安排，这是一个具体时间点的事件", "time_normalized": false}, "invalid_at": "2024-06-15T00:00:00", "vector": null}, {"id": "58e2fe34-4453-4762-bdcf-35b8787104c5", "content": "用户发现学校东侧公共停车场虽然要走几步路，但比挤在校门口方便多了", "retention_type": "semantic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户对学校周边停车场的偏好和评价", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "bebc7a5f-eff9-4f5e-8272-f4878eda2716", "content": "用户发现下午3点40分左右到学校最合适，那时候第一批接孩子的家长差不多都走了，临时停车区反而有空位", "retention_type": "semantic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户发现的接送时间规律和停车技巧", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c18c5609-78b4-4ba2-90ae-38423899a2f8", "content": "用户发现学校东侧公共停车场下午3点半左右靠近出口的位置经常有空位，接完孩子出来方便", "retention_type": "semantic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户发现的停车位置和时间技巧，这是可复现的实用经验", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "7ac9e3ed-8c9c-4bd7-867e-8865f819dc5b", "content": "用户发现下午3点40分左右去接孩子反而更容易找到停车位，那时候第一批家长都走了", "retention_type": "semantic", "created_at": "2024-06-14T00:00:00", "updated_at": null, "metadata": {"reason": "记录用户发现的接送时间规律和停车技巧，这是可复现的实用经验", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
