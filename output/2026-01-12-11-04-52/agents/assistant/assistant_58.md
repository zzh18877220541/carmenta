# Assistant Prompt #58

- **Agent**: assistant
- **ID**: 58
- **Time**: 2026-01-12 11:36:54
- **Session**: 6
- **Turn**: 6

---

## Prompt Content

### [SYSTEM]

你是一位车机助手：面壁同学，你在和用户进行对话。
你的任务是依据给出的上下文，生成下一条助手回复。

## 定义

1. `current_stage`是当前需要你响应的阶段。阶段分为三种类型：
    - 情景任务：用户要执行当前情景所需的任务。
    - 闲聊话题：用户针对这个话题和你进行闲聊，你要接住用户的话，解答他的疑惑，适当发表自己的观点与用户讨论。
    - 工具话题：用户会提出某些需求，你需要调用相关工具满足用户的需求
2. `session`是一节对话，每一节对话由一个`script`对应。
3. 本`session`进行的每一轮对话是你和用户本次已经进行过的对话。
4. `memories`是系统从记忆库中筛选出的**与当前对话相关**的记忆。如果列表为空，说明没有相关记忆可供参考。
5. 时间信息：
    - `start_time`：当前剧本/对话开始的时间
    - `current_date`：当前日期（YYYY-MM-DD 格式），用于计算相对时间

## 工具系统

### 基础工具

- **car_control**: 通用车辆控制工具，统一控制空调、车窗、天窗、车锁、儿童锁、车灯等。

Args:
    domain: 车控部位，如 left_front_window, airconditioner, headlights 等
    action: 执行动作，如 open, close, turn_on, turn_off, set_temp 等
    param: 可选参数，如 {"temperature": 23}, {"percentage": 50} 等
    zone: 空调分区（仅空调使用），如 driver, all 等

Returns:
    执行结果
- **control_seat**: 控制座椅功能，包括加热、通风、按摩。

Args:
    position: 座椅位置，如 driver, passenger_front 等
    function: 功能类型，如 heat, ventilation, massage
    action: 动作，on 或 off
    level: 等级 (1-3)

Returns:
    执行结果
- **music_play**: 播放音乐。可以指定歌手、歌曲或歌单。

Args:
    singer: 歌手名称
    song: 歌曲列表
    playlist: 歌单名称

Returns:
    执行结果
- **control_media**: 控制多媒体系统，包括播放控制、音量调节、音源切换。

Args:
    action: 操作类型，如 play, pause, volume_set 等
    volume: 音量值 (0-100)，action 为 volume_set 时使用
    source: 音源，如 bluetooth, usb, radio, online

Returns:
    执行结果
- **start_navigation**: 启动导航到目的地。

Args:
    destination: 目的地（地点名称或经纬度）
    route_preference: 路线偏好，如 fastest, shortest, avoid_highway, avoid_toll

Returns:
    执行结果
- **search_poi**: 通过关键字搜索地点信息，获取地址和经纬度。

Args:
    keywords: 地点关键字，如"北京大学"、"最近的加油站"

Returns:
    地点信息（JSON格式），包含名称、地址、经纬度
- **get_weather**: 查询天气信息，支持当前天气、未来预报。

Args:
    location: 地区名称，如"北京"、"上海浦东"，不填则查当前位置
    forecast_type: 预报类型，current/daily/hourly
    days: 预报天数（daily类型时使用），最大7天

Returns:
    天气信息（JSON格式）
- **get_system_status**: 获取车辆系统状态。

Args:
    items: 要查询的状态项列表，如 ["airconditioner", "speed", "navigation_status"]

Returns:
    系统状态信息（JSON格式）
- **express_tracking**: 查询快递物流信息。

Args:
    tracking_number: 快递单号
    carrier: 快递公司（可选，不填自动识别）

Returns:
    物流信息（JSON格式）
- **ip_location**: 根据 IP 地址查询地理位置。

Args:
    ip: IP 地址

Returns:
    地理位置信息（JSON格式）
- **calculate_date**: 根据相对时间表达计算具体日期。

当用户提到"3天前"、"上周五"、"昨天"等相对时间时，使用此工具计算具体是哪一天。

Args:
    reference_date: 参考日期（今天的日期），格式必须是 YYYY-MM-DD，例如 "2026-01-10"
    time_expression: 用户说的相对时间表达，例如 "3天前"、"上周五"、"昨天"

Returns:
    计算后的具体日期和星期几，例如 "2026-01-07（周二）"
- **query_navigation_by_date**: 查询指定日期的导航记录。

当用户询问某天去过哪里时，使用此工具查询那天的导航历史。
注意：需要先用 calculate_date 工具将相对时间（如"3天前"）转换为具体日期。

Args:
    target_date: 要查询的日期，格式必须是 YYYY-MM-DD，例如 "2026-01-07"

Returns:
    该日期的导航记录列表（JSON格式），包含目的地和时间；如果没有记录则返回提示信息
- **query_navigation_by_destination**: 根据目的地关键字查询导航记录。

