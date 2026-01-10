# Manager Prompt #21

- **Agent**: manager
- **ID**: 21
- **Time**: 2025-12-30 18:18:04
- **Session**: 3
- **Turn**: 3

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
2024-06-17T22:18:27
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 2, "speaker": "user", "text": "父母家在拱墅区莫干山路锦绣新村，你帮我导航过去吧。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 2, "speaker": "assistant", "text": "好的，正在为您搜索拱墅区莫干山路锦绣新村...已找到目的地并开始导航。现在是深夜，全程大约 20 分钟。沿途的加油站和充电站大多仍在营业，我会实时为您监测。夜间开车容易疲劳，请保持专注，注意安全。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "start_navigation", "description": null, "arguments": {"destination": "拱墅区莫干山路锦绣新村", "latitude": 30.2981, "longitude": 120.1345}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 3, "speaker": "user", "text": "好的，谢谢提醒。对了，这个时间点路上会不会有施工路段？能不能帮我规划一条避开夜间施工的路线？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 3, "speaker": "assistant", "text": "没问题，正在为您重新规划避开夜间施工的路径...已为您找到最优路线，避开了莫干山路段的局部围挡施工，预计行驶22分钟即可到达。请放心驾驶，我会随时监控路况变化。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "path_planning", "description": null, "arguments": {"origin": "30.2741,120.1551", "destination": "30.2981,120.1345", "avoid_construction": true}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "8fb9f96c-a4ea-4f98-a1d2-0627bdb1cce1", "content": "用户有孩子，车内温度偏好23度（考虑孩子舒适度）", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户明确表示将空调调至23度是为了孩子舒适，这是一个可复现的温度偏好设置，补充到现有家庭成员信息中", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "fe5a98fe-b4ea-4df3-97bb-d272c824ce61", "content": "2024年6月20日（周四）（2024-06-20）早上8:40需要送孩子去杭州市西湖区黄龙体育中心动力堡健身参加少儿培训班，培训班入口位于动力堡健身主楼南侧，用户更倾向于停在地面临时停车区（上下车方便且安全），不习惯排队进入地下停车场。用户担心早高峰黄龙体育中心周边（曙光路和玉古路）拥堵导致迟到，需要提前15分钟出发", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-15T00:00:00", "metadata": {"reason": "用户表达了对6月20日送孩子这一具体事件的路况担忧和迟到顾虑，这是对该情节记忆的重要补充信息", "time_normalized": false}, "invalid_at": "2024-06-20T00:00:00", "vector": null}, {"id": "b993dd43-9770-4968-bd2b-0e2a30e46bfc", "content": "用户的孩子正在学习画画，在色彩搭配方面很有想法和天赋，上周受到老师表扬", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户孩子兴趣爱好和特长的持续性信息，未来在对话中可以关注孩子的艺术发展，提供相关建议或话题", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "73774cc2-d6f5-483a-8596-7fe9c2b3d70f", "content": "用户的孩子喜欢听儿歌", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是关于用户孩子音乐偏好的持续性信息，未来在车内娱乐场景中可以主动为孩子播放儿歌", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "bbbef1f3-a809-460e-96a6-fb455b25e988", "content": "用户会在2024年6月20日（周四）（2024-06-20）送孩子去培训班", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是一个可复现的行为模式（送孩子去培训班），虽然提到了具体时间，但结合现有记忆fe5a98fe-b4ea-4df3-97bb-d272c824ce61已经记录了该具体事件，这里提取的是用户关心下周四天气的背景原因，体现了用户的日常安排模式，未来可用于提供相关服务", "time_normalized": true}, "invalid_at": null, "vector": null}, {"id": "53ff8009-bb84-4d22-b419-c2fd05e0ffc6", "content": "用户在黄龙体育中心更倾向于停在地面临时停车区而非地下停车场，因为地下停车场周末人多需排队且车位难找（特别是靠近电梯位置），地面停车虽需多走几步但上下车更方便安全", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户在黄龙体育中心的持续性停车偏好，未来每次前往该地点都可能需要此信息来提供更好的服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "bf8786d9-7f2e-407f-ae80-c919f7e1a841", "content": "用户需要在9点前到公司打卡", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户的工作时间要求，是一个持续性的上班时间约束，未来在规划早晨行程时需要考虑这个时间限制", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "10f908a5-5e3a-4cb3-98a3-d7099c8e4317", "content": "用户的公司位于杭州市滨江区网商路699号阿里巴巴园区", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "这是用户工作地点的固定信息，是持续性的地理位置知识，未来在路线规划、通勤建议等场景中会反复使用", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "f7f2d5e2-4943-4db1-9741-4bea5f24d838", "content": "用户有父母，父母家位于拱墅区莫干山路锦绣新村，用户会开车去父母家探望", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户提供了父母家的具体地址信息，这是对现有家庭关系记忆的重要补充，未来可直接用于导航和路线规划", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
