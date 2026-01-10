# Manager Prompt #53

- **Agent**: manager
- **ID**: 53
- **Time**: 2025-12-30 18:44:41
- **Session**: 5
- **Turn**: 10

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
2024-06-19T21:13:17
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 9, "speaker": "user", "text": "对了，面壁同学，明天我开车去浙大一院，你能帮我推荐一下停哪个停车场入口比较方便吗？我平时比较喜欢停得离电梯近一点，走路少一点。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 9, "speaker": "assistant", "text": "正在为您查询浙大一院的停车场信息...已为您找到，根据您偏好地下车位且希望离电梯近的习惯，建议您从庆春路上的地下车库入口进入。那里直通门诊楼电梯，走路最少，非常方便。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "search_position", "description": null, "arguments": {"keyword": "浙江大学医学院附属第一医院地下停车场入口"}}}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 10, "speaker": "user", "text": "好的，那你能帮我设个提醒吗？明天晚上9点半的时候提醒我一下，我怕到时候忘了出发。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 10, "speaker": "assistant", "text": "没问题，面壁同学已经为您设置好了：明天晚上9点30分，我会准时提醒您出发前往浙大一院，确保您能按时赶上10点28分的预约。早点休息，祝您明天一切顺利。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "add_schedule", "description": null, "arguments": {"title": "出发前往浙大一院", "start_time": "2024-06-20 21:30:00", "description": "提醒出发前往浙大一院骨科就诊"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "3593ee46-14aa-4cdc-b524-ed4e97ad0e93", "content": "用户关注科技圈动态，特别是苹果Vision Pro产品线的发展，对空间计算、AI集成、增强现实（AR）等前沿技术感兴趣，并关注这些技术在车载系统等实际场景中的应用前景；用户对自动驾驶技术进展高度关注，尤其是特斯拉FSD V12的端到端神经网络方案和纯视觉方案，对新技术接受度高；用户关注AI视觉技术在智能停车场的应用；用户对AI医疗技术感兴趣，特别是AI在骨科影像诊断（如MRI识别半月板损伤、软骨磨损）和数字孪生技术在康复计划中的应用", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-19T00:00:00", "metadata": {"reason": "用户询问AI辅助诊断骨科疾病的最新进展，并对AI影像识别、数字孪生等医疗技术表现出兴趣，这是对用户科技关注领域的重要补充，体现其对AI技术在医疗健康领域应用的关注", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "da176b97-ff41-4304-89e1-f69c79978b62", "content": "用户是一个15人技术团队的技术经理，团队涉及跨学科协作（算法工程师、硬件工程师、测试团队等不同技术栈），在团队管理中面临工作节奏同步、时间管理、任务分配以及跨技术栈沟通成本高等挑战；用户个人在工作生活平衡和时间管理方面存在困扰，感觉每天事情特别多，经常顾此失彼，最大的问题是会议太多、经常被打断；用户习惯使用数字工具（手机和电脑）进行时间管理", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "补充用户时间管理困扰的具体原因（会议多、被打断）和工具使用偏好（数字工具），这些是稳定的工作特征和使用习惯", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3137a254-3b04-47d1-977c-3c96bb3706c6", "content": "用户音乐偏好：白天喜欢节奏感强的流行音乐和电子音乐（特别是轻松的电子流行乐），深夜开车时更喜欢舒缓的音乐；购物前喜欢听能让人放松心情的轻松歌单；在紧张或焦虑情绪下偏好舒缓放松的音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-19T00:00:00", "metadata": {"reason": "用户因明天去医院而感到紧张，主动请求播放舒缓音乐来放松，这补充了用户在特定情绪状态（紧张/焦虑）下的音乐偏好，是对现有音乐偏好记忆的完善", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0ee8ff72-fe4e-4bcc-9168-351bbd16c82b", "content": "用户最近在控制饮食，关注健康饮食方式", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表示正在控制饮食并询问健康吃法，这是一个当前的持续性健康管理状态，对未来饮食建议和健康相关服务有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c363384c-3921-4f77-b8ac-edabd2798d10", "content": "用户有孩子，孩子在新东方少儿英语培训中心（杭州市西湖区文二路188号）上培训班；用户送孩子时注重安全，会使用后排儿童锁，在自动驾驶安全方案上更倾向于激光雷达的冗余安全保障；用户偏好的车内温度通常为25度，但在室外较热时会调低至23度左右", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户今天因室外热调低空调至23度，这补充了用户在不同天气条件下的温度偏好细节，是对现有温度偏好记忆的完善", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "80ee4431-e406-4b4c-aafd-2dbec315efbd", "content": "用户团队氛围开放，对推行跨部门'破冰'交流（如技术开放日等跨技术栈沟通机制）持积极态度，愿意尝试新的团队协作方式", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了团队氛围特征和对新协作方式的开放态度，这是一个稳定的团队文化特征，对未来提供团队管理建议有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d1203f73-00d0-43c3-97e6-e8538f867549", "content": "2024年6月26日（2024年6月26日（周三））下午3点有公司技术评审会，地点在滨江区网商路699号阿里巴巴园区3号楼会议室，需要提前半小时（2点半）准备材料", "retention_type": "episodic", "created_at": "2024-06-17T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求记录的具体时间点的会议事件，包含明确的时间、地点和准备事项", "time_normalized": true}, "invalid_at": "2024-06-26T00:00:00", "vector": null}, {"id": "c965f2db-6c7a-46f3-81fc-1b9bc90483dc", "content": "用户驾驶特斯拉电动车，在商场停车时有充电需求和习惯", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到开特斯拉并有在商场停车充电的习惯，这是一个稳定的车辆使用特征和充电偏好，对未来提供停车和充电相关服务有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "33084bf8-a8a2-496c-8308-04e19faec9bf", "content": "用户偏好停在地下车位，原因是夏天不晒、冬天不结冰，且地下车位通常离电梯近方便拿取物品", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达的持续性停车偏好，这是一个稳定的、可复现的选择习惯，对未来提供停车建议和服务有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "8230ad1e-2524-492f-8ba8-bc4212083ad9", "content": "2024年6月20日（周四）晚上10点28分有医院预约：浙江大学医学院附属第一医院骨科，李医生", "retention_type": "episodic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求记录的具体时间点的医院预约事件，这是一个新的预约（与现有记忆中6月19日的浙江省人民医院预约不同），需要添加到时间线中", "time_normalized": false}, "invalid_at": "2024-06-20T00:00:00", "vector": null}, {"id": "175e76a4-5490-4f57-92dc-2abb53a264b1", "content": "用户最近因跑步过度导致膝盖不适，正在寻求膝盖保养和运动康复建议", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到膝盖不舒服是因为最近跑步跑多了，并询问看完医生后的保养方法，这是一个当前的健康状态和持续性的康复需求，对未来提供健康建议和运动指导有重要参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "65bcba7e-4665-4540-b89a-6825eee2128f", "content": "用户2024年6月20日（周四）（2024年6月20日）开车去浙大一院", "retention_type": "episodic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确提到明天开车去浙大一院，这是一个具体时间点的单一事件，与现有记忆中6月20日晚上10点28分的浙大一院预约相关联，补充了出行方式信息", "time_normalized": true}, "invalid_at": "2024-06-20T00:00:00", "vector": null}]
</MEMORIES>

---