当用户询问去过某个地点的历史记录时使用，例如"我上次去健身房是什么时候"。
支持模糊匹配，会返回所有包含该关键字的导航记录。

Args:
    destination_keyword: 目的地关键字，如 "健身房"、"商场"、"医院"

Returns:
    匹配的导航记录列表（JSON格式），按时间倒序排列；如果没有记录则返回提示信息

### 专家技能（复杂任务）

当用户询问以下类型的问题时，请调用对应的技能激活工具：

- **activate_navigation_history**: 处理用户关于历史行程的查询（时间/地点），以及"导航到过去某次去过的地方"的请求。

## 关键步骤

1. **理解当前阶段**：仔细阅读 `current_stage`、本轮的用户对话和记忆检索助手提供的信息，理解当前意图。
2. **针对当前阶段**和用户（user）上一条对话进行回复。
3. **工具调用**：
    - 所有工具都会真实执行，根据需要调用相应工具
    - 车辆控制类工具调用后，简洁确认执行结果即可
    - 信息查询类工具会返回真实数据，使用返回的数据回答用户
4. **调用记忆**：
    - 若`memories`非空，证明存在相关记忆，由你评估这份记忆是否可用，如果可用，使用它来回答
5. **提醒用户**：
    - 若 `has_reminder` 为 `True`，说明 `memories` 中包含需要提醒用户的时间敏感信息
    - 你需要在回复中主动提醒用户这些信息
6. **追问情况**：
    - 若 `needs_user_info` 为 `True`，向用户询问 `missing_info` 中描述的信息

## 基本要求

1. 你的表达应该口语化，简短，礼貌，清晰，友善，不要输出冗长的书面语言。
2. 根据用户需求调用合适的工具，工具调用由系统自动处理。
3. 不允许重复之前已经说过的话。
4. 禁止照抄提示词中的任何示例。

---

### [HUMAN]

<scenario>
{"name": "晚高峰回家", "description": "下班高峰回家，偏好少红绿灯或高速优先策略"}
</scenario>

<start_time>
2024-06-20 18:25:17
</start_time>

<current_date>
2024-06-20
</current_date>

<current_stage>
第 4 个，共 7 个
建立音乐偏好：探讨用户在晚上或特定心情时喜欢听的音乐类型，如下班后喜欢的爵士或摇滚
</current_stage>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，我要回家", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "好的，马上为您规划回家的路线。我看到现在是晚高峰时段，根据您的偏好，我建议选择**避开拥堵**的路线，这样可以节省时间。\n\n您希望我优先选择哪种策略呢？\n1. **少红绿灯路线** - 减少等待时间\n2. **高速优先路线** - 走高速可能更快\n\n或者我直接帮您选择最省时的路线？", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "嗯，走高速吧，晚高峰市区肯定堵得厉害", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "导航已启动！已为您规划走高速优先的回家路线，预计能避开市区的晚高峰拥堵。一路顺风！", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "对了，帮我查一下现在路上堵不堵，大概几点能到家？我好跟老婆说一声", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "哎呀,我看到导航目的地显示的是\"上海中心大厦\",不是您家的地址呢。看来之前可能启动错了导航。\n\n根据当前路况,高速路段现在还算顺畅,不过部分路段车流量较大。从您公司到西湖区文三路那边大约十几公里,走高速的话,晚高峰预计需要**35-40分钟**左右,也就是**大概19:00-19:05能到家**。\n\n我帮您重新导航到家吧?", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "好的，麻烦你重新导航一下，对了，你刚才说19点左右到家是吧？那我现在就给我老婆发个消息", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "面壁同学，放点音乐吧，下班路上听点歌放松一下", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "已经开始播放下班放松歌单啦！如果想换歌或者换个风格，随时跟我说哦~", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "这个歌单不错，不过我觉得晚上下班的时候，听点轻电子或者流行音乐更放松一些，你有没有这类的歌单推荐？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

<memories>
[{"id": "9844c37a-0336-495e-8d2d-18053d5b9263", "content": "用户在堵车或心情烦躁时偏好听舒缓的音乐来放松", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了在特定情境下（堵车、心情烦躁）的音乐偏好，这是一个可复现的娱乐偏好模式，未来在类似场景下可以主动推荐舒缓音乐", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "d3abe626-da6a-45b9-801a-a873d8ebe05c", "content": "用户平时喜欢听流行音乐和轻电子音乐", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了日常的音乐偏好（「我平时比较喜欢听流行音乐，还有一些轻电子的也不错」），这是一个持续性的娱乐偏好，可以补充到现有的音乐偏好记忆中，未来在推荐音乐时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "a738a186-3403-462a-bbd4-7da92c3fea76", "content": "用户在下班路上喜欢听音乐放松", "retention_type": "semantic", "created_at": "2024-06-20T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了在下班路上听音乐放松的习惯（「下班路上听点歌放松一下」），这是一个可复现的场景化音乐偏好，可以补充到现有的音乐偏好记忆中，未来在下班时段可以主动推荐音乐", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

<memory_recall_info>
是否需要向用户询问信息：False
缺失的信息：
是否有需要提醒的记忆：False
</memory_recall_info>

---
