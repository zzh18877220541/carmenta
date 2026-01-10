# Manager Prompt #28

- **Agent**: manager
- **ID**: 28
- **Time**: 2025-12-30 18:35:03
- **Session**: 3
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
2024-06-17T08:42:35
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 9, "speaker": "user", "text": "说到团队协作，我在管理技术团队的时候也一直在思考这个问题。你觉得在自动驾驶研发这种高度跨学科的团队里，怎样才能让算法工程师、硬件工程师和测试团队之间协作得更高效？我们团队现在也面临类似的挑战，不同技术栈的同事有时候沟通成本挺高的。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 9, "speaker": "assistant", "text": "管理15人的技术团队确实是个不小的挑战，尤其是涉及到自动驾驶这种跨学科领域。我记得您之前提到过团队在节奏同步和任务分配上有困扰。针对沟通成本，您可以尝试建立‘领域接口人’制度，并推行‘文档先行’的文化，让算法和硬件在写代码前先对齐接口协议。此外，定期举办‘技术开放日’让不同栈的同事互相科普，也能有效打破信息茧房。您觉得在目前的团队氛围下，这种跨部门的‘破冰’交流推行起来难度大吗？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 10, "speaker": "user", "text": "对，'破冰'确实需要一些推动力，尤其是大家都各自忙各自的技术栈。不过我觉得可以尝试，毕竟我们团队氛围还算开放。说到时间管理，我自己最近也在摸索怎么平衡工作和生活，你有什么推荐的时间管理工具或者方法吗？我现在感觉每天事情特别多，经常顾此失彼。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 10, "speaker": "assistant", "text": "面对这种顾此失彼的压力，您可以尝试‘艾森豪威尔矩阵’，也就是把事情按紧急和重要程度分四个象限，优先处理重要不紧急的长远任务，避免被琐事带着走。工具方面，像 Notion 或者 Tiimo 这种可视化程度高的软件就很适合管理复杂任务。您平时是更习惯用手机端的这种数字工具，还是更倾向于纸质的手账本呢？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</CURRENT_TURN>

<MEMORIES>
[{"id": "df6a71d4-7c74-4e9c-97f1-be3cec126c71", "content": "2024年6月19日（周三）(2024-06-19)晚上10点半有医院预约：浙江省人民医院消化内科，李医生，预约号HZ20240619-1028", "retention_type": "episodic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确要求记录的具体时间点的医院预约事件", "time_normalized": true}, "invalid_at": "2024-06-19T00:00:00", "vector": null}, {"id": "3593ee46-14aa-4cdc-b524-ed4e97ad0e93", "content": "用户关注科技圈动态，特别是苹果Vision Pro产品线的发展，对空间计算、AI集成、增强现实（AR）等前沿技术感兴趣，并关注这些技术在车载系统等实际场景中的应用前景；用户对自动驾驶技术进展高度关注，尤其是特斯拉FSD V12的端到端神经网络方案和纯视觉方案，对新技术接受度高", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户表达了对自动驾驶技术（特斯拉FSD V12端到端神经网络、纯视觉vs激光雷达方案）的深入关注，这是对现有科技兴趣记忆的重要补充，体现了用户在智能驾驶领域的持续关注和较高的技术接受度", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "da176b97-ff41-4304-89e1-f69c79978b62", "content": "用户是一个15人技术团队的技术经理，团队涉及跨学科协作（算法工程师、硬件工程师、测试团队等不同技术栈），在团队管理中面临工作节奏同步、时间管理、任务分配以及跨技术栈沟通成本高等挑战", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户进一步透露团队具体构成和跨学科协作的沟通挑战，这是对现有团队管理记忆的重要补充，更新后能更全面反映用户的管理场景和痛点", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "3137a254-3b04-47d1-977c-3c96bb3706c6", "content": "用户音乐偏好：白天喜欢节奏感强的流行音乐和电子音乐，深夜开车时更喜欢舒缓的音乐", "retention_type": "semantic", "created_at": "2024-06-15T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了稳定的音乐偏好模式，这是一个可复现的、与特定场景相关的持续性偏好，有助于未来提供个性化的音乐推荐和服务", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "0ee8ff72-fe4e-4bcc-9168-351bbd16c82b", "content": "用户最近在控制饮食，关注健康饮食方式", "retention_type": "semantic", "created_at": "2024-06-16T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表示正在控制饮食并询问健康吃法，这是一个当前的持续性健康管理状态，对未来饮食建议和健康相关服务有参考价值", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c363384c-3921-4f77-b8ac-edabd2798d10", "content": "用户有孩子，孩子在新东方少儿英语培训中心（杭州市西湖区文二路188号）上培训班；用户送孩子时注重安全，会使用后排儿童锁，在自动驾驶安全方案上更倾向于激光雷达的冗余安全保障；用户偏好的车内温度为25度", "retention_type": "semantic", "created_at": "2024-06-17T00:00:00", "updated_at": "2024-06-17T00:00:00", "metadata": {"reason": "用户明确表达在送孩子场景下更倾向于激光雷达的冗余安全，这是对现有接送孩子相关记忆的重要安全偏好补充", "time_normalized": false}, "invalid_at": null, "vector": null}]
</MEMORIES>

---
