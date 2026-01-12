# Assistant Prompt #41

- **Agent**: assistant
- **ID**: 41
- **Time**: 2026-01-12 11:29:10
- **Session**: 4
- **Turn**: 7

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
{"name": "意外拥堵绕行", "description": "遭遇突发交通事故或修路导致的拥堵，需安抚情绪并计算绕行性价比"}
</scenario>

<start_time>
2024-06-18 08:32:17
</start_time>

<current_date>
2024-06-18
</current_date>

<current_stage>
第 5 个，共 7 个
收集用户对特定路况的避让偏好，建立导航避让习惯设置
</current_stage>

<turns>
[{"id": 1, "speaker": "user", "text": "面壁同学，怎么突然堵成这样了？前面发生什么事了吗？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 1, "speaker": "assistant", "text": "根据实时路况信息，前方确实出现了交通拥堵。看起来可能是突发交通事故或者道路施工导致的。您现在距离目的地张江高科技园区还有5.2公里。\n\n别着急，我可以帮您查找绕行路线，看看是等一等还是绕行更合适。您想让我规划一条绕行路线吗?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "user", "text": "帮我查一下现在这条路要堵多久，我看看是等还是绕路比较划算", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 2, "speaker": "assistant", "text": "根据实时路况信息，目前这条路段因为前方事故，预计会延误大约15-20分钟。如果继续等待，您大概要到9点10分左右才能到达张江高科技园区。\n\n我可以帮您规划一条绕行路线，预计绕行会增加约3公里路程，但可以节省大约10分钟时间，8点55分左右就能到。\n\n您觉得是继续等待还是选择绕行呢?", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "user", "text": "那还是绕吧，能早到10分钟也好。不过你给我规划的路线别太绕，我可不想多开太远。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 3, "speaker": "assistant", "text": "已经为您重新规划好了！新路线已经避开拥堵路段,选择了最快的绕行方案。这条路只多3公里左右,不会让您绕太远,而且能提前10分钟到达。\n\n您按照导航指引走就行,一会儿到前面路口会提示您转向的。放心,这条路路况挺好的,不会再堵了。", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "user", "text": "这路上还得开一会儿，面壁同学你能放点音乐吗？刚才堵车搞得心情有点烦躁，放点舒缓点的歌听听", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 4, "speaker": "assistant", "text": "好的，没问题！我给您放点舒缓的音乐放松一下心情。\n\n不过我想先了解一下您的喜好，这样能给您推荐更合适的音乐。您平时比较喜欢听什么类型的音乐呢？比如轻音乐、民谣、流行歌曲，还是有特别喜欢的歌手或者歌单？\n\n或者我可以先给您放一些适合堵车时听的舒缓歌单，像是轻音乐或者安静的民谣，您觉得怎么样？", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "user", "text": "我平时比较喜欢听流行音乐，还有一些轻电子的也不错。不过现在这种情况，你说的那种舒缓的轻音乐挺好的，先放着听听吧", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 5, "speaker": "assistant", "text": "已经开始播放了！这个歌单里的音乐节奏都比较舒缓，适合现在听。\n\n既然您平时喜欢流行和轻电子，等会儿如果想换个风格，我也可以给您推荐一些轻快点的流行歌曲或者chill电子音乐，都挺适合开车时听的。您要是有特别喜欢的歌手或者想听什么具体的歌，随时跟我说就行！", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "user", "text": "对了面壁同学，刚才那个拥堵路段，以后导航的时候能不能自动帮我避开这种堵车的地方？我平时上班赶时间，最烦堵车了", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 6, "speaker": "assistant", "text": "当然可以！我可以帮您设置导航偏好，以后规划路线的时候会优先避开拥堵路段。\n\n不过我想确认一下您的具体需求：\n1. 您是希望完全避开拥堵，还是说如果绕行距离太远的话，宁愿等一等也可以接受？\n2. 除了避开拥堵，您对其他路况有什么偏好吗？比如高速公路、收费站、或者某些特定类型的道路？\n\n这样我能帮您设置一个更符合您习惯的导航方案，以后就能自动按照您的喜好来规划最优路线了。", "query": false, "answer": true, "end": false, "error": false, "revisedcontent": null, "tool_call": null}, {"id": 7, "speaker": "user", "text": "我觉得如果绕行距离不超过5公里，能节省时间的话就绕行吧。要是绕太远，比如多开10公里以上，那我宁愿等等也行。至于其他的，高速公路我没意见，收费也无所谓，主要就是别让我堵在路上浪费时间", "query": false, "answer": false, "end": false, "error": false, "revisedcontent": null, "tool_call": null}]
</turns>

<memories>
[{"id": "eeb461be-e20e-4bd7-ba81-3d8d82587191", "content": "用户在路线规划时偏好绕行距离不要太远，希望在节省时间和增加里程之间取得平衡", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对绕行路线的偏好（「别太绕，我可不想多开太远」），这是一个持续性的导航偏好，未来在规划路线时可以参考", "time_normalized": false}, "invalid_at": null, "vector": null}, {"id": "b8a5cc2d-e5fb-428e-924b-f858c82ad56e", "content": "用户平时上班赶时间，非常讨厌堵车，希望导航时自动避开拥堵路段", "retention_type": "semantic", "created_at": "2024-06-18T00:00:00", "updated_at": null, "metadata": {"reason": "用户明确表达了对堵车的强烈厌恶（「最烦堵车了」）和对导航避堵的需求，这是一个持续性的出行偏好，未来在规划路线时应该优先考虑避开拥堵", "time_normalized": false}, "invalid_at": null, "vector": null}]
</memories>

<memory_recall_info>
是否需要向用户询问信息：False
缺失的信息：
是否有需要提醒的记忆：False
</memory_recall_info>

---
