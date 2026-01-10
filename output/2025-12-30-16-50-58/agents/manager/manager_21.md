# Manager Prompt #21

- **Agent**: manager
- **ID**: 21
- **Time**: 2025-12-30 17:03:30
- **Session**: 2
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
2024-06-19T17:43:28
</TIME>

<PREVIOUS_TURN>
上一轮用户: {"id": 6, "speaker": "user", "text": "对了，刚才提到晚高峰，说实话今天下班后感觉有点累，一天开了好几个会，脑子都有点转不动了。你有没有什么办法能让我在开车路上放松一下？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
上一轮助手: {"id": 6, "speaker": "assistant", "text": "理解您的感受，开了一天会确实很耗费精力。给您几个通勤放松的小建议：可以听点轻音乐或者您喜欢的播客节目，让大脑从工作状态切换出来；也可以把空调温度调得舒适一些，再把座椅调到一个放松的角度；或者干脆什么都不听，享受一下安静的独处时光，让思绪放空。您平时喜欢用什么方式放松呢？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
</PREVIOUS_TURN>

<CURRENT_TURN>
本轮用户: {"id": 7, "speaker": "user", "text": "嗯，说到放松，我平时开车回家还是比较喜欢听点音乐的。你能给我放点歌吗？最好是那种适合开车听的，节奏别太快，我现在想放松一下。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}
本轮助手: {"id": 7, "speaker": "assistant", "text": "好的，正在为您播放适合驾驶的舒缓音乐...已为您准备了陈奕迅和林俊杰的抒情歌单，这些歌节奏舒缓，很适合晚高峰开车时放松心情。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": {"name": "music_play", "description": null, "arguments": {"singer": "陈奕迅,林俊杰", "song": "适合驾驶的舒缓歌曲"}}}
</CURRENT_TURN>

<MEMORIES>
[{"id": "2cae412d-e32a-4243-bf1f-b7c6f0da0cbc", "content": "2024年6月23日2024年6月23日（周日）早上8点15分在黄龙体育中心体育馆观看CBA季后赛，座位是A区12排8号。停车建议：体育馆地下停车场经常满，可停在黄龙饭店或黄龙世纪广场停车场（距离五六百米）", "retention_type": "episodic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户补充了同一事件的详细信息（具体时间8点15分、比赛类型CBA季后赛、座位号、停车方案），这是对现有情节记忆的完善", "time_normalized": true}, "invalid_at": "2024-06-23T00:00:00", "vector": null}, {"id": "004b0f98-83e7-4c8b-a333-80e31cc87d70", "content": "用户家住在潮韵公馆，工作地点是阿里巴巴西溪园区", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户提到从潮韵公馆到阿里巴巴西溪园区上班，这是稳定的居住地和工作地点信息，属于长期不变的事实性知识，未来可用于路线规划和日程安排", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "c178dff3-bf51-4da5-ac07-6c9be679ce93", "content": "用户在雨天出行时会主动避开天目山路低洼路段（曾遇到积水严重情况），偏好选择文一西路等排水系统好的路线，即使需要多绕路", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了一个持续性的出行偏好和习惯（下大雨时的路线选择策略），这是可复现的行为模式，未来在雨天路线规划时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "1643eb02-7aa8-4ab5-a8b0-8f984c1ce793", "content": "用户在雨天开车上班时会感到紧张和压力，主要担心路上积水和堵车迟到问题", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了一个持续性的心理状态特征（每次下大雨开车上班都会紧张），这是可复现的情绪模式，未来可用于在雨天通勤场景下提供针对性的情绪支持和建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b2dcd6fb-921e-4bcb-88fe-e9af8af56661", "content": "用户平时喜欢听流行和摇滚音乐，但在雨天开车时偏好节奏舒缓、带有抒情感觉的流行歌，认为这类音乐能让开车时心情更放松。特别喜欢陈奕迅、林俊杰的抒情歌，觉得雨天开车时听特别有氛围", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": "2024-06-18T00:00:00", "metadata": {"reason": "用户补充了具体喜欢的歌手信息（陈奕迅、林俊杰），这是对现有音乐偏好记忆的重要补充，可以提供更精准的个性化推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "2eecd35f-e47f-447b-b74d-74a122fa5634", "content": "用户在通勤路上有时会听播客节目，认为听有内容的东西能让时间过得快一些，不会那么无聊", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了一个持续性的通勤习惯（听播客），这是可复现的行为偏好，未来可用于提供个性化的播客推荐和通勤内容建议", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d1ba6b5c-1658-4014-8482-c1a953382fc4", "content": "用户平时比较关注科技和互联网方面的内容（与工作相关），喜欢听《科技早知道》《硅谷101》等科技类播客了解行业动态，偶尔也会听《商业就是这样》等商业案例类播客获取启发，也听过《故事FM》", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了持续性的内容偏好（科技、互联网、商业类播客）和具体喜欢的节目，这是稳定的兴趣特征，可用于未来提供个性化的播客和内容推荐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "00ea399a-7cf8-4fca-b911-7476202b7f85", "content": "用户晚高峰时偏好避开上塘高架从余杭往滨江方向路段，该路段经常严重拥堵像停车场，通常会多花十几分钟", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了一个持续性的晚高峰出行偏好（避开上塘高架特定路段），这是可复现的路线选择习惯，未来在晚高峰导航规划时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "a8d541bb-508e-4a91-bf23-94411d90b45a", "content": "用户在晚高峰时段偏好选择少红绿灯或能上高架的路线，认为虽然高架有时也堵但总比在市区走走停停强", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户表达了一个持续性的晚高峰路线选择偏好（优先高架和少红绿灯路线），这是可复现的导航习惯，未来在晚高峰路线规划时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "140d26ae-367a-468f-9228-0f36d7612cac", "content": "用户认为傍晚时候车内空调温度23度正好舒服", "retention_type": "semantic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对特定场景（傍晚）下的舒适温度偏好，这是一个可复现的环境偏好设置，未来在类似时段可以主动调节到此温度", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d63bed6a-5e15-4292-857e-36022365bfbb", "content": "用户2024年6月19日（周三）(2024-06-19)下班后感觉累，一天开了好几个会，脑子转不动", "retention_type": "episodic", "created_at": "2024-06-19T00:00:00", "updated_at": null, "metadata": {"reason": "这是发生在具体时间点(今天)的单一事件，记录用户当天的工作状态和疲劳感受", "time_normalized": true}, "invalid_at": "2024-06-20T00:00:00", "vector": null}]
</MEMORIES>

---
